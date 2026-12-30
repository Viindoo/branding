# Part of Viindoo. See LICENSE file for full copyright and licensing details.
#
# The label of the primary button of the public website follows its fill: white on the brand purple
# and on a dark brand colour, a dark label on a light or mid-tone one, both at WCAG AA 4.5:1, and on a
# button the theme outlines a label that reads on the page. The tests read the compiled bundle, as a
# browser would.
from odoo.tests.common import TransactionCase, tagged

from odoo.addons.viin_brand.tests.test_brand_cascade_compile import (
    BACKGROUND_PROPS,
    BRAND_PURPLE,
    WCAG_AA_NORMAL_TEXT,
    WHITE,
    _computed_value,
    _contrast_ratio,
    _iter_rules,
    _normalize_colour,
)
from odoo.addons.viin_brand.tests.test_dark_gray_ramp_compile import _root_value

FRONTEND_BUNDLE = "web.assets_frontend"
LIGHT_PRIMARY_SCSS = "viin_brand_html_editor/static/tests/scss/light_primary.scss"
BRAND_VARIABLES_SCSS = "viin_brand/static/src/scss/brand_variables.scss"
MODULE_SCSS = "viin_brand_html_editor/static/src/scss/primary_button_contrast.scss"

# The global button, and the one of the first colour combination of the website blocks.
BUTTONS = (
    ("btn-primary", frozenset()),
    ("btn-fill-primary", frozenset({"o_cc1"})),
)
# The global button, and the one of the dark colour combination of the website blocks.
SITE_AND_DARK_BLOCK = (("btn-primary", frozenset()), ("btn-primary", frozenset({"o_cc5"})))
# For each interaction: the classes the button gains and the pseudo-classes that hold.
STATES = {
    "resting": (frozenset(), frozenset()),
    "hover": (frozenset(), frozenset({"hover"})),
    "focus": (frozenset(), frozenset({"focus", "focus-visible"})),
    "active": (frozenset({"active"}), frozenset({"active", "first-child"})),
}


@tagged("post_install", "-at_install")
class HtmlEditorPrimaryButtonTest(TransactionCase):

    def _frontend_css(self, **context):
        qweb = self.env["ir.qweb"].with_context(**context)
        bundle = qweb._get_asset_bundle(FRONTEND_BUNDLE, css=True, js=False)
        return "".join(attachment.raw.decode() for attachment in bundle.css())

    def _add_scss(self, bundle_name, scss, directive="append"):
        url = "/_custom/viin_brand_html_editor/tests/%s.scss" % bundle_name
        self.env["ir.attachment"].create({"name": url, "url": url, "raw": scss.encode()})
        self.env["ir.asset"].create(
            {"name": url, "bundle": bundle_name, "path": url, "directive": directive}
        )

    def _use_palette_colours(self, colours):
        """Give the default palette these colours, the way a website theme does."""
        entries = ", ".join("'%s': %s" % item for item in colours.items())
        self._add_scss(
            "web._assets_primary_variables",
            "$o-color-palettes: map-merge($o-color-palettes, ('base-1': map-merge("
            "map-get($o-color-palettes, 'base-1'), (%s))));" % entries,
        )

    def _declarations(self, css, selector):
        """The declarations of every ``selector`` rule, the last one winning."""
        return {
            name.strip(): value.strip()
            for _order, rule_selector, body in _iter_rules(css) if rule_selector == selector
            for name, separator, value in (part.partition(":") for part in body.split(";"))
            if separator
        }

    def _button_colours(self, css, buttons=BUTTONS, states=tuple(STATES)):
        """Yield ``(description, label, fill)`` of each button in each state.

        ``fill`` is None for a button without background.
        """
        for button_class, ancestors in buttons:
            for state in states:
                classes, pseudo_classes = STATES[state]
                element = {
                    "classes": frozenset({"btn", button_class}) | classes,
                    "states": pseudo_classes,
                    "ancestors": ancestors,
                    "prev_sibling": frozenset(),
                }
                description = "%s, %s" % (" ".join([*ancestors, button_class]), state)
                label = _computed_value(css, [element], ("color",))
                fill = _computed_value(css, [element], BACKGROUND_PROPS)
                self.assertTrue(label and fill, "no compiled label or fill for %s" % description)
                yield description, _normalize_colour(label), _normalize_colour(fill)

    def test_primary_button_label_is_white_on_the_brand_purple(self):
        colours = list(self._button_colours(self._frontend_css()))

        self.assertEqual(colours[0][2], BRAND_PURPLE)
        for description, label, fill in colours:
            with self.subTest(description):
                self.assertEqual(label, WHITE, "label of %s on %s" % (description, fill))

    def test_primary_button_label_reads_on_a_light_primary_colour(self):
        self.env["ir.asset"].create({
            "name": "light primary colour",
            "bundle": "web._assets_primary_variables",
            "directive": "before",
            "target": BRAND_VARIABLES_SCSS,
            "path": LIGHT_PRIMARY_SCSS,
        })

        for description, label, fill in self._button_colours(self._frontend_css()):
            with self.subTest(description):
                self.assertNotEqual(fill, BRAND_PURPLE, "the light colour did not reach %s" % description)
                self.assertNotEqual(label, WHITE, "label of %s on %s" % (description, fill))
                self.assertGreaterEqual(
                    _contrast_ratio(label, fill), WCAG_AA_NORMAL_TEXT,
                    "label %s of %s does not read on %s" % (label, description, fill),
                )

    def test_outlined_primary_button_label_reads_on_a_light_page(self):
        """An outlined primary button has no background: its label must read on the page itself,
        while a filled primary button of the same website keeps its white label.
        """
        if "website.assets" not in self.env:
            self.skipTest("the outline style of the buttons is a theme option of website")
        website = self.env["website"].search([], limit=1)
        self.env["website.assets"].with_context(website_id=website.id).make_scss_customization(
            "/website/static/src/scss/options/user_values.scss", {"btn-primary-outline": "true"},
        )
        css = self._frontend_css(website_id=website.id)
        page = _normalize_colour(_root_value(css, "body-bg"))

        self.assertEqual(page, WHITE, "the website page is not light")
        # The button on the page and in the first colour combination, that of the header.
        outlined = (("btn-primary", frozenset()), ("btn-primary", frozenset({"o_cc1"})))
        for description, label, fill in self._button_colours(css, outlined, ("resting",)):
            with self.subTest(description):
                self.assertIsNone(fill, "the outline option did not reach %s" % description)
                self.assertNotEqual(label, WHITE, "label of %s" % description)
                self.assertGreaterEqual(
                    _contrast_ratio(label, page), WCAG_AA_NORMAL_TEXT,
                    "label %s of %s does not read on the page %s" % (label, description, page),
                )

        filled = (("btn-fill-primary", frozenset()), ("btn-fill-primary", frozenset({"o_cc1"})))
        for description, label, fill in self._button_colours(css, filled, ("resting",)):
            with self.subTest(description):
                self.assertEqual(fill, BRAND_PURPLE, "%s is not filled" % description)
                self.assertEqual(label, WHITE, "label of %s on %s" % (description, fill))

    def test_primary_button_label_reads_on_an_amber_and_on_an_orange_colour(self):
        """White reads at 1.86:1 on the amber and 3.58:1 on the orange: neither may keep it."""
        self._use_palette_colours({"o-cc1-btn-primary": "#F5B21A", "o-cc5-btn-primary": "#E8590C"})

        for description, label, fill in self._button_colours(self._frontend_css(), SITE_AND_DARK_BLOCK):
            with self.subTest(description):
                self.assertNotEqual(fill, BRAND_PURPLE, "the colour did not reach %s" % description)
                self.assertGreaterEqual(
                    _contrast_ratio(label, fill), WCAG_AA_NORMAL_TEXT,
                    "label %s of %s does not read on %s" % (label, description, fill),
                )

    def test_primary_button_label_stays_white_on_a_dark_colour(self):
        self._use_palette_colours({"o-cc1-btn-primary": "#157A43", "o-cc5-btn-primary": "#157A43"})

        for description, label, fill in self._button_colours(self._frontend_css(), SITE_AND_DARK_BLOCK):
            with self.subTest(description):
                self.assertNotEqual(fill, BRAND_PURPLE, "the colour did not reach %s" % description)
                self.assertEqual(label, WHITE, "label of %s on %s" % (description, fill))
                self.assertGreaterEqual(_contrast_ratio(label, fill), WCAG_AA_NORMAL_TEXT)

    def test_primary_button_label_is_white_in_every_stock_colour_combination(self):
        buttons = tuple(("btn-primary", frozenset({"o_cc%s" % number})) for number in range(1, 6))

        for description, label, fill in self._button_colours(self._frontend_css(), buttons):
            with self.subTest(description):
                self.assertEqual(label, WHITE, "label of %s on %s" % (description, fill))
                self.assertGreaterEqual(_contrast_ratio(label, fill), WCAG_AA_NORMAL_TEXT)

    def test_outlined_primary_button_keeps_the_colour_of_its_outline(self):
        """A website can outline its primary buttons: no background, the text in the colour of
        the outline, so never white text on a light page."""
        # The variable the outline option of the website editor sets.
        self._add_scss("web._assets_frontend_helpers", "$o-btn-outline-defaults: ('primary',);", "prepend")
        css = self._frontend_css()

        for button_class, ancestors in SITE_AND_DARK_BLOCK:
            element = {
                "classes": frozenset({"btn", button_class}),
                "states": frozenset(),
                "ancestors": ancestors,
                "prev_sibling": frozenset(),
            }
            with self.subTest(" ".join([*ancestors, button_class])):
                label = _normalize_colour(_computed_value(css, [element], ("color",)))
                fill = _computed_value(css, [element], BACKGROUND_PROPS)
                outline = _computed_value(css, [element], ("--btn-border-color",))
                self.assertIsNone(_normalize_colour(fill), "the button is filled")
                self.assertEqual(label, _normalize_colour(outline))
                self.assertNotEqual(label, WHITE)

    def test_secondary_and_outline_buttons_are_not_affected(self):
        self._use_palette_colours({
            "o-cc1-btn-primary": "#F5B21A",
            "o-cc1-btn-secondary": "#E8590C",
            "o-cc5-btn-primary": "#E8590C",
            "o-cc5-btn-secondary": "#E8590C",
        })
        selectors = [
            block + button
            for block in ("", ".o_cc5 ")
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
