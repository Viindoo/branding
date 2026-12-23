# Part of Viindoo. See LICENSE file for full copyright and licensing details.
from odoo.tests.common import HttpCase, tagged


@tagged('post_install', '-at_install')
class TestEventsServiceWorker(HttpCase):

    def test_service_worker_fetched_without_cookie_sets_no_session_cookie(self):
        """Some browsers fetch a service worker update without any cookie: a session cookie in the
        answer would replace the one of the signed-in user and sign them out."""
        response = self.url_open('/event/service-worker.js')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers['Content-Type'], 'text/javascript')
        self.assertNotIn('session_id', response.cookies)
