import { MessagingMenu } from "@mail/core/public_web/messaging_menu";

import { patch } from "@web/core/utils/patch";

patch(MessagingMenu.prototype, {
    /** The install request is worded "Install Odoo" by core; only the brand is replaced. */
    get installationRequest() {
        const request = super.installationRequest;
        return { ...request, displayName: request.displayName.replace(/Odoo/g, "Viindoo") };
    },
});
