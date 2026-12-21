import { describe, expect, test } from "@odoo/hoot";
import { getTemplate } from "@web/core/templates";

describe.current.tags("headless");

test("the Unsplash credentials links lead to the Viindoo Unsplash guide of this series, not to Odoo", () => {
    const links = [...getTemplate("web_unsplash.UnsplashCredentials").querySelectorAll("a")];

    expect(links.length).toBeGreaterThan(0);
    for (const link of links) {
        const url = new URL(link.getAttribute("href"));
        expect(url.hostname).toBe("viindoo.com");
        expect(url.pathname).toBe(
            "/documentation/20.0/applications/websites/website/optimize/how-to-intergrate-with-free-image-library-at-unsplash.html"
        );
    }
});
