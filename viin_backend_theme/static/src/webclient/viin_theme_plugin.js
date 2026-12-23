// ViinThemePlugin: the single source that resolves and persists the backend appearance (color
// scheme and density). Dark is a recompiled server bundle, so a scheme is only ever applied by a
// page load; density is an instant, reload-free attribute flip.
//
//  - Scheme CHOICE (light/dark/auto) is the user preference res.users.viin_color_scheme
//    (self-writeable), the source of truth for the radio state. It is not known synchronously at
//    boot, so it is reconciled with one lightweight self-read.
//  - The scheme a page was loaded in stays until it reloads. Core reads the `color_scheme` cookie
//    at runtime to pick lazy bundles, chart colours and editor themes, so only a page load writes
//    it (the server, and viin_brand's head script under 'auto'): this plugin never does.
//  - 'auto' follows the device. A device showing another scheme than the page is announced with a
//    button that reloads, never while a dialog is open; nothing reloads by itself.
//  - Every reload asked for here needs the server: without it nothing is saved or reloaded. It first
//    leaves the screen as core does, and reloads only once the server holds what core had to send,
//    or the page stays.
//  - Density CHOICE (comfortable/compact) has no server field: the `viin_density` cookie is the
//    source of truth (the server stamps data-viin-density from it, FOUC-free). Applying it sets
//    documentElement.dataset.viinDensity instantly; density.scss carries the size rules.

import { Plugin, signal, useListener, usePlugin } from "@odoo/owl";
import { cookie } from "@web/core/browser/cookie";
import { browser } from "@web/core/browser/browser";
import { router } from "@web/core/browser/router";
import { GlobalBusPlugin } from "@web/core/global_bus_plugin";
import { _t } from "@web/core/l10n/translation";
import { NotificationPlugin } from "@web/core/notifications/notification_plugin";
import { OfflinePlugin } from "@web/core/offline/offline_plugin";
import { ORM } from "@web/core/orm_plugin";
import { services } from "@web/core/services";
import { UIPlugin } from "@web/core/ui/ui_plugin";
import { user } from "@web/core/user";
import { clearUncommittedChanges } from "@web/webclient/actions/action_plugin";

// The boot template reads this cookie (data-viin-density): do not rename.
const DENSITY_COOKIE = "viin_density"; // stores the density choice (comfortable|compact)
const DARK_MEDIA = "(prefers-color-scheme: dark)";
// How long the screen stays without a dialog before the notice comes back, so that a dialog
// opening right after another closes does not flash it.
const NOTICE_SETTLE_DELAY = 500;

const SCHEMES = ["light", "dark", "auto"]; // user CHOICE (res.users.viin_color_scheme)
const DENSITIES = ["comfortable", "compact"];

/** The light|dark scheme the device shows. */
function deviceScheme() {
    return browser.matchMedia(DARK_MEDIA).matches ? "dark" : "light";
}

export class ViinThemePlugin extends Plugin {
    orm = usePlugin(ORM);
    notification = usePlugin(NotificationPlugin);
    ui = usePlugin(UIPlugin);
    offline = usePlugin(OfflinePlugin);
    actionBus = usePlugin(GlobalBusPlugin).bus;

    // The scheme the server served this page in.
    loadedScheme = document.documentElement.dataset.bsTheme === "dark" ? "dark" : "light";
    // Seeded from the served scheme; the true CHOICE (which may be 'auto') is reconciled by the
    // self-read in setup().
    scheme = signal(this.loadedScheme);
    // Read from the FOUC-free cookie the server already stamped; default comfortable.
    density = signal(
        DENSITIES.includes(cookie.get(DENSITY_COOKIE)) ? cookie.get(DENSITY_COOKIE) : "comfortable"
    );

    // matchMedia listener lifecycle - active ONLY while the choice is 'auto'.
    mql = null;
    onDeviceChange = () => {
        this.noticeDismissed = false;
        this.syncDeviceNotice();
    };
    // Closes the announcement of a device switch; null while none is shown.
    closeDeviceNotice = null;
    // The user closed the announcement of the current device scheme.
    noticeDismissed = false;
    settleTimer = null;
    isLeaving = false;

    setup() {
        // Re-assert density from the cookie (idempotent with the server boot stamp).
        this.applyDensity(this.density());
        useListener(this.ui.bus, "active-element-changed", () => this.onActiveElementChanged());
        this.reconcileScheme();
    }

    /** A dialog, or anything else that takes the screen over, is open. */
    get isDialogOpen() {
        return this.ui.activeElement() !== document;
    }

    /** Reconcile the true CHOICE from the stored preference (self-readable). Non-blocking. */
    async reconcileScheme() {
        let choice = this.loadedScheme;
        try {
            const [rec] = await this.orm.read("res.users", [user.userId], ["viin_color_scheme"]);
            if (rec && SCHEMES.includes(rec.viin_color_scheme)) {
                choice = rec.viin_color_scheme;
            }
        } catch {
            // Degrade to the served scheme; the UI stays whatever the server painted.
        }
        this.scheme.set(choice);
        this.trackDevice(choice === "auto");
    }

    trackDevice(isAuto) {
        if (isAuto && !this.mql) {
            this.mql = browser.matchMedia(DARK_MEDIA);
            this.mql.addEventListener("change", this.onDeviceChange);
        } else if (!isAuto && this.mql) {
            this.mql.removeEventListener("change", this.onDeviceChange);
            this.mql = null;
        }
        this.syncDeviceNotice();
    }

    onActiveElementChanged() {
        browser.clearTimeout(this.settleTimer);
        if (this.isDialogOpen) {
            this.hideDeviceNotice();
        } else {
            this.settleTimer = browser.setTimeout(
                () => this.syncDeviceNotice(),
                NOTICE_SETTLE_DELAY
            );
        }
    }

    /** Show or hide the offer to reload in the scheme the device shows. */
    syncDeviceNotice() {
        const device = deviceScheme();
        const isDue =
            this.mql && device !== this.loadedScheme && !this.noticeDismissed && !this.isDialogOpen;
        if (!isDue) {
            this.hideDeviceNotice();
        } else if (!this.closeDeviceNotice) {
            const message =
                device === "dark"
                    ? _t("Your device switched to the dark theme.")
                    : _t("Your device switched to the light theme.");
            this.closeDeviceNotice = this.notification.add(message, {
                type: "info",
                className: "o_viin_device_notice",
                sticky: true,
                buttons: [
                    {
                        name: _t("Apply"),
                        primary: true,
                        onClick: () => this.leaveScreen(() => this.reloadPage()),
                    },
                ],
                onClose: () => {
                    // Still registered: the user closed it, not this plugin.
                    if (this.closeDeviceNotice) {
                        this.closeDeviceNotice = null;
                        this.noticeDismissed = true;
                    }
                },
            });
        }
    }

    hideDeviceNotice() {
        const close = this.closeDeviceNotice;
        this.closeDeviceNotice = null;
        close?.();
    }

    /** The server is out of reach, or core still has changes to send it. Those it refused wait for
     *  the user and would otherwise hold every leave back. */
    get isServerBehind() {
        return (
            this.offline.isOffline() ||
            Object.values(this.offline._ormToSync()).some(({ value }) => !value.extras.error)
        );
    }

    /**
     * Run `then` once the server holds what the screen does, saved as core saves it before leaving a
     * screen. Nothing happens while a dialog is open, when the server does not answer, when a view
     * cannot be left, or during another leave.
     */
    async leaveScreen(then) {
        if (this.isLeaving || this.isDialogOpen) {
            return;
        }
        this.isLeaving = true;
        try {
            // Core learns that the server is gone only from a request that fails: ask before the
            // screen is saved. A dialog may open while the server is asked.
            await this.offline.checkConnection();
            if (this.offline.isOffline() || this.isDialogOpen) {
                return;
            }
            // Without a connection core queues a save and reports it done: a reload would drop it.
            if ((await clearUncommittedChanges(this.actionBus)) && !this.isServerBehind) {
                await then();
            }
        } finally {
            this.isLeaving = false;
        }
    }

    /** Reload the screen being viewed. Passing no values keeps the address, together with an update
     *  of it still pending, such as the id of a record just saved; no history entry is added. */
    reloadPage() {
        router.replaceState({}, { reload: true });
    }

    applyDensity(value) {
        document.documentElement.dataset.viinDensity = value;
        cookie.set(DENSITY_COOKIE, value);
    }

    /**
     * Set the color-scheme CHOICE (light|dark|auto): persist the preference, then reload, a
     * server-selected bundle not being swappable on a live page. The choice shown changes only once
     * the preference is saved.
     */
    async setScheme(choice) {
        if (!SCHEMES.includes(choice)) {
            return;
        }
        await this.leaveScreen(async () => {
            await this.orm.write("res.users", [user.userId], { viin_color_scheme: choice });
            this.scheme.set(choice);
            this.reloadPage();
        });
    }

    /** Set the density CHOICE (comfortable|compact): apply instantly + persist the cookie. */
    setDensity(value) {
        if (!DENSITIES.includes(value)) {
            return;
        }
        this.density.set(value);
        this.applyDensity(value);
    }
}

services.add(ViinThemePlugin);
