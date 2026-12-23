import { animationFrame, describe, expect, queryAllTexts, test } from "@odoo/hoot";
import { registry } from "@web/core/registry";
import {
    contains,
    defineMenus,
    defineModels,
    fields,
    mountWithCleanup,
    onRpc,
} from "@web/../tests/web_test_helpers";
import { mailModels } from "@mail/../tests/mail_test_helpers";

// The home-menu search ranks what was typed against an app or menu entry: a whole word first, then
// the start of a word, then letters in one run, then the initials of the words. Accents are
// optional, and letters merely appearing in order count only when nothing better exists.

class ResUsers extends mailModels.ResUsers {
    viin_home_app_order = fields.Char();
}
defineModels({ ...mailModels, ResUsers });

async function mountHomeMenu() {
    onRpc("mail.activity", "search_count", () => 0);
    onRpc("res.users", "read", () => [{ viin_home_app_order: false }]);
    await mountWithCleanup(registry.category("actions").get("viin_home_menu"), { props: {} });
    await animationFrame();
}

async function search(query) {
    await contains(".o_viin_home_search_input").edit(query, { confirm: false });
    await animationFrame();
}

const appNames = () => queryAllTexts(".o_viin_home_app_name");
const menuNames = () => queryAllTexts(".o_viin_home_menu_item_name");

describe("home menu search ranking in Vietnamese", () => {
    // The apps holding the weaker matches come first in the menu order, so only the ranking can put
    // "Phiếu nhập kho" above them.
    const menus = [
        {
            id: 10,
            name: "Học online",
            actionID: 1,
            children: [{ id: 11, appID: 10, name: "Khóa học", actionID: 1 }],
        },
        {
            id: 20,
            name: "Hóa đơn",
            actionID: 1,
            children: [{ id: 21, appID: 20, name: "Điều khoản thanh toán", actionID: 1 }],
        },
        { id: 30, name: "Khảo sát", actionID: 1 },
        {
            id: 40,
            name: "Tồn kho",
            actionID: 1,
            children: [{ id: 41, appID: 40, name: "Phiếu nhập kho", actionID: 1 }],
        },
    ];

    test("a whole word wins and letters scattered in a name do not match", async () => {
        defineMenus(menus);
        await mountHomeMenu();

        await search("kho");

        expect(appNames()).toEqual(["Tồn kho"]);
        expect(menuNames()).toEqual(["Phiếu nhập kho", "Khóa học", "Điều khoản thanh toán"]);
    });

    test("an entry is found with or without the accents typed", async () => {
        defineMenus(menus);
        await mountHomeMenu();

        await search("khoa");
        expect(menuNames()).toInclude("Khóa học");

        await search("khóa");
        expect(menuNames()).toInclude("Khóa học");

        await search("dieu");
        expect(menuNames()).toEqual(["Điều khoản thanh toán"]);
    });

    test("a name starting with Đ is found by typing D", async () => {
        // "Diễm" holds the typed letters, so the letters-in-order fallback stays out of the way
        defineMenus([
            {
                id: 10,
                name: "Bán hàng",
                actionID: 1,
                children: [
                    { id: 11, appID: 10, name: "Đơn hàng", actionID: 1 },
                    { id: 12, appID: 10, name: "Khách của Diễm", actionID: 1 },
                ],
            },
            { id: 20, name: "Điểm bán hàng", actionID: 1 },
        ]);
        await mountHomeMenu();

        await search("diem");
        expect(appNames()).toEqual(["Điểm bán hàng"]);

        await search("don");
        expect(menuNames()).toEqual(["Đơn hàng"]);
    });

    test("letters in order still find an app when nothing better does", async () => {
        defineMenus(menus);
        await mountHomeMenu();

        await search("tnk");

        expect(appNames()).toEqual(["Tồn kho"]);
    });
});

describe("home menu search ranking of apps", () => {
    test("a whole word ranks above a word start, which ranks above letters inside a word", async () => {
        defineMenus([
            { id: 10, name: "Wholesale", actionID: 1 },
            { id: 20, name: "Salesforce Notes", actionID: 1 },
            { id: 30, name: "Flash Sale", actionID: 1 },
        ]);
        await mountHomeMenu();

        await search("sale");

        expect(appNames()).toEqual(["Flash Sale", "Salesforce Notes", "Wholesale"]);
    });

    test("initials find an app even when menu entries hold the letters", async () => {
        defineMenus([
            {
                id: 10,
                name: "Employees",
                actionID: 1,
                children: [{ id: 11, appID: 10, name: "Job Positions", actionID: 1 }],
            },
            { id: 20, name: "Point of Sale", actionID: 1 },
        ]);
        await mountHomeMenu();

        await search("pos");

        expect(appNames()).toEqual(["Point of Sale"]);
        expect(menuNames()).toEqual(["Job Positions"]);
    });

    test("letters in one run rank above initials", async () => {
        defineMenus([
            { id: 10, name: "Point of Sale", actionID: 1 },
            { id: 20, name: "Compose", actionID: 1 },
        ]);
        await mountHomeMenu();

        await search("pos");

        expect(appNames()).toEqual(["Compose", "Point of Sale"]);
    });
});
