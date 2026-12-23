import logging

_logger = logging.getLogger(__name__)


def migrate(cr, version):
    """Drop the translations of the sample views that still name a software vendor.

    An update carries the translation of a replaced sentence over to the new sentence it
    resembles, vendor names included. A translation dropped before the update is read again from
    the catalog.
    """
    cr.execute("""
        UPDATE ir_ui_view AS v
           SET arch_db = (
                   SELECT jsonb_object_agg(t.lang, t.arch)
                     FROM jsonb_each_text(v.arch_db) AS t(lang, arch)
                    WHERE t.lang = 'en_US' OR t.arch !~ 'Viindoo|Odoo'
               )
          FROM ir_model_data AS d
         WHERE d.model = 'ir.ui.view'
           AND d.res_id = v.id
           AND d.module = 'viin_brand_mass_mailing_themes'
           AND EXISTS (
                   SELECT 1
                     FROM jsonb_each_text(v.arch_db) AS t(lang, arch)
                    WHERE t.lang <> 'en_US' AND t.arch ~ 'Viindoo|Odoo'
               )
    """)
    _logger.info("%s sample view(s): translations naming a software vendor dropped", cr.rowcount)
