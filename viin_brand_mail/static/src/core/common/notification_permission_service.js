import { notificationPermissionService } from "@mail/core/common/notification_permission_service";

import { patch } from "@web/core/utils/patch";

/**
 * Core words the two toasts of the notification permission request with the product name
 * ("Odoo will send notifications on this device!"). Only the brand in the already translated
 * text is replaced, so the translation of every language still applies.
 */
patch(notificationPermissionService, {
    async start(env, services) {
        const notification = {
            ...services.notification,
            add: (message, options) =>
                services.notification.add(
                    typeof message === "string" ? message.replace(/Odoo/g, "Viindoo") : message,
                    options
                ),
        };
        return super.start(env, { ...services, notification });
    },
});
