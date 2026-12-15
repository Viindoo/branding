# Part of Viindoo. See LICENSE file for full copyright and licensing details.
import re

from odoo.tests.common import TransactionCase, tagged
from odoo.tools import file_open

MAPPING_PATH = 'viin_brand/static/src/views/widgets/documentation_link/viindoo_mapping_url.js'
VENDOR_ANALYTICS = 'https://www.odoo.com/documentation/19.0/applications/websites/website/reporting/analytics.html'
VENDOR_UNSPLASH = 'https://www.odoo.com/documentation/19.0/applications/websites/website/optimize/unsplash.html'
VIINDOO_OPTIMIZE = 'https://viindoo.com/documentation/19.0/applications/websites/website/optimize/'


@tagged('-at_install', 'post_install')
class TestDocumentationLinks(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        with file_open(MAPPING_PATH) as f:
            source = f.read()
        cls.mapping = dict(re.findall(r'"(https?://[^"]+)":\s*"([^"]*)"', source))

    def test_website_settings_help_links_reach_viindoo_documentation(self):
        expected = {
            VENDOR_ANALYTICS + '#analytics-google-analytics':
                VIINDOO_OPTIMIZE + 'how-to-track-your-website-s-traffic-in-google-analytics.html',
            VENDOR_ANALYTICS + '#analytics-plausible':
                VIINDOO_OPTIMIZE + 'how-to-track-your-website-s-traffic-with-plausible.html',
            VENDOR_UNSPLASH + '#generate-an-unsplash-access-key':
                VIINDOO_OPTIMIZE + 'how-to-intergrate-with-free-image-library-at-unsplash.html',
            VENDOR_UNSPLASH:
                VIINDOO_OPTIMIZE + 'how-to-intergrate-with-free-image-library-at-unsplash.html',
        }
        for vendor_url, viindoo_url in expected.items():
            with self.subTest(vendor_url=vendor_url):
                self.assertEqual(self.mapping.get(vendor_url), viindoo_url)
