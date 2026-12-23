import { patch } from "@web/core/utils/patch";
import { MassMailingSocialMediaOptionPlugin } from "@mass_mailing/builder/plugins/social_media_option_plugin";

// The links added for a user who cannot edit the company lead nowhere: the email is the
// company's, and no other account may be linked in its name.
patch(MassMailingSocialMediaOptionPlugin.prototype, {
    get baseMediaValues() {
        return Object.fromEntries(
            Object.keys(super.baseMediaValues).map((platform) => [platform, "#"])
        );
    },

    async handleNoSocialLinks(snippetEl) {
        await super.handleNoSocialLinks(...arguments);
        // A header or footer block already holds an empty icon per network: it takes the account
        // the user just gave, so no second icon sits next to it.
        for (const [platform, href] of Object.entries(this.getMedias())) {
            const [first, ...added] = snippetEl.querySelectorAll(`[data-platform="${platform}"]`);
            if (added.length && first.getAttribute("href") === "#") {
                first.setAttribute("href", href);
                added.forEach((link) => link.remove());
            }
        }
    },
});
