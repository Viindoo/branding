import "@web/public/error_notifications";
import { registry } from "@web/core/registry";
import { brandSessionExpiredNotifications } from "./session_expired_notifications";

brandSessionExpiredNotifications(registry.category("error_notifications"));
