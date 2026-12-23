# Part of Viindoo. See LICENSE file for full copyright and licensing details.
import re

from odoo.tests.common import TransactionCase, tagged
from odoo.tools.misc import file_path

_FACE_RE = re.compile(r"@font-face\s*\{(?P<body>[^}]*)\}")
_DECLARATION_RE = re.compile(r"(?P<name>[a-z-]+)\s*:\s*(?P<value>[^;]+)")
_URL_RE = re.compile(r"url\(\s*['\"]?(?P<url>[^'\")]+)")


@tagged("post_install", "-at_install")
class TestBrandFonts(TransactionCase):
    """The backend draws its brand typefaces from files the customer's own server holds."""

    def _brand_faces(self, bundle_name):
        """:return: ``{(family, weight, style): [font url]}`` of the brand faces of a bundle"""
        bundle = self.env["ir.qweb"]._get_asset_bundle(bundle_name, css=True, js=False)
        css = "".join(attachment.raw.decode() for attachment in bundle.css())
        faces = {}
        for face in _FACE_RE.finditer(css):
            declarations = {
                match["name"]: match["value"].strip()
                for match in _DECLARATION_RE.finditer(face["body"])
            }
            family = declarations.get("font-family", "").strip("'\"")
            if family in ("Roboto", "Montserrat"):
                key = (
                    family,
                    int(declarations.get("font-weight", 400)),
                    declarations.get("font-style", "normal"),
                )
                faces[key] = [match["url"] for match in _URL_RE.finditer(face["body"])]
        return faces

    def test_brand_faces_are_served_by_this_server_in_both_appearances(self):
        needed = {
            ("Roboto", 400, "normal"),
            ("Roboto", 400, "italic"),
            ("Roboto", 500, "normal"),
            ("Roboto", 700, "normal"),
            ("Montserrat", 500, "normal"),
            ("Montserrat", 600, "normal"),
            ("Montserrat", 700, "normal"),
        }
        for bundle_name in ("web.assets_web", "web.assets_web_dark"):
            with self.subTest(bundle=bundle_name):
                faces = self._brand_faces(bundle_name)
                self.assertLessEqual(needed, set(faces))
                for urls in faces.values():
                    self.assertTrue(urls)
                    for url in urls:
                        self.assertRegex(url, r"^/[^/]", "a font must come from this server")
                        # raises FileNotFoundError when the file is not shipped
                        file_path(url.lstrip("/"))
