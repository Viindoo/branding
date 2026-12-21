// Guards: the home menu landings (boot, missing action) take no error: an error of a request opens
// its dialog over the landing, as in core. Driven by tests/test_tours.py.

import { registry } from "@web/core/registry";
import { rpc } from "@web/core/network/rpc";

// A request of the model of the failing action that the server refuses, left unhandled as the error
// of a button of the page is: its error opens the dialog of the error service.
const failRequest = () =>
    rpc("/web/dataset/call_kw/res.partner/web_search_read", {
        model: "res.partner",
        method: "web_search_read",
        args: [[["x_no_such_field", "=", 1]]],
        kwargs: { specification: { name: {} } },
    });

const expectErrorDialog = {
    content: "a later error of a request opens its dialog",
    trigger: ".modal .o_error_dialog",
};

registry.category("web_tour.tours").add("viin_landing_error_dialog_tour", {
    steps: () => [
        {
            content: "the home menu is the landing of the boot",
            trigger: ".o_viin_home_menu",
        },
        {
            content: "an error of a request opens its dialog over the boot landing",
            trigger: "body",
            run: () => {
                failRequest();
            },
        },
        {
            content: "the error dialog is open",
            trigger: ".modal .o_error_dialog",
        },
    ],
});

registry.category("web_tour.tours").add("viin_missing_action_landing_tour", {
    steps: () => [
        {
            content: "the list of an action that loads",
            trigger: ".o_list_renderer",
        },
        {
            content: "the history goes to an action that does not exist",
            trigger: "body",
            run: () => {
                window.history.pushState({}, "", "/odoo/viin-missing-action");
                window.dispatchEvent(new PopStateEvent("popstate", { state: {} }));
            },
        },
        {
            content: "the home menu is the landing of the missing action",
            trigger: ".o_viin_home_menu",
        },
        {
            content: "the user acts on the page",
            trigger: "body",
            run: () => {
                document.body.dispatchEvent(new PointerEvent("pointerdown", { bubbles: true }));
            },
        },
        {
            content: "an error of the model of the replaced list that comes after is not taken",
            trigger: "body",
            run: () => {
                failRequest();
            },
        },
        expectErrorDialog,
    ],
});
