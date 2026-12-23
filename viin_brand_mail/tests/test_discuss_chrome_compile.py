# Part of Odoo. See LICENSE file for full copyright and licensing details.
# Compiled-CSS guards for the chat-window header and the counters on the teal chrome.
# Rules are read from the compiled bundles the way a browser resolves them: the last matching
# declaration wins.
import re

from odoo.tests.common import TransactionCase, tagged

from .test_mail_contrast_compile import (
    ANY_ANCESTORS,
    BACKEND_BUNDLE,
    DARK_BUNDLE,
    ContrastCompileHelpers,
    _bodies_matching,
    _declared_values,
    _selector_subject,
)

# `border` and its side, width, style and colour forms, not `border-radius`
_BORDER_RE = re.compile(
    r"(?<![\w-])border(?:-(?:top|right|bottom|left))?(?:-(?:width|style|color))?\s*:\s*([^;]+)",
    re.IGNORECASE,
)
_OPACITY_RE = re.compile(r"(?<![\w-])opacity\s*:\s*([^;]+)", re.IGNORECASE)


def _is_call_glyph(selector):
    """Tell whether ``selector`` styles the icon of a call button."""
    return (
        "o-tag-JOIN_LEAVE_CALL" in selector
        and re.match(r"i(?![\w-])", _selector_subject(selector)) is not None
    )


def _last_declared_in(test, css, selector, pattern):
    """Return the value the last compiled rule of ``selector`` declares for ``pattern``."""
    bodies = _bodies_matching(css, lambda token: token == selector, ANY_ANCESTORS)
    values = _declared_values(bodies, pattern)
    test.assertTrue(values, "no compiled rule of %r declares the property" % selector)
    return values[-1]


@tagged("post_install", "-at_install")
class TestDiscussChromeCompile(ContrastCompileHelpers, TransactionCase):

    def test_the_call_button_glyph_carries_no_border_in_both_schemes(self):
        """A call button is the round fill core draws with a bare glyph on it."""
        for bundle in (BACKEND_BUNDLE, DARK_BUNDLE):
            css = self._compiled_css(bundle)
            with self.subTest(bundle=bundle):
                bodies = _bodies_matching(css, _is_call_glyph, ANY_ANCESTORS)
                self.assertTrue(bodies, "no compiled rule styles the call glyph in %s" % bundle)
                self.assertEqual(
                    _declared_values(bodies, _BORDER_RE), [],
                    "a rule gives the call button glyph a border in %s" % bundle,
                )

    def test_the_systray_counters_carry_no_ring(self):
        """The counters are the plain identity-purple badge core draws: no rule of the cluster gives
        the navbar counters or the chat-window header counter a border or a ring. Both sit on the
        teal chrome, and the counter of the header belongs to the same family as the sidebar ones."""
        for bundle in (BACKEND_BUNDLE, DARK_BUNDLE):
            css = self._compiled_css(bundle)
            for counter in (
                ".o-mail-MessagingMenuInDropdown-counter", ".o-mail-ActivityMenu-counter",
                ".o-mail-ChatWindow-counter",
            ):
                with self.subTest(bundle=bundle, counter=counter):
                    bodies = _bodies_matching(
                        css, lambda token, counter=counter: token.endswith(counter), ANY_ANCESTORS,
                    )
                    self.assertEqual(
                        _declared_values(bodies, _BORDER_RE), [],
                        "a rule gives %s a border or ring in %s" % (counter, bundle),
                    )

    def test_the_chat_window_caret_is_not_faded_on_the_teal_header(self):
        selector = (
            ".o-mail-ChatWindow-moreActions:not(.o-active):not(.o-hover) "
            "[data-icon=arrow_drop_down]"
        )
        for bundle in (BACKEND_BUNDLE, DARK_BUNDLE):
            css = self._compiled_css(bundle)
            with self.subTest(bundle=bundle):
                bodies = _bodies_matching(
                    css, lambda token: token.replace('"', "") == selector, ANY_ANCESTORS,
                )
                opacities = _declared_values(bodies, _OPACITY_RE)
                self.assertTrue(opacities, "no compiled rule of %r declares an opacity" % selector)
                self.assertEqual(opacities[-1], "1")
