from odoo import api, fields, models
from odoo.exceptions import UserError

from ..tools import debrand_exception


class ResUsers(models.Model):
    _inherit = 'res.users'

    # The 'viin_' prefix keeps the field apart from core's `color_scheme` cookie and ir.http concept.
    # 'auto' follows the device, whose scheme only the browser knows.
    viin_color_scheme = fields.Selection(
        selection=[('light', "Light"), ('dark', "Dark"), ('auto', "Device")],
        string="Color Scheme",
        default='auto',
        help="Backend appearance: Light, Dark, or Device (follow the device setting).",
        user_writeable=True,
    )

    @api.ondelete(at_uninstall=True)
    def _unlink_except_master_data(self):
        try:
            super()._unlink_except_master_data()
        except UserError as error:
            raise debrand_exception(error)
