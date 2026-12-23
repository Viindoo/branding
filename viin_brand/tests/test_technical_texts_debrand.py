from urllib.parse import urlsplit

from lxml import etree

from odoo.tests.common import tagged

from .common import NoupdateTranslationCase

TEXTS = {
    'base.act_ir_actions_todo_form': 'help',
    'base.grant_menu_access': 'help',
    'base.action_ui_view': 'help',
    'base.group_portal': 'comment',
    'base.group_public': 'comment',
}


@tagged('post_install', '-at_install')
class TestTechnicalTextsDebrand(NoupdateTranslationCase):
    """The technical screens of base name Viindoo and lead to no page of Odoo."""

    def _text(self, xmlid, lang):
        return str(self.env.ref(xmlid).with_context(lang=lang)[TEXTS[xmlid]] or '')

    def _view(self, xmlid, lang):
        view = self.env.ref(xmlid)
        arch = self.env[view.model].with_context(lang=lang).get_view(view.id, 'form')['arch']
        return etree.fromstring(arch)

    def test_the_technical_helps_name_viindoo_in_every_language(self):
        for lang in ('vi_VN', 'fr_FR'):
            self.load_language(lang)
        for xmlid in TEXTS:
            for lang in ('en_US', 'vi_VN', 'fr_FR'):
                with self.subTest(record=xmlid, lang=lang):
                    self.assertNamesNoOdoo(self._text(xmlid, lang))

    def test_the_translation_export_leads_to_no_odoo_guide(self):
        self.load_language('vi_VN')
        for lang in ('en_US', 'vi_VN'):
            with self.subTest(lang=lang):
                doc = self._view('base.wizard_lang_export', lang)

                self.assertFalse(doc.xpath("//a[contains(@href, 'github.com/odoo')]"))

    def test_the_access_rights_help_leads_to_the_viindoo_documentation(self):
        self.load_language('vi_VN')
        for lang in ('en_US', 'vi_VN'):
            with self.subTest(lang=lang):
                hrefs = self._view('base.ir_access_form_view', lang).xpath('//a/@href')

                self.assertTrue(hrefs, 'the help tab keeps a documentation link')
                for href in hrefs:
                    url = urlsplit(href)
                    self.assertEqual(url.netloc, 'viindoo.com', href)
                    self.assertTrue(url.path.startswith('/documentation/20.0/'), href)
