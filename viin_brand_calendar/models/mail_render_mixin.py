import re

from odoo import api, models

# The models the invitation, reminder and update mails of the calendar are rendered for.
CALENDAR_MAIL_MODELS = ('calendar.attendee', 'calendar.event')
# A <t> of a mail body whose condition reads the videocall of the meeting, with its text.
VIDEOCALL_LABEL = re.compile(r'(<t\b[^>]*\bt-(?:el)?if="[^"]*videocall[^"]*"[^>]*>)([^<]*)(</t>)')
# The product name as the catalogs write it: Japanese leaves no space after it, Arabic and Persian
# spell it in their own script.
CORE_PRODUCT_NAME = re.compile(r'(?<![A-Za-z])Odoo(?![A-Za-z])|أودو|اودوو')


class MailRenderMixin(models.AbstractModel):
    _inherit = 'mail.render.mixin'

    @api.model
    def _render_template(self, template_src, model, res_ids, engine='inline_template',
                         add_context=None, options=None):
        """Name the Viindoo video conference in the meeting mails, in whatever language they are sent.

        Only the labels a mail body shows for the videocall are renamed, before the rendering, so
        the words of the customer, such as the name or the description of the meeting, are kept.

        :param str template_src: the template, in the language it is rendered in
        :return: ``{res_id: rendered template}``
        """
        if model in CALENDAR_MAIL_MODELS and isinstance(template_src, str):
            template_src = template_src.__class__(VIDEOCALL_LABEL.sub(
                lambda label: label[1] + CORE_PRODUCT_NAME.sub('Viindoo', label[2]) + label[3],
                template_src,
            ))
        return super()._render_template(
            template_src, model, res_ids, engine=engine, add_context=add_context, options=options)
