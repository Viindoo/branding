import { registry } from "@web/core/registry";
import { addSessionExpiredNotifications } from "./session_expired_notifications";

addSessionExpiredNotifications(registry.category("error_notifications"));
