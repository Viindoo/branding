# Part of Viindoo. See LICENSE file for full copyright and licensing details.
import re

from odoo.tests.common import HttpCase, tagged

# The extension of web_unsplash.UnsplashCredentials sets the href of its two links; the base
# template of core, which keeps the vendor links, is merged with it by the web client.
EXTENSION_HREF_RE = re.compile(r'<attribute name="href">([^<]+)</attribute>')
UNSPLASH_PAGE = (
    'https://viindoo.com/documentation/19.0/applications/websites/website/optimize/'
    'how-to-intergrate-with-free-image-library-at-unsplash.html'
)


@tagged('-at_install', 'post_install')
class TestCredentialsLinks(HttpCase):

    def test_credentials_prompt_links_target_the_viindoo_page_of_this_series(self):
        bundle = self.env['ir.qweb']._get_asset_bundle('web.assets_web', css=False, js=True)
        attachment = bundle.js()
        self.assertTrue(attachment, "web.assets_web must compile to a script")
        script = self.url_open(attachment[0].url).content.decode('utf-8')
        unsplash_hrefs = [
            href for href in EXTENSION_HREF_RE.findall(script) if 'free-image-library-at-unsplash' in href
        ]
        self.assertEqual(unsplash_hrefs, [UNSPLASH_PAGE, UNSPLASH_PAGE])
