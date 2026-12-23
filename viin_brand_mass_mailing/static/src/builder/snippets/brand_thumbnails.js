import { SnippetModel } from "@html_builder/snippets/snippet_service";
import { patch } from "@web/core/utils/patch";

// Core draws its block thumbnails with a neon green accent: this module ships a cyan copy of every
// one of them under the same file name.
const CORE_THUMBNAILS = "/mass_mailing/static/src/img/snippets_thumbs/thumb_snippets_";
const BRAND_THUMBNAILS = "/viin_brand_mass_mailing/static/src/img/snippets_thumbs/thumb_snippets_";

patch(SnippetModel.prototype, {
    computeSnippetTemplates(snippetsDocument) {
        super.computeSnippetTemplates(snippetsDocument);
        for (const snippet of Object.values(this.snippetsByCategory).flat()) {
            if (snippet.thumbnailSrc?.startsWith(CORE_THUMBNAILS)) {
                snippet.thumbnailSrc = snippet.thumbnailSrc.replace(
                    CORE_THUMBNAILS,
                    BRAND_THUMBNAILS
                );
            }
        }
    },
});
