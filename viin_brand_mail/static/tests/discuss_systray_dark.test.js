/** @odoo-module **/
/* Copyright 2026 Viindoo
 * License: OPL-1 */

import { expect, test, withFetch } from "@odoo/hoot";
import { getBundle, loadCSS } from "@web/core/assets";
import { globalCachedFetch } from "@web/../tests/_framework/module_set.hoot";

// The dark scheme is a bundle of its own (web.assets_web_dark) that the browser loads in place of
// the light one. The test page is the light one, so the dark stylesheet is loaded on top of it,
// the way it is loaded in a browser, and the rules that win are read from the page.

/** The background colour the last rule of the page gives *selector* when hovered. */
function backgroundOnHover(selector) {
    let background = "";
    for (const sheet of document.styleSheets) {
        for (const rule of sheet.cssRules) {
            const selectors = (rule.selectorText || "").split(",").map((part) => part.trim());
            if (selectors.includes(`${selector}:hover`) && rule.style.backgroundColor) {
                background = rule.style.backgroundColor;
            }
        }
    }
    return background;
}

test("in the dark scheme the Discuss button of the top bar does not turn white on hover", async () => {
    const { cssLibs } = await withFetch(globalCachedFetch, () => getBundle("web.assets_web_dark"));
    await Promise.all(cssLibs.map((url) => loadCSS(url)));

    // The icons of the top bar are white: a white shade over the button hides its icon.
    expect(backgroundOnHover(".o-mail-DiscussSystray-class")).not.toBe("rgb(255, 255, 255)");
    expect(backgroundOnHover(".o-mail-DiscussSystray-class")).not.toBe("");
});
