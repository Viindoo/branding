# Part of Viindoo. See LICENSE file for full copyright and licensing details.
#
# The label of the primary button of the public website follows its fill: white on the brand purple,
# and on a light brand colour the dark label core picks. The tests read the compiled bundle, as a
# browser would.
from odoo.tests.common import TransactionCase, tagged

from odoo.addons.viin_brand.tests.test_brand_cascade_compile import (
    BACKGROUND_PROPS,
    BRAND_PURPLE,
    WCAG_AA_NORMAL_TEXT,
    WHITE,
    _computed_value,
    _contrast_ratio,
    _normalize_colour,
)

FRONTEND_BUNDLE = "web.assets_frontend"
LIGHT_PRIMARY_SCSS = "viin_brand_html_editor/static/tests/scss/light_primary.scss"
BRAND_VARIABLES_SCSS = "viin_brand/static/src/scss/brand_variables.scss"

# The global button, and the one of the first colour combination of the website blocks.
BUTTONS = (
    ("btn-primary", frozenset()),
    ("btn-fill-primary", frozenset({"o_cc1"})),
)
# For each interaction: the classes the button gains and the pseudo-classes that hold.
STATES = {
    "resting": (frozenset(), frozenset()),
    "hover": (frozenset(), frozenset({"hover"})),
    "focus": (frozenset(), frozenset({"focus", "focus-visible"})),
    "active": (frozenset({"active"}), frozenset({"active", "first-child"})),
}


@tagged("post_install", "-at_install")
class HtmlEditorPrimaryButtonTest(TransactionCase):

    def _button_colours(self):
        """Yield ``(description, label, fill)`` of every primary button in every state."""
        bundle = self.env["ir.qweb"]._get_asset_bundle(FRONTEND_BUNDLE, css=True, js=False)
        css = "".join(attachment.raw.decode() for attachment in bundle.css())
        for button_class, ancestors in BUTTONS:
            for state, (classes, pseudo_classes) in STATES.items():
                element = {
                    "classes": frozenset({"btn", button_class}) | classes,
                    "states": pseudo_classes,
                    "ancestors": ancestors,
                    "prev_sibling": frozenset(),
                }
                description = "%s, %s" % (button_class, state)
                label = _computed_value(css, [element], ("color",))
                fill = _computed_value(css, [element], BACKGROUND_PROPS)
                self.assertTrue(label and fill, "no compiled label or fill for %s" % description)
                yield description, _normalize_colour(label), _normalize_colour(fill)

    def test_primary_button_label_is_white_on_the_brand_purple(self):
        colours = list(self._button_colours())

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

        for description, label, fill in self._button_colours():
            with self.subTest(description):
                self.assertNotEqual(fill, BRAND_PURPLE, "the light colour did not reach %s" % description)
                self.assertNotEqual(label, WHITE, "label of %s on %s" % (description, fill))
                self.assertGreaterEqual(
                    _contrast_ratio(label, fill), WCAG_AA_NORMAL_TEXT,
                    "label %s of %s does not read on %s" % (label, description, fill),
                )
