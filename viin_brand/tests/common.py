import base64
import io
import re
from types import SimpleNamespace
from unittest.mock import patch

import polib
from lxml import etree
from PIL import Image

from odoo.tests.common import TransactionCase
from odoo.tools import file_open
from odoo.tools.translate import (
    TranslationImporter,
    get_po_paths,
    translation_file_reader,
)

LANG = 'vi_VN'
ODOO_WORD = re.compile(r'\bOdoo\b')
PRODUCT_NAME_IN_ENGLISH = re.compile(ODOO_WORD.pattern + r'|(?i:odoo\.com)')


class NoupdateTranslationCase(TransactionCase):
    """A database whose language was loaded before the branding module reached it.

    The record keeps the translation of the stock catalog; loading the catalog of the
    branding module, as its install or update does, is what applies its wording.
    """

    def load_stock_catalogs(self, stock_modules, overwrite=False):
        """Translate with the stock catalogs of the modules.

        A core catalog leaves an empty msgstr where the translation is the source text, and the core
        loader stores no value for it: the record reads its English. Each such entry is stored
        here as the source text, so the record keeps the stock wording when its English changes.
        """
        self.env['res.lang']._activate_lang(LANG)
        self.env['ir.module.module']._load_module_terms(stock_modules, [LANG], overwrite=overwrite)
        importer = TranslationImporter(self.env.cr, verbose=False)
        for module in stock_modules:
            for path in get_po_paths(module, LANG):
                with file_open(path, 'rb', env=self.env) as po_file:
                    catalog = polib.pofile(po_file.read().decode())
                identities = polib.POFile()
                identities.metadata = catalog.metadata
                for entry in catalog.untranslated_entries():
                    entry.msgstr = entry.msgid
                    identities.append(entry)
                identity_file = io.BytesIO(str(identities).encode())
                identity_file.name = path
                importer.load(identity_file, 'po', LANG)
        importer.save(overwrite=overwrite)

    def load_stock_then_branding_catalog(self, stock_modules, branding_module):
        """Translate with the stock catalogs, then the branding one with core alone.

        The core loader keeps the translations the records already hold.
        """
        self.load_stock_catalogs(stock_modules)
        importer = TranslationImporter(self.env.cr, verbose=False)
        for path in get_po_paths(branding_module, LANG):
            importer.load_file(path, LANG)
        importer.save()

    def load_language(self, lang, modules=('base', 'viin_brand'), overwrite=False):
        """Activate a language and load the catalogs of ``modules`` in it, as activating it does."""
        self.env['res.lang']._activate_lang(lang)
        self.env['ir.module.module']._load_module_terms(list(modules), [lang], overwrite=overwrite)

    def load_catalog(self, module):
        """Load the catalog of a module as its install or update does after its data."""
        self.env['ir.module.module']._load_module_terms([module], [LANG])

    def catalog_translation(self, module, source, xmlid, lang=LANG, core=False):
        """Return the translation a module's catalog gives a source text of a record.

        :param xmlid: the external id of the record the catalog entry names
        :param lang: the language of the catalog
        :param core: the module is a core one, whose empty msgstr reads as the source text
        """
        for path in get_po_paths(module, lang):
            with file_open(path, 'rb', env=self.env) as po_file:
                for row in translation_file_reader(po_file, 'po'):
                    row_xmlid = '%s.%s' % (row['module'], row.get('imd_name'))
                    if row_xmlid == xmlid and row['src'] == source and (row['value'] or core):
                        return row['value'] or row['src']
        raise AssertionError('no %s entry of %s for %r' % (module, xmlid, source))

    def translated(self, record, field_name):
        """Return the value of a field of the record in the test language."""
        return str(record.with_context(lang=LANG)[field_name] or '')

    def assertHoldsStockWording(self, value):
        """Assert that the value still names Odoo, as the stock catalog worded it."""
        self.assertRegex(value, PRODUCT_NAME_IN_ENGLISH, 'stock wording expected')

    def assertNamesNoOdoo(self, value, product_name='Viindoo'):
        """Assert that the value does not name Odoo, and names the product when ``product_name`` is given."""
        self.assertNotRegex(value, PRODUCT_NAME_IN_ENGLISH)
        if product_name:
            self.assertIn(product_name, value)


class HiddenMenuCase(TransactionCase):
    """A database where branding modules keep the menus of paid services hidden."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.admin = cls.env.ref('base.user_admin')
        cls.admin.group_ids |= cls.env.ref('base.group_no_one')

    def web_client_menu_ids(self):
        """Return the ids of the menus the web client shows the administrator in debug.

        The debug mode shows the technical menus, where several hidden menus live; the
        menu model reads it from the session of the request.
        """
        debug_request = SimpleNamespace(session=SimpleNamespace(debug='1'))
        with patch('odoo.addons.base.models.ir_ui_menu.request', debug_request):
            menus = self.env['ir.ui.menu'].with_user(self.admin).load_menus('1')
        return set(menus) - {'root'}


class FaviconSettingCase(TransactionCase):
    """The favicon boxes of the settings page, read from the view and saved as a user saves them."""

    COMPANY_BOX = '//setting[@id="company_details_settings"]'
    WEBSITE_BOX = '//setting[.//field[@name="website_name"]]'

    def favicon_field(self, box):
        """Return the name of the picture field the settings page shows in ``box``."""
        view = self.env.ref('base.res_config_settings_view_form')
        arch = self.env['res.config.settings'].get_view(view.id)['arch']
        [field] = etree.fromstring(arch).xpath(box + '//field[@widget="image"]')
        return field.get('name')

    def picture(self, colour):
        """Return a picture of one colour as the web client uploads it."""
        buffer = io.BytesIO()
        Image.new('RGB', (64, 64), colour).save(buffer, 'PNG')
        return base64.b64encode(buffer.getvalue()).decode()

    def colour_of(self, value):
        """Return the colour of the centre of a stored picture, whatever its size and format."""
        image = Image.open(io.BytesIO(value.content)).convert('RGB')
        return image.getpixel((image.width // 2, image.height // 2))

    def save_settings(self, values):
        self.env['res.config.settings'].create(values).execute()
