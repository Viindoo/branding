# Part of Viindoo. See LICENSE file for full copyright and licensing details.
from odoo import models


class IrHttp(models.AbstractModel):
    _inherit = 'ir.http'

    @classmethod
    def _get_translation_frontend_modules_name(cls):
        # The public, portal and website pages load the translations of these modules only; the
        # notifications and dialogs that viin_brand registers for those pages read theirs from
        # viin_brand.
        return super()._get_translation_frontend_modules_name() + ['viin_brand']
