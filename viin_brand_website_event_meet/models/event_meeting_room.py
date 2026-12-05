from odoo import api, models


class EventMeetingRoom(models.Model):
    _inherit = 'event.meeting.room'

    @api.model_create_multi
    def create(self, values_list):
        # Core names the Jitsi room of a meeting room created without a room name
        # "odoo-room-<topic>", and that name is part of the meeting URL users see.
        for values in values_list:
            if not values.get('chat_room_id') and not values.get('room_name') and values.get('name'):
                values['room_name'] = 'viindoo-room-%s' % values['name']
        return super().create(values_list)
