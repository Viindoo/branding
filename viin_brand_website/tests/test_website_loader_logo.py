# Part of Viindoo. See LICENSE file for full copyright and licensing details.
import re

from odoo.tests.common import HttpCase, tagged

BRAND_LOGO = 'Viindoo-logo.svg'
COMMENT_RE = re.compile(r'/\*.*?\*/', re.S)
RULE_RE = re.compile(r'([^{}]+)\{([^{}]*)\}')
LOADER_LOGO = '.o_website_loader_odoo_logo'


@tagged('-at_install', 'post_install')
class TestWebsiteLoaderLogo(HttpCase):

    def test_loader_shown_while_the_website_is_built_carries_the_brand_logo(self):
        """The "Building your website" and "Finalizing" screen paints its logo from the
        .o_website_loader_odoo_logo element; the brand override must bind to that element."""
        bundle = self.env['ir.qweb']._get_asset_bundle('web.assets_backend', css=True, js=False)
        attachment = bundle.css()
        self.assertTrue(attachment, "web.assets_backend must compile to a stylesheet")
        css = self.url_open(attachment[0].url).content.decode('utf-8')
        self.assertNotIn(
            '## CSS error message ##', css,
            "web.assets_backend is a compile-error stylesheet, no conclusion can be drawn from it")

        css = COMMENT_RE.sub('', css)  # the bundle precedes each file by a comment naming it
        branded_selectors = set()
        for selectors, declarations in RULE_RE.findall(css):
            if BRAND_LOGO in declarations:
                branded_selectors.update(s.strip() for s in selectors.split(','))
        self.assertTrue(
            any(selector.endswith(LOADER_LOGO) for selector in branded_selectors),
            "the loader logo must be overridden by the Viindoo logo, found: %s" % sorted(branded_selectors))
