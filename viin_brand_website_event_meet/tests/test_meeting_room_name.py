from datetime import timedelta

from odoo import fields
from odoo.tests.common import TransactionCase, tagged


@tagged('-at_install', 'post_install')
class TestMeetingRoomName(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        now = fields.Datetime.now()
        cls.event = cls.env['event.event'].create({
            'name': 'Brand event',
            'date_begin': now + timedelta(days=1),
            'date_end': now + timedelta(days=2),
        })

    def test_video_room_left_unnamed_is_named_after_viindoo(self):
        room = self.env['event.meeting.room'].create({
            'name': 'Roadmap Q&A',
            'event_id': self.event.id,
        })
        self.assertTrue(room.chat_room_id.name.startswith('viindoo-room-'), room.chat_room_id.name)
        self.assertNotIn('odoo', room.chat_room_id.name)

    def test_video_room_named_by_the_user_keeps_that_name(self):
        room = self.env['event.meeting.room'].create({
            'name': 'Roadmap Q&A',
            'event_id': self.event.id,
            'room_name': 'our-own-room',
        })
        self.assertEqual(room.chat_room_id.name, 'our-own-room')
