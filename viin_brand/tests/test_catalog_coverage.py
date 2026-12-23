# Part of Viindoo. See LICENSE file for full copyright and licensing details.
#
# A data or demo file that writes a text on a record of another module gives that record a text
# Odoo's export of the writing module leaves out. Its entry is kept by hand in the template of the
# module: without it, a language keeps the stock translation of the record, product name included.
# A field owes an entry when the module or a dependency of it makes it translatable, as the export of
# the module sees it, or when a template of the record's owner translates it. A field only another
# installed module makes translatable, which no owner translates, has no stock text to replace.
from contextlib import suppress
from pathlib import Path

from lxml import etree

from odoo.modules import Manifest
from odoo.tests.common import TransactionCase, tagged
from odoo.tools import file_open, file_path
from odoo.tools.translate import ParsedTranslation, is_meaningful_term

REPO_ROOT = Path(__file__).resolve().parents[2]


def _field_text(field):
    """Return the text a ``<field>`` of a data file gives, as the data loader reads it."""
    kind = field.get("type")
    if kind in ("html", "xml"):
        return "".join(etree.tostring(child, method=kind, encoding="unicode") for child in field)
    return field.text


def _texts_written_elsewhere(module):
    """Yield the values the data and demo files of a module write on records of other modules.

    :return: ``(model, xmlid, field name, value)``
    """
    manifest = Manifest.for_addon(module)
    for path in (*manifest.get("data", ()), *manifest.get("demo", ())):
        if not path.endswith(".xml"):
            continue
        with file_open("%s/%s" % (module, path), "rb") as xml_file:
            tree = etree.parse(xml_file)
        for element in tree.iter("record", "menuitem", "template"):
            xmlid = element.get("id") or ""
            if "." not in xmlid or xmlid.startswith(module + "."):
                continue
            if element.tag == "menuitem":
                yield "ir.ui.menu", xmlid, "name", element.get("name")
            elif element.tag == "record":
                for field in element.findall("field"):
                    if not any(field.get(attribute) for attribute in ("eval", "ref", "search", "file")):
                        yield element.get("model"), xmlid, field.get("name"), _field_text(field)
            elif not element.get("inherit_id"):
                arch = "".join(etree.tostring(child, encoding="unicode") for child in element)
                yield "ir.ui.view", xmlid, "name", element.get("name")
                yield "ir.ui.view", xmlid, "arch_db", "<t>%s</t>" % arch


@tagged("post_install", "-at_install")
class TestBrandingCatalogCoverage(TransactionCase):
    maxDiff = None  # a failure lists every missing entry

    def _installed_branding_modules(self):
        shipped = [manifest.parent.name for manifest in REPO_ROOT.glob("viin_*/__manifest__.py")]
        modules = self.env["ir.module.module"].search([("name", "in", shipped), ("state", "=", "installed")])
        self.assertTrue(modules)
        return sorted(modules.mapped("name"))

    def _dependency_closure(self, module):
        """Return the names of a module and of every module it depends on, directly or not."""
        record = self.env["ir.module.module"]._get(module)
        record |= record.upstream_dependencies(exclude_states=("uninstallable", "to remove"))
        return set(record.mapped("name"))

    def _is_translated_in(self, field, modules):
        """Return whether the definitions that ``modules`` give a field make it translated."""
        if field.related:
            field = field.related_field
        settings = [
            definition._args__["translate"]
            for cls in reversed(type(self.env[field.model_name])._model_classes__)
            for definition in vars(cls).get("_field_definitions", ())
            if definition.name == field.name and definition._module in modules
            and "translate" in definition._args__
        ]
        return bool(settings and settings[-1])

    def _template_entries(self, module):
        """Return ``{((model, field, xmlid), English source)}`` of the template of a module."""
        with suppress(FileNotFoundError):
            rows = self.env["ir.module.module"]._read_catalog(file_path("%s/i18n/%s.pot" % (module, module)))
            return {(key, source) for entries in rows.values() for key, source, _value in entries}
        return set()

    def _owner_sources(self, xmlid, model, field_name):
        """Return the English texts the modules owning a record give one of its fields."""
        catalogs = self.env["ir.module.module"]
        aliases = catalogs._get_record_xmlids([xmlid]).get(xmlid) or {xmlid}
        owners = [alias for alias in aliases if not alias.startswith("viin_")]
        return catalogs._read_template_sources(owners, model, field_name)

    def test_every_text_written_on_a_record_of_another_module_is_in_the_template(self):
        missing = []
        written = 0
        for module in self._installed_branding_modules():
            template = self._template_entries(module)
            closure = self._dependency_closure(module)
            for model, xmlid, name, value in _texts_written_elsewhere(module):
                field = self.env[model]._fields.get(name) if model in self.env else None
                if not (value and field and field.translate and field.store):
                    continue
                value = field.convert_to_cache(value, self.env[model])
                terms = ParsedTranslation(field, value).terms if callable(field.translate) else [value]
                owned = self._owner_sources(xmlid, model, name)
                if not (owned or self._is_translated_in(field, closure)):
                    continue
                for term in terms:
                    if term in owned or not is_meaningful_term(term):
                        continue
                    written += 1
                    if ((model, name, xmlid), term) not in template:
                        missing.append((module, "%s,%s %s" % (model, name, xmlid), term))

        self.assertTrue(written, "no text written on a record of another module was found")
        self.assertEqual(sorted(missing), [])
