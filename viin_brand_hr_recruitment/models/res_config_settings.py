from odoo import api, models


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    @api.model
    def _get_hidden_setting_xpaths(self):
        """Hide the SMS row of Recruitment while it only sells Odoo SMS credits.

        A module that gives the row a field, a button or a link shows it again.
        """
        return super()._get_hidden_setting_xpaths() + [
            '//app[@name="hr_recruitment"]//setting[@id="sms"]'
            '[not(.//field) and not(.//button) and not(.//a)]'
        ]
