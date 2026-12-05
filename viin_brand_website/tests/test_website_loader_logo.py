import re

from odoo.tests.common import HttpCase, tagged

BRAND_LOGO = 'Viindoo-logo.svg'
COMMENT_RE = re.compile(r'/\*.*?\*/', re.S)
LOGO_VARIABLE_RULE_RE = re.compile(r'([^{}]+)\{([^{}]*--configurator-logo\s*:[^{}]*)\}')


@tagged('-at_install', 'post_install')
class TestWebsiteLoaderLogo(HttpCase):

    def test_loader_shown_while_the_website_is_built_carries_the_brand_logo(self):
        """The "Building your website" and "Finalizing" screen paints its logo from
        --configurator-logo set on its own element; the configurator screens set the
        variable on theirs. Both must resolve to the brand logo, never to core's."""
        bundle = self.env['ir.qweb']._get_asset_bundle('web.assets_web', css=True, js=False)
        attachment = bundle.css()
        self.assertTrue(attachment, "web.assets_web must compile to a stylesheet")
        css = self.url_open(attachment[0].url).content.decode('utf-8')
        self.assertNotIn(
            '## CSS error message ##', css,
            "web.assets_web is a compile-error stylesheet, no conclusion can be drawn from it")

        css = COMMENT_RE.sub('', css)  # the bundle precedes each file by a comment naming it
        branded_selectors = set()
        for selectors, declarations in LOGO_VARIABLE_RULE_RE.findall(css):
            if BRAND_LOGO in declarations:
                branded_selectors.update(s.strip() for s in selectors.split(','))
        self.assertIn('.o_configurator_odoo_logo', branded_selectors)
        self.assertIn('.o_website_loader_odoo_logo', branded_selectors)
