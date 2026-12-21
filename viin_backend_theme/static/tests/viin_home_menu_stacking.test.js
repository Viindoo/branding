/** @odoo-module **/

import { animationFrame, expect, test } from "@odoo/hoot";
import { queryFirst } from "@odoo/hoot-dom";
import { redirect } from "@web/core/utils/urls";
import { config as transitionConfig } from "@web/core/transition";
import { ConfirmationDialog } from "@web/core/confirmation_dialog/confirmation_dialog";
import {
    contains,
    defineActions,
    defineMenus,
    defineModels,
    fields,
    getService,
    models,
    onRpc,
    patchWithCleanup,
} from "@web/../tests/web_test_helpers";
import {
    click,
    contains as containsMail,
    defineMailModels,
    MENU_ACTIVE_IDS,
    openMessagingMenu,
    start,
    startServer,
} from "@mail/../tests/mail_test_helpers";

// Business rule: the home menu is drawn over the page, and what a person keeps over every other
// screen stays over it: a chat window opened before the menu is still readable, and a dialog opened
// while the menu is up is in front of it, and what the page keeps sticky (the statusbar of a form)
// goes under it. The rule is the stacking the person sees, so each test asks which element is on top
// at the centre of the thing that must be on top, or under the menu.

defineMailModels();

class StackingGadget extends models.Model {
    _name = "stacking.gadget";

    name = fields.Char({ string: "Name" });
    state = fields.Selection({
        string: "State",
        selection: [
            ["draft", "Draft"],
            ["done", "Done"],
        ],
    });

    _records = [{ id: 1, name: "Gadget", state: "draft" }];

    _views = {
        list: `<list><field name="name"/></list>`,
        form: `
            <form>
                <header>
                    <button name="action_confirm" string="Confirm" type="object"/>
                    <field name="state" widget="statusbar"/>
                </header>
                <sheet><field name="name"/></sheet>
            </form>`,
        search: `<search/>`,
    };
}

defineModels([StackingGadget]);
defineActions([
    {
        id: 9601,
        xml_id: "stacking_gadget_action",
        name: "Gadgets",
        type: "ir.actions.act_window",
        res_model: "stacking.gadget",
        views: [
            [false, "list"],
            [false, "form"],
        ],
    },
]);
defineMenus([{ id: 9602, appID: 9602, name: "Alpha Gadgets", xmlid: "app.alpha", actionID: 9601 }]);

/**
 * Whether the element drawn on top at the centre of the first element matching *selector* is that
 * element or one of its descendants.
 */
function isOnTopAtCentre(selector) {
    const target = queryFirst(selector);
    const { x, y, width, height } = target.getBoundingClientRect();
    return target.contains(document.elementFromPoint(x + width / 2, y + height / 2));
}

/**
 * Stand on a real screen, so that the apps button opens the menu over it: the list of gadgets, or
 * the form of the first gadget (*view* "form") whose header is a sticky statusbar on a desktop.
 */
async function startOnGadgets(view = "list") {
    onRpc("mail.activity", "search_count", () => 0);
    onRpc("res.users", "read", () => [{ viin_home_app_order: false }]);
    redirect(view === "form" ? "/odoo/action-9601/1" : "/odoo/action-9601");
    await start();
    await animationFrame();
    expect(`.o_action_manager .o_${view}_view`).toHaveCount(1, {
        message: "the test needs a real screen to stand on",
    });
}

/** Open the home menu from the navbar apps button and wait for its tiles. */
async function openHomeMenu() {
    await contains(".o_navbar_apps_menu .o_viin_apps_home").click();
    await animationFrame();
    expect(".o_viin_home_overlay").toHaveCount(1, { message: "the home menu is presented" });
}

test.tags("desktop");
test("a chat window opened before the home menu stays over it", async () => {
    patchWithCleanup(transitionConfig, { disabled: true });
    const pyEnv = await startServer();
    pyEnv["discuss.channel"].create({ name: "General" });
    await startOnGadgets();
    await openMessagingMenu(MENU_ACTIVE_IDS.CHANNEL);
    await click(".o-mail-NotificationItem");
    await containsMail(".o-mail-ChatWindow");

    await openHomeMenu();

    expect(isOnTopAtCentre(".o-mail-ChatWindow")).toBe(true, {
        message: "the chat window is the element on top at its own centre",
    });
});

test.tags("desktop");
test("a dialog opened while the home menu is open is over it", async () => {
    patchWithCleanup(transitionConfig, { disabled: true });
    await startOnGadgets();
    await openHomeMenu();

    getService("dialog").add(ConfirmationDialog, { body: "Sure?", confirm() {} });
    await animationFrame();

    expect(".o_dialog").toHaveCount(1);
    expect(isOnTopAtCentre(".o_dialog .modal-content")).toBe(true, {
        message: "the dialog is the element on top at its own centre",
    });
});

test.tags("desktop");
test("the home menu covers the statusbar of a form while a chat window stays over it", async () => {
    patchWithCleanup(transitionConfig, { disabled: true });
    const pyEnv = await startServer();
    pyEnv["discuss.channel"].create({ name: "General" });
    await startOnGadgets("form");
    await openMessagingMenu(MENU_ACTIVE_IDS.CHANNEL);
    await click(".o-mail-NotificationItem");
    await containsMail(".o-mail-ChatWindow");
    expect(".o_form_statusbar").toHaveCount(1, { message: "the form shows a statusbar" });

    await openHomeMenu();

    const statusbar = queryFirst(".o_form_statusbar");
    const { x, y, width, height } = statusbar.getBoundingClientRect();
    const onTopOfStatusbar = document.elementFromPoint(x + width / 2, y + height / 2);
    expect(queryFirst(".o_viin_home_overlay").contains(onTopOfStatusbar)).toBe(true, {
        message: "the home menu covers the statusbar: its buttons and steps are not drawn over it",
    });
    expect(isOnTopAtCentre(".o-mail-ChatWindow")).toBe(true, {
        message: "the chat window opened before the menu is still the element on top at its centre",
    });
});
