import re

from odoo.tests.common import TransactionCase, tagged

FRONTEND_BUNDLE = "web.assets_frontend"
MODULE_SCSS = "viin_brand_html_editor/static/src/scss/viin_brand_html_editor.common.scss"

# Contrast ratio of WCAG 2.1 SC 1.4.3 for normal-size text.
WCAG_AA_NORMAL_TEXT = 4.5
WHITE = "#ffffff"

# The two places a primary button gets its background from: the palette's first
# colour combination (the whole site) and a combination applied on a block.
SITE, DARK_BLOCK = "", ".o_cc5 "
# Rest, hover (also keyboard focus) and pressed.
STATES = ("", "hover-", "active-")


@tagged("post_install", "-at_install")
class PrimaryButtonContrastTest(TransactionCase):
    """The text of a filled primary button follows the colour it sits on."""

    def _use_palette_colours(self, colours):
        """Give the default palette these colours, the way a website theme does."""
        entries = ", ".join("'%s': %s" % item for item in colours.items())
        self._add_scss(
            "web._assets_primary_variables",
            "$o-color-palettes: map-merge($o-color-palettes, ('base-1': map-merge("
            "map-get($o-color-palettes, 'base-1'), (%s))));" % entries,
        )

    def _add_scss(self, bundle, scss, directive="append"):
        url = "/_custom/viin_brand_html_editor/tests/%s.scss" % bundle
        self.env["ir.attachment"].create({"name": url, "url": url, "raw": scss.encode()})
        self.env["ir.asset"].create({"name": url, "bundle": bundle, "path": url, "directive": directive})

    def _frontend_css(self):
        bundle = self.env["ir.qweb"]._get_asset_bundle(FRONTEND_BUNDLE, css=True, js=False)
        css = "".join(attachment.raw.decode() for attachment in bundle.css())
        self.assertFalse(bundle.css_errors, "web.assets_frontend did not compile")
        return re.sub(r"/\*.*?\*/", "", css, flags=re.DOTALL)

    def _declarations(self, css, selector):
        """Return the declarations of every rule listing ``selector``, last one winning."""
        declarations = {}
        for selectors, body in re.findall(r"([^{}]+)\{([^{}]*)\}", css):
            if selector not in [part.strip() for part in selectors.split(",")]:
                continue
            for declaration in body.split(";"):
                name, separator, value = declaration.partition(":")
                if separator:
                    declarations[name.strip()] = value.strip()
        return declarations

    def _button_colours(self, css, block, state):
        """Return the (text, background) a primary button shows in ``block`` and ``state``."""
        variables = self._declarations(css, ".btn-primary")
        variables.update(self._declarations(css, block + ".btn-primary"))
        text = variables["--btn-%scolor" % state]
        # An important `color` on the button beats the state's variable.
        for selector in [".btn-primary"] + [".btn-primary:hover"] * (state == "hover-"):
            forced = self._declarations(css, selector).get("color", "")
            if forced.endswith("!important"):
                text = forced[: -len("!important")]
        return self._hex(text), self._hex(variables["--btn-%sbg" % state])

    def _hex(self, value):
        value = value.strip().lower()
        value = {"white": WHITE, "black": "#000000"}.get(value, value)
        self.assertRegex(value, r"^#([0-9a-f]{3}){1,2}$", "not an opaque colour")
        if len(value) == 4:
            value = "#" + "".join(digit * 2 for digit in value[1:])
        return value

    def _contrast(self, colour_a, colour_b):
        """Contrast ratio per the WCAG 2.1 definition of relative luminance."""
        def luminance(colour):
            red, green, blue = (
                channel / 12.92 if channel <= 0.03928 else ((channel + 0.055) / 1.055) ** 2.4
                for channel in (int(colour[offset:offset + 2], 16) / 255 for offset in (1, 3, 5))
            )
            return 0.2126 * red + 0.7152 * green + 0.0722 * blue

        darker, lighter = sorted((luminance(colour_a), luminance(colour_b)))
        return (lighter + 0.05) / (darker + 0.05)

    def test_light_primary_buttons_stay_readable(self):
        """White reads at 1.86:1 on the amber and 3.58:1 on the orange: neither may keep it."""
        self._use_palette_colours({"o-cc1-btn-primary": "#F5B21A", "o-cc5-btn-primary": "#E8590C"})
        css = self._frontend_css()
        for block in (SITE, DARK_BLOCK):
            for state in STATES:
                with self.subTest(block=block, state=state):
                    text, background = self._button_colours(css, block, state)
                    self.assertGreaterEqual(
                        self._contrast(text, background), WCAG_AA_NORMAL_TEXT,
                        "%s on %s" % (text, background),
                    )

    def test_dark_primary_buttons_keep_white_text(self):
        self._use_palette_colours({"o-cc1-btn-primary": "#157A43", "o-cc5-btn-primary": "#157A43"})
        css = self._frontend_css()
        for block in (SITE, DARK_BLOCK):
            for state in STATES:
                with self.subTest(block=block, state=state):
                    text, background = self._button_colours(css, block, state)
                    self.assertEqual(text, WHITE, "on %s" % background)
                    self.assertGreaterEqual(self._contrast(text, background), WCAG_AA_NORMAL_TEXT)

    def test_stock_colours_keep_white_text_on_primary_buttons(self):
        css = self._frontend_css()
        for block in [SITE] + [".o_cc%s " % number for number in range(1, 6)]:
            for state in STATES:
                with self.subTest(block=block, state=state):
                    text, background = self._button_colours(css, block, state)
                    self.assertEqual(text, WHITE, "on %s" % background)
                    self.assertGreaterEqual(self._contrast(text, background), WCAG_AA_NORMAL_TEXT)

    def test_outlined_primary_button_keeps_the_colour_of_its_outline(self):
        """A website can outline its primary buttons: no background, the text in the colour of
        the outline, so never white text on a light page."""
        # The variable the outline option of the website editor sets.
        self._add_scss("web._assets_frontend_helpers", "$o-btn-outline-defaults: ('primary',);", "prepend")
        css = self._frontend_css()
        for block in (SITE, DARK_BLOCK):
            with self.subTest(block=block):
                button = self._declarations(css, ".btn-primary")
                button.update(self._declarations(css, block + ".btn-primary"))
                self.assertNotIn("--btn-bg", button)
                self.assertEqual(button["--btn-color"], button["--btn-border-color"])
                self.assertNotEqual(self._hex(button["--btn-color"]), WHITE)
                for selector in (".btn-primary", ".btn-primary:hover", block + ".btn-primary"):
                    self.assertNotIn(
                        "!important", self._declarations(css, selector).get("color", ""),
                        "%s forces a colour on the outlined button" % selector)

    def test_secondary_and_outline_buttons_are_not_affected(self):
        self._use_palette_colours({
            "o-cc1-btn-primary": "#F5B21A",
            "o-cc1-btn-secondary": "#E8590C",
            "o-cc5-btn-primary": "#E8590C",
            "o-cc5-btn-secondary": "#E8590C",
        })
        selectors = [
            block + button
            for block in (SITE, DARK_BLOCK)
            for button in (".btn-secondary", ".btn-outline-secondary", ".btn-outline-primary")
        ]
        css = self._frontend_css()
        with_module = [self._declarations(css, selector) for selector in selectors]

        self.env["ir.asset"].create({
            "name": "without the module's stylesheet",
            "bundle": FRONTEND_BUNDLE,
            "directive": "remove",
            "path": MODULE_SCSS,
        })
        css = self._frontend_css()
        without_module = [self._declarations(css, selector) for selector in selectors]

        self.assertTrue(all(without_module), "a button variant is missing from the bundle")
        self.assertEqual(with_module, without_module)
