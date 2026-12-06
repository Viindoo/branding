from odoo.tests.common import HttpCase, TransactionCase, tagged
from odoo.tools import convert_file


@tagged("post_install", "-at_install")
class TestAuthOauthOdooProvider(TransactionCase):
    """The Odoo.com Accounts provider is a sign-in provider like Google or Facebook.

    Its record stays, so core and whatever relies on it keep working; it is off until an
    administrator allows it in Settings > Users & Companies > OAuth Providers.
    """

    def test_the_odoo_accounts_provider_is_kept_and_off(self):
        provider = self.env.ref("auth_oauth.provider_openerp", raise_if_not_found=False)
        self.assertTrue(provider, "the 'Odoo.com Accounts' provider record must stay")
        self.assertFalse(provider.enabled, "the 'Odoo.com Accounts' provider must be off by default")

    def test_an_administrator_choice_survives_a_module_update(self):
        provider = self.env.ref("auth_oauth.provider_openerp")
        provider.enabled = True

        convert_file(self.env, "viin_brand_auth_oauth", "data/auth_oauth_data.xml", None, mode="update")

        self.assertTrue(provider.enabled, "updating the module must not turn off a provider an administrator allowed")


@tagged("post_install", "-at_install")
class TestAuthOauthOdooProviderLogin(HttpCase):

    def test_the_login_page_offers_no_odoo_accounts_button(self):
        provider = self.env.ref("auth_oauth.provider_openerp")
        response = self.url_open("/web/login")
        self.assertEqual(response.status_code, 200)
        self.assertNotIn(provider.body, response.text)

        provider.enabled = True
        response = self.url_open("/web/login")
        self.assertIn(provider.body, response.text, "an allowed provider is offered on the login page")
