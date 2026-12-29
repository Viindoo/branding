import { describe, expect, test } from "@odoo/hoot";
import { getTemplate } from "@web/core/templates";

describe.current.tags("headless");

test("the empty state of the attendances offers the kiosk, not sample data", () => {
    for (const screen of ["Regular", "Mobile"]) {
        const template = getTemplate(`hr_attendance.AttendanceActionHelper${screen}Screen`);
        const kiosk = template.querySelectorAll("[t-on-click*='LoadTryKiosk'] > img");
        expect(kiosk).toHaveLength(1);
        expect(kiosk[0]).toHaveAttribute(
            "src",
            "/viin_brand_hr_attendance/static/img/mock-tablet.png"
        );
        expect(template.querySelectorAll("[t-on-click*='loadAttendanceScenario']")).toHaveLength(0);
    }
});
