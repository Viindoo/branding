# Part of Viindoo. See LICENSE file for full copyright and licensing details.
#
# A server view is combined in the language of its reader, so an anchor on a text or on a translated
# attribute finds nothing in another language and the screen does not open. A browser template is
# inherited before it is translated: there only an anchor on a text is refused, because it breaks as
# soon as the wording changes.
import re
from pathlib import Path

from lxml import etree

from odoo.tests.common import BaseCase, tagged
from odoo.tools.translate import TRANSLATED_ATTRS

REPO_ROOT = Path(__file__).resolve().parents[2]

POSITIONS = {"after", "attributes", "before", "inside", "move", "replace"}
TEXT_ANCHOR = re.compile(r"text\(\)|contains\(\s*\.|\[\s*\.\s*=|normalize-space|string\(")
TRANSLATED_ANCHOR = re.compile(r"@(?:%s|[\w-]+\.translate)(?![\w.-])" % "|".join(
    re.escape(attribute) for attribute in sorted(TRANSLATED_ATTRS, key=len, reverse=True)
))


def _is_translated(attribute):
    return attribute in TRANSLATED_ATTRS or attribute.endswith(".translate")


def _anchors(path):
    """Yield ``(line, anchor, translated)`` for each element of a file that locates another one.

    :return: the anchor as written, and whether it reads a translated attribute
    """
    for element in etree.parse(str(path)).iter(etree.Element):
        if element.tag == "xpath":
            expression = element.get("expr") or ""
            yield element.sourceline, expression, bool(TRANSLATED_ANCHOR.search(expression))
        elif element.get("position") in POSITIONS:
            locators = [name for name in element.attrib if name not in ("position", "version")]
            yield element.sourceline, "<%s %s>" % (element.tag, " ".join(locators)), any(
                map(_is_translated, locators))


@tagged("post_install", "-at_install")
class TestBrandingViewAnchors(BaseCase):

    def test_no_branding_view_anchors_on_translated_text(self):
        offenders = []
        checked = 0
        for path in REPO_ROOT.glob("viin_*/**/*.xml"):
            relative = path.relative_to(REPO_ROOT)
            in_browser = "static" in relative.parts
            for line, anchor, translated in _anchors(path):
                checked += 1
                if TEXT_ANCHOR.search(anchor) or (translated and not in_browser):
                    offenders.append("%s:%s %s" % (relative, line, anchor))

        self.assertTrue(checked, "no inherited view was found under %s" % REPO_ROOT)
        self.assertEqual(sorted(offenders), [])
