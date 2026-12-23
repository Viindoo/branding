# Part of Viindoo. See LICENSE file for full copyright and licensing details.
#
# The accent of the website builder is the Viindoo cyan: core's neon greens are compiled nowhere in it.
import re

from odoo.tests.common import TransactionCase, tagged

from odoo.addons.viin_brand.tests.test_brand_cascade_compile import _iter_rules, _normalize_colour

BUILDER_BUNDLE = "website.website_builder_assets"
CORE_NEON = re.compile(
    "#00FDA3|#00FF9E|#DBFE5C|0, ?253, ?163|0, ?255, ?158|219, ?254, ?92", re.IGNORECASE
)
BRAND_CYAN = "#00bbce"


@tagged("post_install", "-at_install")
class TestBuilderAccent(TransactionCase):

    def _css(self):
        bundle = self.env["ir.qweb"]._get_asset_bundle(BUILDER_BUNDLE, css=True, js=False)
        css = "".join(
            (attachment.raw or b"").decode("utf-8", "replace") for attachment in (bundle.css() or [])
        )
        self.assertTrue(css.strip(), "%s compiled to empty CSS" % BUILDER_BUNDLE)
        return css

    def test_the_editor_paints_no_neon_green(self):
        self.assertEqual(CORE_NEON.findall(self._css()), [])

    def test_the_save_button_is_filled_with_the_brand_cyan(self):
        fills = {
            _normalize_colour(value)
            for _order, selector, body in _iter_rules(self._css())
            if selector.endswith(".btn-success")
            for value in re.findall(r"--btn-bg:\s*([^;}]+)", body)
        }

        self.assertEqual(fills, {BRAND_CYAN})
