import logging

from odoo.tools.sql import column_exists

_logger = logging.getLogger(__name__)


def migrate(cr, version):
    """Prepare a database that already holds this module for its update.

    ``website`` makes ``ir.ui.view.visibility`` required without a database default. A module
    updated before ``website`` is loaded creates its views without that field, so the column
    takes the value the field gives a new view.

    The Vietnamese catalog names the product "Viindoo". An update keeps the translation a view
    already holds, so the longer name stored in these views, and in the copies a website made of
    them, is replaced here; the rest of their text is kept.
    """
    has_visibility = column_exists(cr, 'ir_ui_view', 'visibility')
    if has_visibility:
        cr.execute("ALTER TABLE ir_ui_view ALTER COLUMN visibility SET DEFAULT 'public'")
    _logger.info(
        "ir_ui_view.visibility: %s, 0 records changed",
        "database default 'public' set" if has_visibility else "no column, nothing to set",
    )
    cr.execute("""
        UPDATE ir_ui_view AS v
           SET arch_db = (
                   SELECT jsonb_object_agg(t.lang, CASE
                              WHEN t.lang IN ('vi_VN', '_vi_VN') THEN replace(t.arch, %(old)s, %(new)s)
                              ELSE t.arch
                          END)
                     FROM jsonb_each_text(v.arch_db) AS t(lang, arch)
               )
         WHERE (strpos(v.arch_db->>'vi_VN', %(old)s) > 0 OR strpos(v.arch_db->>'_vi_VN', %(old)s) > 0)
           AND EXISTS (
                   SELECT 1
                     FROM ir_model_data AS d
                    WHERE d.model = 'ir.ui.view'
                      AND d.module = 'viin_brand'
                      AND d.name IN ('brand_promotion_message', 'res_config_settings_view_form')
                      AND (v.id = d.res_id OR v.key = d.module || '.' || d.name)
               )
    """, {'old': 'Hệ thống Viindoo', 'new': 'Viindoo'})
    _logger.info("%s view(s): the product name in vi_VN now reads 'Viindoo'", cr.rowcount)
