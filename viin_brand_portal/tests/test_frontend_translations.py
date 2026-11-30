# Part of Viindoo. See LICENSE file for full copyright and licensing details.
from odoo.tests.common import HttpCase, tagged


@tagged("post_install", "-at_install")
class TestFrontendTranslations(HttpCase):
    """The public, portal and website pages load the translations of viin_brand, whose catalog
    carries the texts of the notifications and dialogs it registers there."""

    def test_the_frontend_translations_route_serves_viin_brand(self):
        response = self.url_open("/website/translations?lang=en_US")

        self.assertEqual(response.status_code, 200)
        self.assertIn("viin_brand", response.json()["modules"])
