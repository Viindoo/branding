import { describe, expect, test } from "@odoo/hoot";
import { queryText } from "@odoo/hoot-dom";
import {
    makeDialogMockEnv,
    mountWithCleanup,
    patchTranslations,
} from "@web/../tests/web_test_helpers";
import { Registry } from "@web/core/registry";
import { SessionExpiredDialog } from "@web/core/errors/error_dialogs";
import {
    addSessionExpiredNotifications,
    SESSION_EXPIRED_EXCEPTIONS,
} from "@viin_brand/core/errors/session_expired_notifications";

describe.current.tags("desktop");

// The backend shows a dialog when the session expired; core names the product in its title and
// its message.
test("the session expired dialog never names Odoo and tells the session is a Viindoo one", async () => {
    const env = await makeDialogMockEnv();
    await mountWithCleanup(SessionExpiredDialog, { env, props: { close() {} } });

    expect("header .modal-title").toHaveText("Session Expired");
    const message = queryText("main p");
    expect(message).toInclude("Viindoo");
    expect(message).not.toInclude("Odoo");
});

// The website, the portal and the public pages show a notification instead. Core registers it in
// web/static/src/public/error_notifications.js, which is not loaded in the unit test bundle: it
// would turn the errors of every other test into notifications. The notification is checked on a
// registry holding core's entries.
function publicNotifications() {
    const notifications = new Registry();
    const coreSessionExpired = {
        title: "Odoo Session Expired",
        message: "Your Odoo session expired. The current page is about to be refreshed.",
    };
    for (const exceptionName of SESSION_EXPIRED_EXCEPTIONS) {
        notifications.add(exceptionName, coreSessionExpired);
    }
    notifications.add("504", { title: "Request timeout", message: "The operation was interrupted." });
    return notifications;
}

for (const exceptionName of SESSION_EXPIRED_EXCEPTIONS) {
    test(`the public notification of ${exceptionName} never names Odoo`, () => {
        patchTranslations();
        const notifications = publicNotifications();

        addSessionExpiredNotifications(notifications);

        const notification = notifications.get(exceptionName);
        expect(notification.title.toString()).toBe("Session Expired");
        expect(notification.message.toString()).toInclude("Viindoo");
        expect(notification.message.toString()).not.toInclude("Odoo");
        expect(notification.buttons.map((button) => button.text.toString())).toEqual(["Ok"]);
    });
}

test("the other public notifications keep their own title and message", () => {
    const notifications = publicNotifications();

    addSessionExpiredNotifications(notifications);

    expect(notifications.get("504")).toEqual({
        title: "Request timeout",
        message: "The operation was interrupted.",
    });
});
