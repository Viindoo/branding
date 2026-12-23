# The favicon of a company and the favicon of a website are two pictures: each box of the settings
# page shows and changes its own, although website declares a settings field named like the one of
# viin_brand.
from odoo.tests.common import tagged

from odoo.addons.viin_brand.tests.common import FaviconSettingCase

RED = (255, 0, 0)
BLUE = (0, 0, 255)


@tagged('post_install', '-at_install')
class TestCompanyFaviconSettingWithWebsite(FaviconSettingCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company = cls.env['res.company'].create({'name': 'Favicon Website Company'})
        cls.website = cls.env['website'].create({'name': 'Favicon Website', 'company_id': cls.company.id})
        cls.env = cls.env(context=dict(cls.env.context, allowed_company_ids=cls.company.ids))

    def _website_favicons(self):
        return {website.id: website.favicon.content for website in self.env['website'].search([])}

    def test_a_picture_in_the_company_box_changes_the_company_favicon_and_no_website(self):
        websites = self._website_favicons()

        self.save_settings({self.favicon_field(self.COMPANY_BOX): self.picture(RED)})

        with self.subTest(favicon='company'):
            self.assertEqual(self.colour_of(self.company.favicon), RED)
        with self.subTest(favicon='websites'):
            self.assertEqual(self._website_favicons(), websites)

    def test_a_picture_in_the_website_box_changes_the_website_favicon_only(self):
        company_favicon = self.company.favicon.content

        self.save_settings({self.favicon_field(self.WEBSITE_BOX): self.picture(BLUE)})

        self.assertEqual(self.colour_of(self.website.favicon), BLUE)
        self.assertEqual(self.company.favicon.content, company_favicon)

    def test_two_pictures_saved_at_once_reach_their_own_boxes(self):
        self.save_settings({
            self.favicon_field(self.COMPANY_BOX): self.picture(RED),
            self.favicon_field(self.WEBSITE_BOX): self.picture(BLUE),
        })

        self.assertEqual(self.colour_of(self.company.favicon), RED)
        self.assertEqual(self.colour_of(self.website.favicon), BLUE)

    def test_a_company_without_website_takes_the_picture_of_the_company_box(self):
        company = self.env['res.company'].create({'name': 'Favicon Company Without Website'})
        settings_env = self.env(context=dict(self.env.context, allowed_company_ids=company.ids))

        settings_env['res.config.settings'].create(
            {self.favicon_field(self.COMPANY_BOX): self.picture(RED)},
        ).execute()

        self.assertEqual(self.colour_of(company.favicon), RED)
