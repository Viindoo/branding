import { describe, expect, test } from "@odoo/hoot";
import {
    contains,
    defineModels,
    fields,
    models,
    mountView,
    webModels,
} from "@web/../tests/web_test_helpers";

// Business rule under protection: "Select all" is offered in the colour of the main button, on a
// computer and on a phone, and still selects every record matching the search. A template extension
// whose xpath matches nothing compiles into the bundle and only fails when the selection box renders.
class Lead extends models.Model {
    name = fields.Char();

    _records = [
        { id: 1, name: "first lead" },
        { id: 2, name: "second lead" },
        { id: 3, name: "third lead" },
    ];
}

const { ResCompany, ResPartner, ResUsers } = webModels;

defineModels([Lead, ResCompany, ResPartner, ResUsers]);

const ARCH = /* xml */ `<list limit="2"><field name="name"/></list>`;

describe("on a computer", () => {
    describe.current.tags("desktop");

    test("Select all carries the main button colour and selects every record", async () => {
        await mountView({ type: "list", resModel: "lead", arch: ARCH });
        await contains("thead .o_list_record_selector input").click();

        expect(".o_selection_box .o_select_domain").toHaveClass("btn-primary");
        expect(".o_selection_box .o_select_domain").not.toHaveClass("btn-info");

        await contains(".o_selection_box .o_select_domain").click();
        expect(".o_selection_box .o_select_domain").toHaveCount(0);
    });
});

describe("on a phone", () => {
    describe.current.tags("mobile");

    test("Select all carries the main button colour and selects every record", async () => {
        await mountView({ type: "list", resModel: "lead", arch: ARCH });
        // a long press selects a row
        const { drop } = await contains(".o_data_row").drag();
        await drop();

        expect(".o_selection_box > .o_select_domain").toHaveClass("btn-primary");
        expect(".o_selection_box > .o_select_domain").not.toHaveClass("btn-info");

        await contains(".o_selection_box > .o_select_domain").click();
        expect(".o_selection_box > .o_select_domain").toHaveCount(0);
    });
});
