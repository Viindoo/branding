/** @odoo-module **/

import { expect, test } from "@odoo/hoot";
import { advanceTime } from "@odoo/hoot-mock";
import { patchWithCleanup } from "@web/../tests/web_test_helpers";
import { browser } from "@web/core/browser/browser";

// Business rule: a click-everywhere walk that cannot go on after a page reload is over. The walk
// core saved must not outlive it, or every later page load would start clicking again unasked.

test("a walk resumed on a page that never shows a screen is not resumed again", async () => {
    // No web client at all, so no first screen ever shows up.
    patchWithCleanup(odoo, { __WOWL_DEBUG__: undefined });
    patchWithCleanup(browser.console, { error: () => expect.step("walk gave up") });
    browser.localStorage.setItem("running.clickbot", "{}");

    window.clickEverywhere(undefined, false, {});
    // The wait for the first screen is a chain of short timers: let them follow one another for
    // longer than the walk is ready to wait.
    for (let i = 0; i < 1200 && browser.localStorage.getItem("running.clickbot"); i++) {
        await advanceTime(25, { animationFrame: false });
    }

    expect(browser.localStorage.getItem("running.clickbot")).toBe(null);
    expect.verifySteps(["walk gave up"]);
});
