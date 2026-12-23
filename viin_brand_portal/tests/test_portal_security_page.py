# Part of Viindoo. See LICENSE file for full copyright and licensing details.
from urllib.parse import urlparse

from lxml import html

from odoo.tests.common import HttpCase, new_test_user, tagged


@tagged("post_install", "-at_install")
class TestPortalSecurityPage(HttpCase):

    def test_the_api_key_documentation_of_a_portal_user_is_that_of_viindoo(self):
        self.env["ir.config_parameter"].set_bool("portal.allow_api_keys", True)
        new_test_user(self.env, login="portal_api_keys", groups="base.group_portal")
        self.authenticate("portal_api_keys", "portal_api_keys")

        response = self.url_open("/my/security?debug=1")

        self.assertEqual(response.status_code, 200)
        links = html.fromstring(response.content).xpath(
            "//section[.//button[contains(@class, 'o_portal_new_api_key')]]/h4/a")
        self.assertEqual(len(links), 1, "a portal user allowed to create API keys reads their documentation")
        target = urlparse(links[0].get("href"))
        self.assertEqual(target.netloc, "viindoo.com")
        self.assertTrue(target.path.startswith("/documentation/20.0/"), target.path)
