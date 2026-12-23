import {
    advanceTime,
    after,
    animationFrame,
    describe,
    expect,
    mockMatchMedia,
    queryAll,
    queryOne,
    runAllTimers,
    test,
} from "@odoo/hoot";
import { Component, xml } from "@odoo/owl";
import {
    contains,
    defineModels,
    fields,
    getService,
    makeServerError,
    makeTestApp,
    models,
    mountWebClient,
    onRpc,
    patchWithCleanup,
} from "@web/../tests/web_test_helpers";
import { mailModels } from "@mail/../tests/mail_test_helpers";
import { ConfirmationDialog } from "@web/core/confirmation_dialog/confirmation_dialog";
import { cookie } from "@web/core/browser/cookie";
import { OfflinePlugin } from "@web/core/offline/offline_plugin";
import { location } from "@web/core/browser/browser";
import { router } from "@web/core/browser/router";
import { registry } from "@web/core/registry";
import { useSetupAction } from "@web/search/action_hook";
import { ViinThemePlugin } from "@viin_backend_theme/webclient/viin_theme_plugin";

// Behaviour guards for the `ViinThemePlugin` (observable state, not internals). Dark mode is a
// recompiled server bundle (web.assets_web_dark) that cannot swap without a reload, so
// setScheme(choice) must persist the choice to res.users.viin_color_scheme and reload, leaving the
// open page as it was: core reads the `color_scheme` cookie at runtime, so only a page load moves
// it. Density is attribute-scoped SCSS, not a server bundle: setDensity applies and persists it
// without reloading.

describe("ViinThemePlugin (persist + reload)", () => {
    // The theme depends on viin_brand_mail, so its production JS boots the mail/discuss service
    // graph in makeTestApp. Spread the full mail mock model set so those boot RPCs resolve, and
    // override res.users with the per-user field so the boot read and the persist write resolve.
    class ResUsers extends mailModels.ResUsers {
        viin_color_scheme = fields.Selection({
            selection: [
                ["light", "Light"],
                ["dark", "Dark"],
                ["auto", "Device"],
            ],
            default: "light",
        });
    }
    defineModels({ ...mailModels, ResUsers });

    const root = document.documentElement;

    /** Start the test app (which eagerly starts the plugin) and let its async boot reconcile settle,
     *  so the subsequent explicit setScheme/setDensity call is the last writer (no boot race). */
    async function startPlugin() {
        onRpc("/web/webclient/version_info", () => true);
        await makeTestApp();
        await animationFrame();
        return getService(ViinThemePlugin);
    }

    test("choosing Dark saves the preference and reloads, the open page staying as it is", async () => {
        let writtenVals = null;
        onRpc("res.users", "write", ({ args }) => {
            writtenVals = args[1];
            return true;
        });
        patchWithCleanup(location, { reload: () => expect.step("reload") });
        cookie.set("color_scheme", "light");

        const plugin = await startPlugin();
        const paintBefore = root.dataset.bsTheme;
        await plugin.setScheme("dark");
        await runAllTimers();

        expect.verifySteps(["reload"]);
        expect(writtenVals).toEqual({ viin_color_scheme: "dark" });
        expect(cookie.get("color_scheme")).toBe("light");
        expect(root.dataset.bsTheme).toBe(paintBefore);
    });

    test("choosing Device saves the choice itself and leaves the scheme to the next page load", async () => {
        mockMatchMedia({ "prefers-color-scheme": "dark" });
        let writtenVals = null;
        onRpc("res.users", "write", ({ args }) => {
            writtenVals = args[1];
            return true;
        });
        patchWithCleanup(location, { reload: () => expect.step("reload") });
        cookie.set("color_scheme", "light");

        const plugin = await startPlugin();
        await plugin.setScheme("auto");
        await runAllTimers();

        expect.verifySteps(["reload"]);
        expect(writtenVals).toEqual({ viin_color_scheme: "auto" });
        expect(cookie.get("color_scheme")).toBe("light");
    });

    test("a preference that cannot be saved reloads nothing and keeps the choice shown", async () => {
        onRpc("res.users", "write", () => {
            throw makeServerError();
        });
        patchWithCleanup(location, { reload: () => expect.step("reload") });

        const plugin = await startPlugin();
        const shown = plugin.scheme();
        await expect(plugin.setScheme("dark")).rejects.toThrow();
        await runAllTimers();

        expect.verifySteps([]);
        expect(plugin.scheme()).toBe(shown);
    });

    test("setDensity('compact') applies instantly and does NOT reload", async () => {
        // Density is attribute-scoped SCSS (no server bundle), so the scheme reload must not bleed
        // onto it: it stays an instant, reload-free flip.
        patchWithCleanup(location, { reload: () => expect.step("reload") });

        const plugin = await startPlugin();
        plugin.setDensity("compact");
        await animationFrame();

        expect(root.dataset.viinDensity).toBe("compact", {
            message:
                "setDensity('compact') must stamp data-viin-density=compact on <html> instantly.",
        });
        expect(cookie.get("viin_density")).toBe("compact", {
            message: "setDensity('compact') must persist the choice to the viin_density cookie.",
        });
        expect.verifySteps([], {
            message:
                "density is attribute-scoped SCSS, not a server bundle - it must NOT trigger a page reload.",
        });
    });
});

// A page keeps the appearance it was loaded in: the server picked its bundle and core reads the
// `color_scheme` cookie at runtime to pick lazy bundles, chart colours and editor themes. A device
// that switches between light and dark is therefore only announced, and the user decides when to
// reload.
describe("ViinThemePlugin when the device switches appearance", () => {
    class ResUsers extends mailModels.ResUsers {
        viin_color_scheme = fields.Selection({
            selection: [
                ["light", "Light"],
                ["dark", "Dark"],
                ["auto", "Device"],
            ],
            default: "light",
        });
        viin_home_app_order = fields.Char();
    }
    class NoticeGadget extends models.Model {
        _name = "viin.notice.gadget";

        name = fields.Char({ required: true });
        note = fields.Char();

        _records = [{ id: 1, name: "Gadget" }];
        _views = {
            form: `<form><field name="name"/><field name="note"/></form>`,
            list: `<list><field name="name"/></list>`,
            search: `<search/>`,
        };
    }
    defineModels({ ...mailModels, ResUsers, NoticeGadget });

    const root = document.documentElement;

    /** Open the web client served light, on a device in light mode unless said otherwise. */
    async function openLightPage(choice, device = "light") {
        const served = root.dataset.bsTheme;
        root.dataset.bsTheme = "light";
        after(() => (served ? (root.dataset.bsTheme = served) : delete root.dataset.bsTheme));
        cookie.set("color_scheme", "light");
        mockMatchMedia({ "prefers-color-scheme": device });
        onRpc("res.users", "read", ({ args, parent }) =>
            args[1].includes("viin_color_scheme") ? [{ viin_color_scheme: choice }] : parent()
        );
        patchWithCleanup(location, { reload: () => expect.step("reload") });
        const server = mockServer();
        await mountWebClient();
        await animationFrame();
        return server;
    }

    /**
     * The server, which stops answering while `down` is set, as over a lost connection; a save or a
     * write tried then is reported. `ping` is what it answers to a connection check.
     */
    function mockServer() {
        const server = { down: false, ping: true };
        onRpc("/*", (request) => {
            const { pathname } = new URL(request.url);
            if (server.down) {
                if (pathname.endsWith("/web_save")) {
                    expect.step("save");
                } else if (pathname.endsWith("/write")) {
                    expect.step("write");
                }
                return new Response("", { status: 502 });
            }
            if (pathname === "/web/webclient/version_info") {
                return server.ping;
            }
        });
        return server;
    }

    /** Queue a change in core as made without a connection, refused by the server if `error`. */
    function queueChange(error) {
        getService(OfflinePlugin).scheduleORM(
            "viin.notice.gadget",
            "write",
            [[1], { note: "queued" }],
            {},
            { extras: { timeStamp: Date.now(), error } }
        );
    }

    async function switchDevice(scheme) {
        mockMatchMedia({ "prefers-color-scheme": scheme });
        await animationFrame();
    }

    /** @returns {Promise<(options?) => Promise<void>>} closes the dialog, settling unless told not */
    async function openDialog() {
        const close = getService("dialog").add(ConfirmationDialog, { body: "Any dialog" });
        await animationFrame();
        expect(".o_dialog").toHaveCount(1);
        return async ({ settle = true } = {}) => {
            close();
            await animationFrame();
            if (settle) {
                await runAllTimers();
                await animationFrame();
            }
        };
    }

    async function openGadget(resId) {
        await getService("action").doAction({
            type: "ir.actions.act_window",
            res_model: "viin.notice.gadget",
            res_id: resId,
            views: [[false, "form"]],
        });
        await animationFrame();
    }

    async function apply() {
        await contains(".o_notification_buttons button").click();
        await runAllTimers();
        await animationFrame();
    }

    async function openGadgetList(context = {}) {
        await getService("action").doAction({
            type: "ir.actions.act_window",
            res_model: "viin.notice.gadget",
            views: [[false, "list"]],
            context,
        });
        await animationFrame();
    }

    /** Let the screen write its address, then report the address any later reload happens at. */
    async function watchReloadAddress() {
        await runAllTimers();
        const address = location.pathname;
        patchWithCleanup(location, { reload: () => expect.step(location.pathname) });
        return address;
    }

    test("accepting reloads the record being viewed", async () => {
        await openLightPage("auto");
        await openGadget(1);
        const address = await watchReloadAddress();
        expect(address).toMatch(/notice\.gadget\/1$/);
        await switchDevice("dark");

        await apply();

        expect.verifySteps([address]);
    });

    test("accepting reloads the list being viewed", async () => {
        await openLightPage("auto");
        await openGadgetList();
        const address = await watchReloadAddress();
        expect(address).toMatch(/notice\.gadget$/);
        await switchDevice("dark");

        await apply();

        expect.verifySteps([address]);
    });

    test("accepting keeps the way back to the record a screen was opened from", async () => {
        await openLightPage("auto");
        await openGadget(1);
        await openGadgetList({ active_id: 1 });
        const address = await watchReloadAddress();
        expect(address).toMatch(/notice\.gadget\/1\/.*notice\.gadget$/);
        await switchDevice("dark");

        await apply();

        expect.verifySteps([address]);
    });

    test("choosing an appearance reloads the screen being viewed", async () => {
        onRpc("res.users", "write", () => true);
        await openLightPage("light");
        await openGadget(1);
        const address = await watchReloadAddress();
        expect(address).toMatch(/notice\.gadget\/1$/);

        await getService(ViinThemePlugin).setScheme("dark");
        await runAllTimers();

        expect.verifySteps([address]);
    });

    test("a device turning dark changes nothing on the page and announces it once", async () => {
        await openLightPage("auto");

        await switchDevice("dark");

        expect(root.dataset.bsTheme).toBe("light");
        expect(cookie.get("color_scheme")).toBe("light");
        expect(".o_notification").toHaveCount(1);
        expect.verifySteps([]);
    });

    test("the announcement keeps its button apart from the message and easy to tap", async () => {
        await openLightPage("auto");

        await switchDevice("dark");

        const range = document.createRange();
        range.selectNodeContents(queryOne(".o_notification_content"));
        const message = range.getBoundingClientRect();
        const button = queryOne(".o_notification_buttons button").getBoundingClientRect();
        const label = queryOne(".o_notification_buttons button span").getBoundingClientRect();
        // Beside the message, or wrapped below it on a narrow screen
        const beside = button.top < message.bottom && button.bottom > message.top;
        expect(beside ? button.left - message.right : button.top - message.bottom).toBeGreaterThan(
            4
        );
        expect(label.left - button.left).toBeGreaterThan(8);
        expect(button.height).toBeGreaterThan(31);
    });

    test("the announcement goes away when the device switches back", async () => {
        await openLightPage("auto");
        await switchDevice("dark");
        expect(".o_notification").toHaveCount(1);

        await switchDevice("light");
        await runAllTimers();

        expect(".o_notification").toHaveCount(0);
        expect(cookie.get("color_scheme")).toBe("light");
    });

    test("accepting the announcement reloads the page, whose cookie the server moves", async () => {
        await openLightPage("auto");
        await switchDevice("dark");

        await apply();

        expect.verifySteps(["reload"]);
        expect(cookie.get("color_scheme")).toBe("light");
    });

    test("a device already showing another scheme than the page is announced too", async () => {
        // A page kept in its scheme while the device shows the other one, as after a load offline
        await openLightPage("auto", "dark");

        expect(".o_notification").toHaveCount(1);
    });

    test("a switch during a dialog is announced only once the dialog is closed", async () => {
        await openLightPage("auto");
        const closeDialog = await openDialog();

        await switchDevice("dark");
        expect(".o_notification").toHaveCount(0);

        await closeDialog();
        expect(".o_notification").toHaveCount(1);
    });

    test("a dialog opening right after another closes does not flash the announcement", async () => {
        await openLightPage("auto");
        const closeFirst = await openDialog();
        await switchDevice("dark");

        await closeFirst({ settle: false });
        await advanceTime(100);
        expect(".o_notification").toHaveCount(0);
        const closeNext = await openDialog();
        await runAllTimers();
        expect(".o_notification").toHaveCount(0);

        await closeNext();
        expect(".o_notification").toHaveCount(1);
    });

    test("accepting again while the screen is still saving saves and reloads once", async () => {
        const saving = Promise.withResolvers();
        // A screen that saves whenever it is asked whether it can be left
        class SavingScreen extends Component {
            static template = xml`<div class="o_saving_screen">Screen</div>`;
            setup() {
                useSetupAction({
                    beforeLeave: async () => {
                        expect.step("save");
                        await saving.promise;
                        return true;
                    },
                });
            }
        }
        registry.category("actions").add("viin.saving_screen", SavingScreen);
        await openLightPage("auto");
        await getService("action").doAction("viin.saving_screen");
        await animationFrame();
        await switchDevice("dark");

        await contains(".o_notification_buttons button").click();
        await contains(".o_notification_buttons button").click();
        saving.resolve();
        await runAllTimers();

        expect.verifySteps(["save", "reload"]);
    });

    test("a dialog takes the announcement down until it is closed", async () => {
        await openLightPage("auto");
        await switchDevice("dark");
        expect(".o_notification").toHaveCount(1);

        const closeDialog = await openDialog();
        await runAllTimers();
        expect(".o_notification").toHaveCount(0);

        await closeDialog();
        expect(".o_notification").toHaveCount(1);
    });

    test("an announcement the user closed stays closed after a dialog", async () => {
        await openLightPage("auto");
        await switchDevice("dark");
        await contains(".o_notification_close").click();
        await runAllTimers();

        const closeDialog = await openDialog();
        await closeDialog();

        expect(".o_notification").toHaveCount(0);
    });

    test("a device switching again is announced after an earlier announcement was closed", async () => {
        await openLightPage("auto");
        await switchDevice("dark");
        await contains(".o_notification_close").click();
        await runAllTimers();

        await switchDevice("light");
        await switchDevice("dark");

        expect(".o_notification").toHaveCount(1);
    });

    test("a device back to the page's scheme during a dialog leaves nothing to announce", async () => {
        await openLightPage("auto");
        await switchDevice("dark");
        const closeDialog = await openDialog();

        await switchDevice("light");
        await closeDialog();

        expect(".o_notification").toHaveCount(0);
    });

    test("accepting saves a form being edited once, then reloads it", async () => {
        onRpc("viin.notice.gadget", "web_save", () => expect.step("save"));
        await openLightPage("auto");
        await openGadget(1);
        await contains("[name='note'] input").edit("typed", { confirm: false });
        await switchDevice("dark");

        await apply();

        expect.verifySteps(["save", "reload"]);
    });

    test("accepting reloads on the record the form just created", async () => {
        onRpc("viin.notice.gadget", "web_save", () => expect.step("save"));
        await openLightPage("auto");
        patchWithCleanup(location, {
            reload: () => expect.step(`reload record ${router.current.resId}`),
        });
        await openGadget(false);
        await contains("[name='name'] input").edit("New gadget", { confirm: false });
        await switchDevice("dark");

        await apply();

        expect.verifySteps(["save", "reload record 2"]);
    });

    test("accepting keeps the page while the form cannot be saved", async () => {
        onRpc("viin.notice.gadget", "web_save", () => expect.step("save"));
        await openLightPage("auto");
        await openGadget(false);
        await contains("[name='note'] input").edit("typed without a name", { confirm: false });
        await switchDevice("dark");

        await apply();

        expect.verifySteps([]);
        expect("[name='note'] input").toHaveValue("typed without a name");
    });

    /** Press the offer with the server gone, then let core find it back and press again. */
    async function acceptWithoutThenWithServer(server, input, typed) {
        await switchDevice("dark");
        server.down = true;

        await apply();

        expect.verifySteps([]);
        expect(input).toHaveValue(typed);
        expect(".o_notification").toHaveCount(1);

        server.down = false;
        await runAllTimers();
        await animationFrame();
        await apply();

        expect.verifySteps(["save", "reload"]);
    }

    test("accepting with no server saves nothing and keeps the text until it answers", async () => {
        onRpc("viin.notice.gadget", "web_save", () => expect.step("save"));
        const server = await openLightPage("auto");
        await openGadget(1);
        await contains("[name='note'] input").edit("typed", { confirm: false });

        await acceptWithoutThenWithServer(server, "[name='note'] input", "typed");
    });

    test("accepting with no server keeps a new record until it answers", async () => {
        onRpc("viin.notice.gadget", "web_save", () => expect.step("save"));
        const server = await openLightPage("auto");
        await openGadget(false);
        await contains("[name='name'] input").edit("New gadget", { confirm: false });

        await acceptWithoutThenWithServer(server, "[name='name'] input", "New gadget");
    });

    test("choosing an appearance with no server changes and reloads nothing", async () => {
        const server = await openLightPage("light");
        const plugin = getService(ViinThemePlugin);
        server.down = true;

        await plugin.setScheme("dark");
        await runAllTimers();

        expect.verifySteps([]);
        expect(plugin.scheme()).toBe("light");
    });

    test("accepting keeps the page when the connection drops as the form is saved", async () => {
        onRpc("/web/dataset/call_kw/viin.notice.gadget/web_save", () => {
            expect.step("save");
            return new Response("", { status: 502 });
        });
        await openLightPage("auto");
        await openGadget(1);
        await contains("[name='note'] input").edit("typed", { confirm: false });
        await switchDevice("dark");

        await apply();

        expect.verifySteps(["save"]);
    });

    test("accepting waits for the changes core still has to send", async () => {
        onRpc("viin.notice.gadget", "write", () => expect.step("sent"));
        await openLightPage("auto");
        await runAllTimers();
        queueChange();
        await switchDevice("dark");

        await apply();

        expect.verifySteps([]);

        // Core sends what it holds when the connection comes back
        getService(OfflinePlugin).setOffline(true);
        await runAllTimers();
        await animationFrame();
        expect.verifySteps(["sent"]);
        await apply();

        expect.verifySteps(["reload"]);
    });

    test("a change the server refused does not hold the appearance back", async () => {
        await openLightPage("auto");
        await runAllTimers();
        queueChange("Refused");
        await switchDevice("dark");

        await apply();

        expect.verifySteps(["reload"]);
    });

    test("a dialog opened while the server is being asked keeps the page", async () => {
        const answer = Promise.withResolvers();
        const server = await openLightPage("auto");
        await switchDevice("dark");
        server.ping = answer.promise;

        await contains(".o_notification_buttons button").click();
        await openDialog();
        answer.resolve(true);
        await runAllTimers();

        expect.verifySteps([]);
    });

    /** Whether the element drawn on top at the centre of *element* is it or one it holds. */
    function isOnTopAtCentre(element) {
        const { x, y, width, height } = element.getBoundingClientRect();
        return element.contains(document.elementFromPoint(x + width / 2, y + height / 2));
    }

    test.tags("desktop");
    test("a menu opened while the announcement shows is over it", async () => {
        await openLightPage("auto");
        await switchDevice("dark");

        await contains(".o_viin_appearance_toggle").click();
        await animationFrame();

        const notice = queryOne(".o_viin_device_notice").getBoundingClientRect();
        const options = queryAll(".o-dropdown--menu .o_viin_appearance_option");
        const under = options.filter((option) => {
            const { x, y, width, height } = option.getBoundingClientRect();
            const centre = { x: x + width / 2, y: y + height / 2 };
            return (
                centre.x > notice.left &&
                centre.x < notice.right &&
                centre.y > notice.top &&
                centre.y < notice.bottom
            );
        });
        // Without a choice where the announcement is, nothing here is put to the test
        expect(under.length).toBeGreaterThan(0);
        expect(options.filter((option) => !isOnTopAtCentre(option))).toHaveLength(0);
        expect(".o_notification").toHaveCount(1);

        await contains(".o_viin_appearance_toggle").click();
        await animationFrame();

        expect(".o-dropdown--menu").toHaveCount(0);
        expect(isOnTopAtCentre(queryOne(".o_notification_buttons button"))).toBe(true);
    });

    test("a fixed appearance ignores the device", async () => {
        await openLightPage("light");

        await switchDevice("dark");

        expect(".o_notification").toHaveCount(0);
        expect(root.dataset.bsTheme).toBe("light");
        expect(cookie.get("color_scheme")).toBe("light");
    });
});
