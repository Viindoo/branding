from odoo.tests.common import TransactionCase, tagged


@tagged('-at_install', 'post_install')
class TestWelcomeMessage(TransactionCase):

    def _welcome_body(self, lang):
        self.env['res.lang']._activate_lang(lang)
        user = self.env['res.users'].with_context(no_reset_password=True).create({
            'name': 'Brand Welcome User',
            'login': 'brand_welcome_user',
            'email': 'brand.welcome@example.com',
            'lang': lang,
        })
        channel = user.with_context(lang=lang)._init_odoobot()
        return channel.message_ids[0].body

    def test_welcome_message_names_viindoo_in_english(self):
        body = str(self._welcome_body('en_US'))
        self.assertIn("Viindoo's chat helps employees", body)
        self.assertNotIn('Odoo', body)

    def test_welcome_message_names_viindoo_in_vietnamese(self):
        body = str(self._welcome_body('vi_VN'))
        self.assertIn('Viindoo', body)
        self.assertNotIn('Odoo', body)
        self.assertNotIn("chat helps employees", body, "the sentence must be translated")
