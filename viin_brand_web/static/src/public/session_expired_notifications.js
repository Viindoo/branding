import { _t } from "@web/core/l10n/translation";

export const SESSION_EXPIRED_EXCEPTIONS = [
    "odoo.http.SessionExpiredException",
    "werkzeug.exceptions.Forbidden",
];

/**
 * The public website registers its expired session notification with the product name in its
 * title and message. The terms below are the ones of the backend dialog, so the module
 * translations cover them in every language. Only the title and message change; the rest of
 * the notification (type, buttons...) is kept.
 *
 * @param {import("@web/core/registry").Registry} notifications the "error_notifications" registry
 */
export function brandSessionExpiredNotifications(notifications) {
    for (const key of SESSION_EXPIRED_EXCEPTIONS) {
        if (!notifications.contains(key)) {
            continue;
        }
        notifications.add(
            key,
            {
                ...notifications.get(key),
                title: _t("Viindoo Session Expired"),
                message: _t(
                    "Your Viindoo session expired. The current page is about to be refreshed."
                ),
            },
            { force: true }
        );
    }
}
