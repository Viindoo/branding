import logging

from odoo.tools.sql import column_exists

_logger = logging.getLogger(__name__)


def migrate(cr, version):
    """Let this update add its views to a database that has ``website``.

    ``website`` makes ``ir.ui.view.visibility`` required without a database default. A module
    updated before ``website`` is loaded creates its views without that field, so the column
    takes the value the field gives a new view.
    """
    has_visibility = column_exists(cr, 'ir_ui_view', 'visibility')
    if has_visibility:
        cr.execute("ALTER TABLE ir_ui_view ALTER COLUMN visibility SET DEFAULT 'public'")
    _logger.info(
        "ir_ui_view.visibility: %s, 0 records changed",
        "database default 'public' set" if has_visibility else "no column, nothing to set",
    )
