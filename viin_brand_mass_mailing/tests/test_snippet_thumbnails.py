# Part of Viindoo. See LICENSE file for full copyright and licensing details.
#
# The block thumbnails of the editor are pictures core draws with a neon green accent. The module
# ships a cyan copy of every one of them and the editor shows the copy.
import os
import re

from odoo.tests.common import TransactionCase, tagged
from odoo.tools import file_path

CORE_FOLDER = "mass_mailing/static/src/img/snippets_thumbs"
BRAND_FOLDER = "viin_brand_mass_mailing/static/src/img/snippets_thumbs"
NEON = re.compile("#00FDA3|#00FF9E|#DBFE5C", re.IGNORECASE)
CYAN = "#00BBCE"


def _read(path):
    with open(file_path(path), encoding="utf-8") as source:
        return source.read()


@tagged("post_install", "-at_install")
class TestSnippetThumbnails(TransactionCase):

    def test_every_block_thumbnail_of_core_has_a_copy_that_differs_only_in_colour(self):
        names = [
            name for name in sorted(os.listdir(file_path(CORE_FOLDER)))
            if name.startswith("thumb_snippets_") and name.endswith(".svg")
        ]
        self.assertTrue(names, "core draws no block thumbnail: the copies have nothing to replace")
        for name in names:
            with self.subTest(name=name):
                core = _read("%s/%s" % (CORE_FOLDER, name))
                self.assertEqual(_read("%s/%s" % (BRAND_FOLDER, name)), NEON.sub(CYAN, core))
