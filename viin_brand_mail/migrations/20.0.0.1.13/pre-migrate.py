import logging

_logger = logging.getLogger(__name__)


def migrate(cr, version):
    """Name the product "Viindoo" in the Vietnamese mail layouts a database already holds.

    An update keeps the translation a view already holds, so the longer name stored in the
    layouts is replaced here; the rest of their text is kept.
    """
    cr.execute("""
        UPDATE ir_ui_view AS v
           SET arch_db = (
                   SELECT jsonb_object_agg(t.lang, CASE
                              WHEN t.lang IN ('vi_VN', '_vi_VN') THEN replace(t.arch, %(old)s, %(new)s)
                              ELSE t.arch
                          END)
                     FROM jsonb_each_text(v.arch_db) AS t(lang, arch)
               )
          FROM ir_model_data AS d
         WHERE d.model = 'ir.ui.view'
           AND d.res_id = v.id
           AND d.module = 'viin_brand_mail'
           AND d.name IN ('mail_notification_light', 'mail_notification_layout')
           AND (strpos(v.arch_db->>'vi_VN', %(old)s) > 0 OR strpos(v.arch_db->>'_vi_VN', %(old)s) > 0)
    """, {'old': 'Hệ thống Viindoo', 'new': 'Viindoo'})
    _logger.info("%s view(s): the product name in vi_VN now reads 'Viindoo'", cr.rowcount)
