from odoo.tests.common import tagged

from .common import FaviconSettingCase


@tagged('post_install', '-at_install')
class TestCompanyFaviconSetting(FaviconSettingCase):

    def test_a_picture_in_the_company_box_becomes_the_favicon_of_the_current_company_only(self):
        other = self.env['res.company'].create({'name': 'Favicon Other Company'})
        other_favicon = other.favicon.content

        self.save_settings({self.favicon_field(self.COMPANY_BOX): self.picture('red')})

        self.assertEqual(self.colour_of(self.env.company.favicon), (255, 0, 0))
        self.assertEqual(other.favicon.content, other_favicon)
