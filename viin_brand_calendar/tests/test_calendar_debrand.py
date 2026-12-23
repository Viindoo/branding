# Part of Viindoo. See LICENSE file for full copyright and licensing details.
import re

from lxml import html

from odoo.tests.common import TransactionCase, tagged

ATTENDEE_TEMPLATES = (
    "calendar.calendar_template_meeting_invitation",
    "calendar.calendar_template_meeting_changedate",
    "calendar.calendar_template_meeting_reminder",
)
UPDATE_TEMPLATE = "calendar.calendar_template_meeting_update"
# Core writes Japanese without a space after the name, Arabic and Persian spell it in their script.
ODOO_NAME = re.compile(r"(?<![A-Za-z])Odoo(?![A-Za-z])|أودو|اودوو")
LANGS = ("vi_VN", "fr_FR", "ja_JP", "ar_001", "fa_IR")


@tagged("post_install", "-at_install")
class TestCalendarDebrand(TransactionCase):

    def _event(self, alarms=None, **values):
        vals = {
            "name": "Kick-off",
            "start": "2026-03-02 09:00:00",
            "stop": "2026-03-02 10:00:00",
            "partner_ids": [(4, self.env.ref("base.partner_admin").id)],
            "alarm_ids": [(6, 0, alarms.ids)] if alarms else [],
        }
        vals.update(values)
        return self.env["calendar.event"].with_context(no_mail_to_attendees=True).create(vals)

    def test_invitation_alarm_without_a_name_is_described_as_viindoo(self):
        alarm = self.env["calendar.alarm"].create(
            {"name": "", "alarm_type": "notification", "duration": 10, "interval": "minutes"},
        )
        event = self._event(alarm)

        ics = event._get_ics_file()[event.id].decode()

        self.assertIn("DESCRIPTION:Viindoo\r\n", ics)
        self.assertNotIn("DESCRIPTION:Odoo", ics)

    def test_invitation_alarm_keeps_the_name_it_has(self):
        alarm = self.env["calendar.alarm"].create(
            {"name": "Ten minutes before", "alarm_type": "notification", "duration": 10, "interval": "minutes"},
        )
        event = self._event(alarm)

        ics = event._get_ics_file()[event.id].decode()

        self.assertIn("DESCRIPTION:Ten minutes before", ics)

    def _discuss_event(self, **values):
        event = self._event(**values)
        event.write({
            "videocall_source": "discuss",
            "videocall_location": event.get_base_url() + "/calendar/join_videocall/kickoff",
        })
        return event

    def _render(self, xmlid, event, lang):
        template = self.env.ref(xmlid)
        records = event if xmlid == UPDATE_TEMPLATE else event.attendee_ids[:1]
        return template._render_field("body_html", records.ids, set_lang=lang)[records.id]

    def _videocall_name(self, body, event):
        links = html.fromstring(body).xpath("//a[@href=$url]", url=event.videocall_location)
        self.assertEqual(len(links), 1, "the mail must offer the videocall once")
        return links[0].text_content().strip()

    def _load_catalogs(self):
        for lang in LANGS:
            self.env["res.lang"]._activate_lang(lang)
        self.env["ir.module.module"]._load_module_terms(
            ["calendar", "viin_brand_calendar"], list(LANGS), overwrite=True)

    def test_every_meeting_mail_names_the_videocall_after_viindoo_in_every_language(self):
        self._load_catalogs()
        event = self._discuss_event()
        for xmlid in (*ATTENDEE_TEMPLATES, UPDATE_TEMPLATE):
            template = self.env.ref(xmlid)
            for lang in ("en_US", *LANGS):
                with self.subTest(template=xmlid, lang=lang):
                    if lang != "en_US":
                        self.assertNotEqual(
                            str(template.with_context(lang=lang).body_html),
                            str(template.with_context(lang="en_US").body_html),
                            "the mail must be translated for this test to mean anything",
                        )
                    body = self._render(xmlid, event, lang)

                    self.assertNotRegex(str(body), ODOO_NAME)
                    self.assertIn("Viindoo", self._videocall_name(body, event))

    def test_meeting_mail_keeps_the_words_of_the_customer(self):
        self._load_catalogs()
        event = self._discuss_event(
            name="Odoo migration workshop",
            description="<p>We compare Odoo Discuss with our phone system</p>",
        )
        for xmlid in (*ATTENDEE_TEMPLATES, UPDATE_TEMPLATE):
            for lang in ("en_US", "vi_VN"):
                with self.subTest(template=xmlid, lang=lang):
                    body = str(self._render(xmlid, event, lang))

                    self.assertIn("We compare Odoo Discuss with our phone system", body)
                    subject = self.env.ref(xmlid)._render_field(
                        "subject",
                        (event if xmlid == UPDATE_TEMPLATE else event.attendee_ids[:1]).ids,
                        set_lang=lang,
                    )
                    self.assertIn("Odoo migration workshop", next(iter(subject.values())))
