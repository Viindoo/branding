import { animationFrame, describe, expect, runAllTimers, test } from "@odoo/hoot";
import {
    contains,
    defineModels,
    fields,
    onRpc,
    patchWithCleanup,
} from "@web/../tests/web_test_helpers";
import { mailModels, start } from "@mail/../tests/mail_test_helpers";
import { location } from "@web/core/browser/browser";
import { cookie } from "@web/core/browser/cookie";

// The appearance choices live in the top bar on a wide screen and in the user menu on a phone,
// where the top bar has no room for them.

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
defineModels({ ...mailModels, ResUsers });

const IN_BODY = { root: document.body };
const choice = (value) => `.o_user_menu_mobile .o_viin_appearance_option[data-value='${value}']`;

async function openPhoneUserMenu() {
    await start();
    await contains(".o_mobile_menu_toggle").click();
    await animationFrame();
}

describe("appearance choices on a phone", () => {
    test.tags("mobile");
    test("the user menu applies and keeps the density chosen", async () => {
        await openPhoneUserMenu();

        await contains(choice("compact"), IN_BODY).click();
        await animationFrame();

        expect(document.documentElement.dataset.viinDensity).toBe("compact");
        expect(cookie.get("viin_density")).toBe("compact");
        expect(document.body.querySelector(choice("compact"))).toHaveAttribute(
            "aria-checked",
            "true"
        );
    });

    test.tags("mobile");
    test("the user menu saves the appearance chosen and reloads with it", async () => {
        let written;
        onRpc("res.users", "write", ({ args }) => {
            written = args[1];
            return true;
        });
        onRpc("/web/webclient/version_info", () => true);
        patchWithCleanup(location, { reload: () => expect.step("reload") });
        cookie.set("color_scheme", "light");
        await openPhoneUserMenu();

        await contains(choice("dark"), IN_BODY).click();
        await runAllTimers();

        expect(written).toEqual({ viin_color_scheme: "dark" });
        expect(cookie.get("color_scheme")).toBe("light");
        expect.verifySteps(["reload"]);
    });
});

describe("appearance choices on a wide screen", () => {
    test.tags("desktop");
    test("the user menu does not repeat what the top bar offers", async () => {
        await start();

        await contains(".o_user_menu").click();
        await animationFrame();

        expect(".o_viin_appearance_toggle").toHaveCount(1);
        expect(".o_viin_appearance_option").toHaveCount(0);
    });
});
