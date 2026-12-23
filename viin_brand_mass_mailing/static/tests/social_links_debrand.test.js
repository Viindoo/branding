import { describe, expect, test } from "@odoo/hoot";
import { queryAll } from "@odoo/hoot-dom";
import { defineMailModels, mailModels } from "@mail/../tests/mail_test_helpers";
import {
    assignDialogTestEnv,
    defineModels,
    fields,
    models,
    mountWithCleanup,
    patchWithCleanup,
} from "@web/../tests/web_test_helpers";
import { user } from "@web/core/user";
import { renderToFragment } from "@web/core/utils/render";
import { MassMailingSocialMediaOptionPlugin } from "@mass_mailing/builder/plugins/social_media_option_plugin";
import { ResCompanyUpdateDialog } from "@mass_mailing/builder/components/company_update_dialog";
import { VIINDOO_SOCIAL_LINKS } from "@viin_brand/core/social_links/viindoo_social_links";
import "@viin_brand_mass_mailing/builder/components/company_update_dialog";
import "@viin_brand_mass_mailing/builder/plugins/social_media_option_plugin";

class ResCompany extends models.Model {
    _name = "res.company";

    name = fields.Char();
    social_twitter = fields.Char();
    social_facebook = fields.Char();
    social_github = fields.Char();
    social_linkedin = fields.Char();
    social_youtube = fields.Char();
    social_instagram = fields.Char();
    social_tiktok = fields.Char();
    social_discord = fields.Char();

    _records = mailModels.ResCompany._records;
}

defineMailModels();
defineModels([ResCompany]);

describe.current.tags("desktop");

const BRAND_NAME = /odoo|openerp/i;

const renderedLinks = (socialLinks) => {
    const block = renderToFragment("mass_mailing.social_links", {
        company_id: { id: 1, social_links: socialLinks },
        fillSocialLinks: true,
    });
    return Object.fromEntries(
        [...block.querySelectorAll("a[data-platform]")].map((link) => [
            link.dataset.platform.replace("customLink-", ""),
            link.getAttribute("href"),
        ])
    );
};

test("the social block of the builder links to nobody when the company has no account", () => {
    const links = renderedLinks({});

    expect(Object.keys(links).length).toBeGreaterThan(0);
    expect(Object.values(links).filter((href) => href !== "#")).toEqual([]);
});

test("the social block of the builder keeps the account of the company", () => {
    const links = renderedLinks({ social_facebook: "https://www.facebook.com/our.company" });

    expect(links.social_facebook).toBe("https://www.facebook.com/our.company");
    expect(links.social_linkedin).toBe("#");
});

test("the links added for a user who cannot edit the company link to nobody", () => {
    const values = Reflect.get(MassMailingSocialMediaOptionPlugin.prototype, "baseMediaValues", {});

    expect(Object.keys(values).length).toBeGreaterThan(0);
    expect(Object.values(values).filter((href) => href !== "#")).toEqual([]);
});

test("the account a user gives for a new block takes the place of the empty icon", async () => {
    patchWithCleanup(user, { checkAccessRight: async () => true });
    const block = document.createElement("div");
    const links = document.createElement("span");
    links.className = "s_social_media_links";
    links.append(
        renderToFragment("mass_mailing.social_links", {
            company_id: { id: 1, social_links: {} },
            fillSocialLinks: true,
        })
    );
    block.append(links);
    const own = "https://www.facebook.com/our.company";
    const plugin = Object.assign(Object.create(MassMailingSocialMediaOptionPlugin.prototype), {
        medias: {},
        dependencies: {
            overlayButtons: {
                hideOverlayButtonsUi() {},
                showOverlayButtonsUi() {},
            },
        },
        services: {
            dialog: {
                add(dialog, props, options) {
                    props.onRecordSaved({ social_facebook: own });
                    options.onClose();
                },
            },
        },
    });

    await plugin.handleNoSocialLinks(block, 1);

    const facebook = [...block.querySelectorAll("[data-platform='social_facebook']")];
    expect(facebook.map((link) => link.getAttribute("href"))).toEqual([own]);
});

test("the account fields of the company dialog suggest Viindoo's accounts", async () => {
    assignDialogTestEnv();
    await mountWithCleanup(ResCompanyUpdateDialog, { props: { resId: 1, close: () => {} } });

    const placeholders = Object.fromEntries(
        queryAll("input[name^='social_']").map((input) => [
            input.getAttribute("name"),
            input.getAttribute("placeholder"),
        ])
    );
    for (const [network, href] of Object.entries(VIINDOO_SOCIAL_LINKS)) {
        expect(placeholders[network]).toBe(`e.g. ${href}`);
    }
    for (const placeholder of Object.values(placeholders)) {
        expect(placeholder).not.toMatch(BRAND_NAME);
    }
});
