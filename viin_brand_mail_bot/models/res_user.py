from markupsafe import Markup

from odoo import _, fields, models


class Users(models.Model):
    _inherit = 'res.users'

    # Override to branding
    odoobot_state = fields.Selection(string='ViindooBot Status')

    def _init_odoobot(self):
        """Same flow as core, with the welcome message wording the product as Viindoo.

        The message is composed inline by core, so the wording cannot be changed without
        posting the message here.
        """
        self.ensure_one()
        odoobot_id = self.env['ir.model.data']._xmlid_to_res_id("base.partner_root")
        channel = self.env['discuss.channel'].channel_get([odoobot_id, self.partner_id.id])
        message = Markup("%s<br/>%s<br/><b>%s</b> <span class=\"o_odoobot_command\">:)</span>") % (
            _("Hello,"),
            _("Viindoo's chat helps employees collaborate efficiently. "
              "I'm here to help you discover its features."),
            _("Try to send me an emoji"),
        )
        channel.sudo().message_post(
            author_id=odoobot_id,
            body=message,
            message_type="comment",
            silent=True,
            subtype_xmlid="mail.mt_comment",
        )
        self.sudo().odoobot_state = 'onboarding_emoji'
        return channel
