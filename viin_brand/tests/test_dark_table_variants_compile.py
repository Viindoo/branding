# Part of Viindoo. See LICENSE file for full copyright and licensing details.
#
# A table row carrying a Bootstrap contextual variant (`table-secondary` on the Total row of the
# project Profitability section, `table-info` on a selected list row, ...) is readable in the dark
# scheme whether the surface paints the variant's band or drops it: core's project panel sets
# `.o_rightpanel .table { --table-bg: transparent }`, so the text sits on the dark panel itself.
# The light scheme keeps a pale band under darker text.
#
# Every contrast is the W3C WCAG 2.x formula of test_brand_cascade_compile.py.
from odoo.tests.common import TransactionCase, tagged

from .test_brand_cascade_compile import (
    DARK_BODY_BG,
    DARK_BUNDLE,
    WCAG_AA_NORMAL_TEXT,
    _COMMENT_RE,
    _contrast_ratio,
    _normalize_colour,
    _relative_luminance,
)
from .test_dark_gray_ramp_compile import _last_value

# The light bundle that web.assets_web_dark includes, so a light and a dark compile of the same
# variant are compared on the same bundle chain.
LIGHT_BUNDLE = "web.assets_web"

# The six semantic variants. `table-light` and `table-dark` are scheme-invariant by design (core
# media chrome uses `$light` / `$dark` in both schemes) and are left out.
SEMANTIC_VARIANTS = ("primary", "secondary", "success", "info", "warning", "danger")


@tagged("post_install", "-at_install")
class TestDarkTableVariantsCompile(TransactionCase):
    """Contextual table variants keep a readable text colour in both schemes."""

    def _css(self, bundle_name):
        bundle = self.env["ir.qweb"]._get_asset_bundle(bundle_name, css=True, js=False)
        attachments = bundle.css() or self.env["ir.attachment"]
        css = "".join(
            (attachment.raw or b"").decode("utf-8", "replace") for attachment in attachments
        )
        self.assertTrue(css.strip(), "%s compiled to empty CSS." % bundle_name)
        return _COMMENT_RE.sub("", css)

    def _colour(self, css, variant, prop):
        selector = ".table-%s" % variant
        value = _last_value(css, selector, prop)
        self.assertIsNotNone(value, "no %s declared on %s" % (prop, selector))
        colour = _normalize_colour(value)
        self.assertIsNotNone(colour, "%s on %s is not a colour: %r" % (prop, selector, value))
        return colour

    def test_table_variant_text_reads_on_the_dark_panel_and_on_its_own_band_in_dark(self):
        """The variant's text colour reaches AA both on the dark panel (surface drops the band, as
        the project right panel does) and on the variant's own band (surface keeps it)."""
        css = self._css(DARK_BUNDLE)
        for variant in SEMANTIC_VARIANTS:
            with self.subTest(variant=variant):
                text = self._colour(css, variant, "--table-color")
                band = self._colour(css, variant, "--table-bg")
                self.assertGreaterEqual(
                    _contrast_ratio(text, DARK_BODY_BG), WCAG_AA_NORMAL_TEXT,
                    ".table-%s text %s on the dark panel %s." % (variant, text, DARK_BODY_BG),
                )
                self.assertGreaterEqual(
                    _contrast_ratio(text, band), WCAG_AA_NORMAL_TEXT,
                    ".table-%s text %s on its band %s." % (variant, text, band),
                )

    def test_table_variant_bands_stay_pale_under_near_black_text_in_light(self):
        """The light bundle web.assets_web, the one web.assets_web_dark includes, paints a pale band
        under darker text that reaches AA."""
        css = self._css(LIGHT_BUNDLE)
        for variant in SEMANTIC_VARIANTS:
            with self.subTest(variant=variant):
                band = self._colour(css, variant, "--table-bg")
                text = self._colour(css, variant, "--table-color")
                self.assertGreater(
                    _relative_luminance(band), _relative_luminance(text),
                    ".table-%s band %s is not lighter than its text %s." % (variant, band, text),
                )
                self.assertGreaterEqual(
                    _contrast_ratio(text, band), WCAG_AA_NORMAL_TEXT,
                    ".table-%s text %s on its band %s." % (variant, text, band),
                )
