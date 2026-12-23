/** @odoo-module **/

// Let core's clickbot (web/static/src/webclient/clickbot/clickbot.js) run on the themed shell. A
// button opening the flat home menu replaces the navbar apps <Dropdown> there (apps_menu_home.xml),
// so core finds neither the dropdown toggle nor its app entries.
//
// Core runs the whole walk: apps, menus, views, filters, counts, errors and the success signal. It
// only gets the app list it looks for, hidden: one entry per app, opening it through the home menu.
// The list is in place before the walk starts, as `window.clickEverywhere` only schedules the walk
// and returns nothing to wait for.
//
// The lazy `web.assets_clickbot` bundle assigns `window.clickEverywhere`: this eager
// web.assets_backend file installs an accessor on it to capture core's function and hand callers
// the wrapper. On any other shell (enterprise, scoped app, small screen) the wrapper adds no app
// list and core walks on its own.

import { browser } from "@web/core/browser/browser";

const APPS_BUTTON = ".o_navbar_apps_menu button";
const APPS_LIST = "o_viin_clickbot_apps";

/** Resolves with the first truthy value of `getValue`, polled for up to 20 seconds. */
async function waitFor(getValue, description) {
    for (let attempt = 0; attempt < 800; attempt++) {
        const value = getValue();
        if (value) {
            return value;
        }
        await new Promise((resolve) => browser.setTimeout(resolve, 25));
    }
    throw new Error(`Click everywhere: ${description} did not show up.`);
}

async function openFromHomeMenu(xmlid) {
    const getTile = () =>
        document.querySelector(`.o_viin_home_menu .o_app[data-menu-xmlid="${xmlid}"]`);
    if (!getTile()) {
        document.querySelector(APPS_BUTTON).click();
    }
    const tile = await waitFor(getTile, `the home menu tile of ${xmlid}`);
    browser.console.log(`Clicking on: home-menu app tile "${xmlid}"`);
    tile.click();
}

function listApps(apps) {
    document.querySelector(`.${APPS_LIST}`)?.remove();
    const list = document.createElement("div");
    list.className = `${APPS_LIST} o-dropdown--menu d-none`;
    for (const app of apps.filter((app) => app.xmlid)) {
        const entry = document.createElement("a");
        entry.className = "dropdown-item o_app";
        entry.dataset.menuXmlid = app.xmlid;
        entry.textContent = app.name;
        entry.addEventListener("click", () =>
            openFromHomeMenu(app.xmlid).catch((error) => browser.console.error(error))
        );
        list.append(entry);
    }
    document.body.append(list);
}

async function walkOnceShown(core, args) {
    // The web client is ready before it shows its first screen, the boot landing included: a home
    // menu opened before that screen is up stays over it.
    const webClient = await waitFor(() => {
        const root = odoo.__WOWL_DEBUG__?.root;
        return root?.env.services.action.currentController && root;
    }, "the first screen");
    if (isThemedShell()) {
        listApps(webClient.env.services.menu.getApps());
    }
    core(...args);
}

// Themed means core's apps-menu <Dropdown> toggle is gone: the home-menu button is present and
// `.dropdown-toggle` is absent, which is exactly what breaks the community clickbot path.
function isThemedShell() {
    return (
        Boolean(document.querySelector(APPS_BUTTON)) &&
        !document.querySelector(".o_navbar_apps_menu .dropdown-toggle")
    );
}

let coreClickEverywhere = null;

function clickEverywhereWrapper(xmlId, light, currentState) {
    // A walk resumed after a page reload is called before the navbar is rendered, so its shell can
    // only be told apart once the first screen is up.
    if (!currentState && !isThemedShell()) {
        return coreClickEverywhere?.(xmlId, light, currentState);
    }
    walkOnceShown(coreClickEverywhere, [xmlId, light, currentState]).catch((error) => {
        // Core drops its saved walk only when a walk it runs ends: one it never started would be
        // resumed by every later page load.
        browser.localStorage.removeItem("running.clickbot");
        browser.console.error(error);
    });
}

Object.defineProperty(window, "clickEverywhere", {
    configurable: true,
    get() {
        return clickEverywhereWrapper;
    },
    set(fn) {
        coreClickEverywhere = fn;
    },
});
