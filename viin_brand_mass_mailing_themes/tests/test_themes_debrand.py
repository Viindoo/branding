# Part of Viindoo. See LICENSE file for full copyright and licensing details.
import re
from urllib.parse import urlparse

from lxml import html

from odoo.tests.common import HttpCase, new_test_user, tagged

SOCIAL_HOSTS = (
    "facebook.com",
    "linkedin.com",
    "twitter.com",
    "x.com",
    "instagram.com",
    "tiktok.com",
)
SOCIAL_THEMES = {
    "event",
    "blogging",
    "coupon",
    "magazine",
    "bignews",
    "promotion",
    "coffeebreak",
    "training",
    "catalog",
    "terms_update",
    "event_updates",
    "newsletter",
}
NEUTRAL_SAMPLES = ("newsletter", "bignews", "event", "roadshow1", "roadshow2")
# Scale-Up is the business game Odoo publishes
VENDOR_MARKS = re.compile(r"odoo|openerp|tinyerp|viindoo|scale-up", re.IGNORECASE)
# Sample pictures that show the logo, stand, signature or screens of Odoo or Viindoo
BRANDED_PICTURES = re.compile(
    r"/mass_mailing_themes/static/src/img/("
    r"theme_event/|theme_bignews/s_picture_default_image_2|theme_newsletter/FPsignature|"
    r"theme_imgs/(newsletter|bignews|event|roadshow_schedule|roadshow_followup)_thumb)"
    r"|image_shape/mass_mailing_themes\.s_picture_default_image_2"
    r"|viin_brand_mass_mailing_themes/static/src/img/theme_default/"
)
CSS_URL = re.compile(r"url\(['\"]?([^'\")]+)")


@tagged("post_install", "-at_install")
class TestMailingThemesDebrand(HttpCase):
    """The themes offered by the mailing designer are sample content a company
    sends under its own name.
    """

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company_links = {
            "social_facebook": "https://facebook.com/company-brand",
            "social_linkedin": "https://linkedin.com/company/company-brand",
            "social_twitter": "https://twitter.com/company-brand",
            "social_instagram": "https://instagram.com/company-brand",
            "social_tiktok": "https://tiktok.com/@company-brand",
        }
        cls.env.company.write(cls.company_links)
        cls.env.company.write({
            "name": "Acme Trading",
            "street": "12 Harbour Street",
            "city": "Springfield",
            "email": "hello@acme.example.com",
        })
        cls.marketer = new_test_user(
            cls.env,
            login="themes_marketer",
            groups="base.group_user,mass_mailing.group_mass_mailing_user",
        )

    def _themes(self, lang="en_US"):
        if lang != "en_US":
            self.env["res.lang"]._activate_lang(lang)
            self.env["ir.module.module"]._load_module_terms(
                ["mass_mailing", "mass_mailing_themes", "viin_brand_mass_mailing_themes"],
                [lang],
                overwrite=True,
            )
            self.env.transaction.invalidate_ormcache("templates")
        picker = html.fromstring(
            self.env["ir.ui.view"]
            .with_user(self.marketer)
            .with_context(lang=lang)
            .render_public_asset("mass_mailing.email_designer_themes")
        )
        return {
            theme.get("data-name"): theme for theme in picker.xpath("//div[@data-name][@title]")
        }

    def _drop_company_links(self):
        self.env.company.write(dict.fromkeys(self.company_links, False))

    @staticmethod
    def _social_hrefs(theme):
        hrefs = []
        for href in theme.xpath(".//a/@href"):
            host = urlparse(href).hostname or ""
            if any(host == h or host.endswith("." + h) for h in SOCIAL_HOSTS):
                hrefs.append(href)
        return hrefs

    @staticmethod
    def _picture_urls(theme):
        urls = set(theme.xpath(".//img/@src"))
        for style in theme.xpath(".//*/@style"):
            urls.update(CSS_URL.findall(style))
        # The theme picker appends these suffixes to the thumbnail stem.
        urls.update(theme.get("data-img") + suffix for suffix in ("_small.webp", "_large.webp"))
        return urls

    def test_every_theme_opens_in_every_language(self):
        english = self._themes()
        self.assertLessEqual(set(NEUTRAL_SAMPLES), set(english))
        for lang in ("vi_VN", "fr_FR", "de_DE"):
            with self.subTest(lang=lang):
                localized = self._themes(lang)
                self.assertEqual(set(localized), set(english))
                # the catalogs are loaded, so the themes are composed from translated views
                self.assertNotEqual(
                    localized["event"].text_content(), english["event"].text_content()
                )

    def test_no_theme_advertises_odoo_or_viindoo(self):
        for lang, has_links in (
            ("en_US", True), ("vi_VN", True), ("en_US", False), ("vi_VN", False),
        ):
            if not has_links:
                self._drop_company_links()
            for name, theme in self._themes(lang).items():
                with self.subTest(theme=name, lang=lang, company_links=has_links):
                    shown = [theme.text_content()]
                    shown += theme.xpath(".//@href | .//@alt | .//@title | .//@aria-label")
                    self.assertFalse(VENDOR_MARKS.findall(" ".join(shown)))

    def test_theme_social_links_are_the_company_links(self):
        with_links = {
            name: hrefs
            for name, theme in self._themes().items()
            if (hrefs := self._social_hrefs(theme))
        }
        self.assertLessEqual(
            SOCIAL_THEMES, set(with_links), "These themes must show social links"
        )
        for name, hrefs in with_links.items():
            self.assertTrue(
                set(hrefs) <= set(self.company_links.values()),
                "Theme %s must link the company accounts, got %s" % (name, hrefs),
            )

    def test_theme_links_no_social_account_the_company_does_not_have(self):
        self._drop_company_links()
        for name, theme in self._themes().items():
            with self.subTest(theme=name):
                self.assertFalse(self._social_hrefs(theme))

    def test_newsletter_is_signed_with_the_sending_company(self):
        newsletter = self._themes()["newsletter"]
        text = newsletter.text_content()
        self.assertIn("12 Harbour Street", text)
        self.assertIn("Springfield", text)
        self.assertIn("mailto:hello@acme.example.com", newsletter.xpath(".//a/@href"))

    def test_no_theme_offers_a_picture_of_odoo_or_viindoo(self):
        for name, theme in self._themes().items():
            with self.subTest(theme=name):
                branded = sorted(
                    url for url in self._picture_urls(theme) if BRANDED_PICTURES.search(url)
                )
                self.assertFalse(branded)

    def test_pictures_of_the_neutral_samples_are_served(self):
        themes = self._themes()
        for name in NEUTRAL_SAMPLES:
            for url in sorted(self._picture_urls(themes[name])):
                if not url.startswith("/") or url.startswith("/web/image/res.company/"):
                    continue
                with self.subTest(theme=name, url=url):
                    response = self.url_open(url)
                    self.assertEqual(response.status_code, 200)
                    self.assertTrue(response.headers["Content-Type"].startswith("image/"))

    def test_big_news_phone_picture_is_drawn_inside_the_device_frame(self):
        [url] = [
            src
            for src in self._themes()["bignews"].xpath(".//img/@src")
            if src.startswith("/html_editor/image_shape/")
        ]
        response = self.url_open(url)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.headers["Content-Type"].startswith("image/svg+xml"))

    def test_pictures_of_emails_already_saved_stay_served(self):
        # addresses that saved copies of the event theme keep pointing to
        for filename in (
            "s_default_img_header_logo.png",
            "s_default_img_1.png",
            "s_default_img_2.png",
            "s_default_img_3.png",
        ):
            url = "/viin_brand_mass_mailing_themes/static/src/img/theme_default/" + filename
            with self.subTest(url=url):
                self.assertEqual(self.url_open(url).status_code, 200)
