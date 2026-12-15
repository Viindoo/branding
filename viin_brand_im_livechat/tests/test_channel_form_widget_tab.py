# Part of Viindoo. See LICENSE file for full copyright and licensing details.
from odoo.tests.common import TransactionCase, tagged


@tagged('-at_install', 'post_install')
class TestChannelFormWidgetTab(TransactionCase):

    def test_widget_tab_names_viindoo_and_keeps_the_share_url_hint(self):
        arch = self.env['im_livechat.channel'].get_views([[False, 'form']])['views']['form']['arch']
        self.assertNotIn('WITH ODOO', arch)
        self.assertIn('FOR WEBSITES BUILT WITH VIINDOO', arch)
        # the hint to share the support page URL is core text this module must not hide
        self.assertIn('Alternatively, share this URL with your customers or suppliers via email', arch)
