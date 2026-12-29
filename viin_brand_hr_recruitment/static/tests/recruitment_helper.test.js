import { describe, expect, test } from "@odoo/hoot";
import { getTemplate } from "@web/core/templates";

describe.current.tags("headless");

test("the empty state of the job positions offers a job position, not sample data", () => {
    const template = getTemplate("hr_recruitment.RecruitmentActionHelper");
    expect(template.querySelectorAll("[t-on-click*='actionCreateJobPosition']")).toHaveLength(1);
    expect(template.querySelectorAll("[t-on-click*='loadRecruitmentScenario']")).toHaveLength(0);
});
