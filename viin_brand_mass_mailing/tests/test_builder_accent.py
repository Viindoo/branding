# Part of Viindoo. See LICENSE file for full copyright and licensing details.
#
# The accent of the email builder is the Viindoo cyan: core's neon greens are compiled nowhere in it.
import re

from odoo.tests.common import TransactionCase, tagged

BUILDER_BUNDLE = "mass_mailing.assets_builder"
CORE_NEON = re.compile(
    "#00FDA3|#00FF9E|#DBFE5C|0, ?253, ?163|0, ?255, ?158|219, ?254, ?92", re.IGNORECASE
)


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
