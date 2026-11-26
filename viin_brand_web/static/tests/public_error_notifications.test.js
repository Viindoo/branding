import { expect, test } from "@odoo/hoot";
import { patchTranslations } from "@web/../tests/web_test_helpers";
import { Registry } from "@web/core/registry";
import {
    brandSessionExpiredNotifications,
    SESSION_EXPIRED_EXCEPTIONS,
} from "@viin_brand_web/public/session_expired_notifications";

// The public notifications are registered by web/static/src/public/error_notifications.js,
// which is not loaded in the unit test bundle: it would turn the errors of every other test
// into notifications. The branding is checked on a registry shaped like the public one.
function publicNotifications() {
    const reload = () => {};
    const sessionExpired = {
        title: "Odoo Session Expired",
        message: "Your Odoo session expired. The current page is about to be refreshed.",
        buttons: [{ text: "Ok", click: reload, close: true }],
    };
    const notifications = new Registry();
    for (const key of SESSION_EXPIRED_EXCEPTIONS) {
        notifications.add(key, sessionExpired);
    }
    notifications.add("504", { title: "Request timeout", message: "The operation was interrupted." });
    return { notifications, reload };
}

for (const key of SESSION_EXPIRED_EXCEPTIONS) {
    test(`the public notification of ${key} reads the Viindoo brand, not Odoo`, () => {
        patchTranslations();
        const { notifications, reload } = publicNotifications();

        brandSessionExpiredNotifications(notifications);

        const notification = notifications.get(key);
        expect(notification.title.toString()).toMatch(/Viindoo/);
        expect(notification.title.toString()).not.toMatch(/Odoo/);
        expect(notification.message.toString()).toMatch(/Viindoo/);
        expect(notification.message.toString()).not.toMatch(/Odoo/);
        expect(notification.buttons[0].click).toBe(reload);
    });
}

test("the other public notifications keep their own title and message", () => {
    patchTranslations();
    const { notifications } = publicNotifications();

    brandSessionExpiredNotifications(notifications);

    expect(notifications.get("504")).toEqual({
        title: "Request timeout",
        message: "The operation was interrupted.",
    });
});
