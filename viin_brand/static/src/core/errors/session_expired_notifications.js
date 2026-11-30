import { _t } from "@web/core/l10n/translation";

export const SESSION_EXPIRED_EXCEPTIONS = [
    "odoo.http.session.SessionExpiredException",
    "werkzeug.exceptions.Forbidden",
];

/**
 * Registers the notification the website, the portal and the public pages show when the session
 * expired, in place of core's one that names the product.
 *
 * @param {import("@web/core/registry").Registry} notifications the "error_notifications" registry
 */
export function addSessionExpiredNotifications(notifications) {
    const sessionExpired = {
        title: _t("Session Expired"),
        message: _t("Your Viindoo session expired. The current page is about to be refreshed."),
        buttons: [
            {
                text: _t("Ok"),
                click: () => window.location.reload(true),
                close: true,
            },
        ],
    };
    for (const exceptionName of SESSION_EXPIRED_EXCEPTIONS) {
        notifications.add(exceptionName, sessionExpired, { force: true });
    }
}
