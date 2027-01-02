# Part of Viindoo. See LICENSE file for full copyright and licensing details.
#
# People who plan on the dark scheme read which trip or leave is cancelled: a struck-out calendar
# event stays a hollow box crossed by a band in its colour, and its label is readable everywhere on
# it. Contrast is the W3C WCAG 2.x formula of test_brand_cascade_compile.py.
import re

from odoo.tests.common import TransactionCase, tagged

from .test_brand_cascade_compile import (
    BACKEND_BUNDLE,
    DARK_BODY_BG,
    DARK_BUNDLE,
    WCAG_AA_NORMAL_TEXT,
    _COMMENT_RE,
    _computed_value,
    _contrast_ratio,
    _iter_rules,
    _normalize_colour,
    _winning_declaration,
)

_COLOUR_INDEX_RE = re.compile(r"\.o_calendar_color_(\d+)\b")
_BAND_RE = re.compile(
    r"^linear-gradient\(\s*transparent 0(?: 45%|%? 45%),\s*(?P<band>.+?) 45% 55%,"
    r"\s*transparent 55% 100%\)$"
)
_CALENDAR = frozenset({"o_calendar_renderer", "o_calendar_widget", "fc", "fc-view"})


def _event(index, *classes):
    """The model of a calendar event of colour ``index`` carrying the extra ``classes``."""
    return {
        "classes": frozenset({"fc-event", "o_event", "o_calendar_color_%d" % index, *classes}),
        "ancestors": _CALENDAR,
    }


def _label(event):
    """The model of the title block of ``event``."""
    return {
        "classes": frozenset({"fc-event-main"}),
        "ancestors": _CALENDAR | event["classes"],
    }


@tagged("post_install", "-at_install")
class TestStrikedEventDarkCompile(TransactionCase):
    """A struck-out calendar event on the dark and on the light scheme."""

    def _css(self, bundle_name):
        bundle = self.env["ir.qweb"]._get_asset_bundle(bundle_name, css=True, js=False)
        attachments = bundle.css() or self.env["ir.attachment"]
        css = "".join(
            (attachment.raw or b"").decode("utf-8", "replace") for attachment in attachments
        )
        self.assertTrue(css.strip(), "%s compiled to empty CSS." % bundle_name)
        return _COMMENT_RE.sub("", css)

    def _colour_indexes(self, css):
        indexes = sorted({int(index) for index in _COLOUR_INDEX_RE.findall(css)})
        self.assertGreaterEqual(len(indexes), 12, "calendar colour classes are missing")
        return indexes

    def _text_colour(self, css, event):
        value = _computed_value(css, [event], ("--fc-event-text-color",))
        colour = _normalize_colour(value or "")
        self.assertIsNotNone(colour, "event text colour is not a colour: %r" % value)
        return colour

    def _band_colour(self, css, event):
        """The colour of the band of a struck-out event, which is otherwise hollow."""
        value = _winning_declaration(css, event, ("background", "background-color"))
        match = _BAND_RE.match(" ".join((value or "").split()))
        self.assertTrue(match, "not a hollow box crossed by a band: %r" % value)
        colour = _normalize_colour(match["band"])
        self.assertIsNotNone(colour, "the band is not a colour: %r" % value)
        return colour

    def test_label_reads_on_the_page_and_on_the_band_for_every_colour(self):
        """Dark scheme: the label of a struck-out event reads at 4.5:1 or more on the page seen
        through the hollow box and on the strike band, for every calendar colour."""
        css = self._css(DARK_BUNDLE)
        for index in self._colour_indexes(css):
            with self.subTest(colour=index):
                event = _event(index, "o_event_striked")
                text = self._text_colour(css, event)
                for surface, colour in (
                    ("page", DARK_BODY_BG), ("band", self._band_colour(css, event)),
                ):
                    self.assertGreaterEqual(
                        _contrast_ratio(text, colour), WCAG_AA_NORMAL_TEXT,
                        "label %s on the %s %s" % (text, surface, colour),
                    )

    def test_label_of_a_past_struck_out_event_stays_above_the_fading_veil(self):
        """Dark scheme: the veil that fades a past event lies under the label of a struck-out one,
        so a cancelled trip of last week reads as well as one of next week."""
        css = self._css(DARK_BUNDLE)
        event = _event(0, "o_event_striked", "o_past_event")
        veil = _winning_declaration(css, dict(event, pseudo_element="after"), ("z-index",))
        self.assertIsNotNone(veil, "core no longer fades past events with a layer")
        label = _label(event)
        layer = _winning_declaration(css, label, ("z-index",))
        self.assertIsNotNone(layer, "the label has no layer of its own")
        self.assertGreater(int(layer), int(veil))
        self.assertEqual(_winning_declaration(css, label, ("position",)), "relative")

    def test_band_keeps_the_tone_of_the_event_colour(self):
        """Dark scheme: each band is its event colour, or a darker shade of it where the colour
        itself would drown the label, and never the bare page."""
        css = self._css(DARK_BUNDLE)
        for index in self._colour_indexes(css):
            with self.subTest(colour=index):
                event = _event(index, "o_event_striked")
                band = self._band_colour(css, event)
                pure = _normalize_colour(
                    _winning_declaration(css, event, ("--o-event-bg",)) or "")
                self.assertNotEqual(band, DARK_BODY_BG)
                if _contrast_ratio(self._text_colour(css, event), pure) >= WCAG_AA_NORMAL_TEXT:
                    self.assertEqual(band, pure)
                else:
                    self.assertNotEqual(band, pure)

    def test_light_scheme_keeps_the_pure_band_and_the_dark_label(self):
        """Light scheme: a struck-out event is core's: a band in the pure event colour and a label
        that reads on the white page."""
        css = self._css(BACKEND_BUNDLE)
        for index in self._colour_indexes(css):
            with self.subTest(colour=index):
                event = _event(index, "o_event_striked")
                pure = _normalize_colour(
                    _winning_declaration(css, event, ("--o-event-bg",)) or "")
                self.assertEqual(self._band_colour(css, event), pure)
                self.assertGreaterEqual(
                    _contrast_ratio(self._text_colour(css, event), "#ffffff"),
                    WCAG_AA_NORMAL_TEXT,
                )
        past = _label(_event(0, "o_event_striked", "o_past_event"))
        self.assertIsNone(_winning_declaration(css, past, ("z-index",)))

    def test_dot_events_are_left_as_they_are(self):
        """A dot event (a timed event of the month view) is no hollow box: nothing the dark scheme
        adds for struck-out events applies to it."""
        light = {selector for _order, selector, _body in _iter_rules(self._css(BACKEND_BUNDLE))}
        added = [
            selector for _order, selector, _body in _iter_rules(self._css(DARK_BUNDLE))
            if "o_event_striked" in selector and selector not in light
        ]
        self.assertTrue(added, "the dark scheme declares nothing for struck-out events")
        for selector in added:
            self.assertIn(":not(.o_event_dot)", selector)

    def test_struck_out_label_keeps_its_line_through(self):
        """Dark scheme: the label of a struck-out event is still struck through."""
        if not self.env["ir.module.module"].search_count(
            [("name", "=", "calendar"), ("state", "=", "installed")]
        ):
            self.skipTest("calendar, which strikes the label through, is not installed")
        label = _label(_event(0, "o_event_striked"))
        self.assertEqual(
            _winning_declaration(self._css(DARK_BUNDLE), label, ("text-decoration",)),
            "line-through",
        )
