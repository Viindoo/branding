/** @odoo-module **/
/* Copyright 2026 Viindoo
 * License LGPL-3.0 or later (http://www.gnu.org/licenses/lgpl). */

import { after, expect, test, withFetch } from "@odoo/hoot";
import { queryFirst } from "@odoo/hoot-dom";
import { animationFrame } from "@odoo/hoot-mock";
import {
    click,
    contains,
    defineMailModels,
    start,
    startServer,
} from "@mail/../tests/mail_test_helpers";
import { defineMenus, getService } from "@web/../tests/web_test_helpers";
import { globalCachedFetch } from "@web/../tests/_framework/module_set.hoot";
import { getBundle } from "@web/core/assets";
import { ConfirmationDialog } from "@web/core/confirmation_dialog/confirmation_dialog";
// Importing the service registers the apps menu, as the other tests of this module do.
import "@web_responsive/components/apps_menu/apps_menu_service";

// The home menu is an item of the overlay service, drawn over the page. What the page keeps over
// every other screen - the chat windows - stays over it, and what core draws over every screen
// - a dialog - stays over it too. The rule is the stacking the person sees, so each test asks
// which element is on top at a point of the thing that must be on top.
//
// The stylesheets of this module are taken out of the unit test bundles (so that core's own tests
// measure core's layout). The stacking is a matter of those stylesheets, so each test puts the ones
// of the real webclient bundle on the page for its own duration, as a browser has them.
defineMailModels();

/** Put the stylesheets of the real webclient on the page until the test ends. */
async function useWebclientStyles() {
    const { cssLibs } = await withFetch(globalCachedFetch, () => getBundle("web.assets_web"));
    const links = await Promise.all(
        cssLibs.map(
            (href) =>
                new Promise((resolve, reject) => {
                    const link = document.createElement("link");
                    link.rel = "stylesheet";
                    link.href = href;
                    link.onload = () => resolve(link);
                    link.onerror = reject;
                    document.head.appendChild(link);
                })
        )
    );
    after(() => links.forEach((link) => link.remove()));
}

/** The element drawn on top at the centre of the first element matching *selector*. */
function onTopAtCentreOf(selector) {
    const { x, y, width, height } = queryFirst(selector).getBoundingClientRect();
    return document.elementFromPoint(x + width / 2, y + height / 2);
}

test.tags("desktop");
test("a chat window open before the home menu stays over it", async () => {
    await useWebclientStyles();
    const pyEnv = await startServer();
    pyEnv["discuss.channel"].create({ name: "General" });
    defineMenus([{ id: 1 }]);
    await start();
    await click(".o_menu_systray i[aria-label='Messages']");
    await click(".o-mail-NotificationItem");
    await contains(".o-mail-ChatWindow");

    await getService("apps_menu").toggleMenu(true);
    await animationFrame();

    // The menu is presented, and the chat window opened before it is still on top of it.
    expect(".app-menu-container").toHaveCount(1);
    expect(onTopAtCentreOf(".o-mail-ChatWindow").closest(".o-mail-ChatWindow")).not.toBe(null);
});

test.tags("desktop");
test("a dialog opened while the home menu is open is over it", async () => {
    await useWebclientStyles();
    defineMenus([{ id: 1 }]);
    await start();
    await getService("apps_menu").toggleMenu(true);
    await animationFrame();
    expect(".app-menu-container").toHaveCount(1);

    getService("dialog").add(ConfirmationDialog, { body: "Sure?", confirm() {} });
    await animationFrame();

    expect(".o_dialog").toHaveCount(1);
    expect(onTopAtCentreOf(".o_dialog .modal-content").closest(".o_dialog")).not.toBe(null);
});
