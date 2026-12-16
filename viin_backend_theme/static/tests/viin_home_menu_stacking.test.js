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
    start,
    startServer,
} from "@mail/../tests/mail_test_helpers";

// Business rule: the home menu is drawn over the page, and what a person keeps over every other
// screen stays over it: a chat window opened before the menu is still readable, and a dialog opened
// while the menu is up is in front of it. The rule is the stacking the person sees, so each test
// asks which element is on top at the centre of the thing that must be on top.

defineMailModels();

class StackingGadget extends models.Model {
    _name = "stacking.gadget";

    name = fields.Char({ string: "Name" });

    _records = [{ id: 1, name: "Gadget" }];

    _views = {
        list: `<list><field name="name"/></list>`,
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
        views: [[false, "list"]],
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

/** Stand on a real screen, so that the apps button opens the menu over it. */
async function startOnGadgets() {
    onRpc("mail.activity", "search_count", () => 0);
    onRpc("res.users", "read", () => [{ viin_home_app_order: false }]);
    redirect("/odoo/action-9601");
    await start();
    await animationFrame();
    expect(".o_action_manager .o_list_view").toHaveCount(1, {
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
    await click(".o_menu_systray i[aria-label='Messages']");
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
