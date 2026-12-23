import { describe, expect, test } from "@odoo/hoot";
import { SnippetModel } from "@html_builder/snippets/snippet_service";

describe.current.tags("headless");

const CORE = "/mass_mailing/static/src/img/snippets_thumbs";

/** The thumbnails the editor shows for blocks core declares with these pictures. */
function shownThumbnails(...sources) {
    const model = new SnippetModel({}, { snippetsName: "blocks", context: {} });
    const blocks = sources
        .map((src) => `<div name="Block" data-oe-thumbnail="${src}"><section></section></div>`)
        .join("");
    const emptyCategories = [
        "snippet_structure",
        "snippet_custom",
        "snippet_content",
        "snippet_custom_content",
    ]
        .map((id) => `<snippets id="${id}"></snippets>`)
        .join("");
    model.computeSnippetTemplates(
        new DOMParser().parseFromString(
            `<snippets id="snippet_groups">${blocks}</snippets>${emptyCategories}`,
            "text/html"
        )
    );
    return model.snippetsByCategory.snippet_groups.map((snippet) => snippet.thumbnailSrc);
}

test("a neon thumbnail of core is shown from its cyan copy", () => {
    expect(shownThumbnails(`${CORE}/thumb_snippets_headers.svg`)).toEqual([
        "/viin_brand_mass_mailing/static/src/img/snippets_thumbs/thumb_snippets_headers.svg",
    ]);
});

test("a thumbnail without a cyan copy is shown as declared", () => {
    const others = [
        `${CORE}/s_badge.svg`,
        "/other_module/static/src/img/snippets_thumbs/thumb_snippets_headers.svg",
    ];

    expect(shownThumbnails(...others)).toEqual(others);
});

test("a block group thumbnail core adds is shown from the module copy under the same name", () => {
    expect(shownThumbnails(`${CORE}/thumb_snippets_later.svg`)).toEqual([
        "/viin_brand_mass_mailing/static/src/img/snippets_thumbs/thumb_snippets_later.svg",
    ]);
});
