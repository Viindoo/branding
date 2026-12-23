# A user whose scheme follows the device sees one whole appearance from the moment a page opens: the
# server cannot read the device, so the page records its scheme and reloads once when needed.
import json
from unittest.mock import patch

from odoo.http.response import FutureResponse
from odoo.tests import HttpCase, new_test_user, tagged
from odoo.tests.common import ChromeBrowser

# Counts the documents a tab loads, a reload included, and records the appearance each one opens in,
# before the web client boots.
_OBSERVE_OPENING_JS = """
if (window === window.top) {
    try {
        const key = "viin_test_documents";
        sessionStorage.setItem(key, Number(sessionStorage.getItem(key) || 0) + 1);
    } catch {
        // about:blank has no storage
    }
    document.addEventListener("DOMContentLoaded", () => {
        window.viinTestOpening = {
            theme: document.documentElement.dataset.bsTheme,
            darkStylesheet: Boolean(document.querySelector('link[href*="web.assets_web_dark"]')),
            cookie: (document.cookie.match(/color_scheme=(\\w+)/) || [])[1] || null,
        };
    });
}
"""

# A browser that refuses the cookies a page writes.
_BLOCK_COOKIE_WRITES_JS = """
Object.defineProperty(document, "cookie", { configurable: true, get: () => "", set: () => {} });
"""

_CHECK_STATE_JS = """
const state = {
    documents: Number(sessionStorage.getItem("viin_test_documents")),
    ...window.viinTestOpening,
};
if (JSON.stringify(state) === JSON.stringify(%s)) {
    console.log("test successful");
} else {
    console.error("the page shows " + JSON.stringify(state));
}
"""


@tagged('post_install', '-at_install')
class TestDeviceColorScheme(HttpCase):

    def _new_user(self, login, **values):
        return new_test_user(self.env, login=login, groups='base.group_user', **values)

    def _assert_page(self, user, device, expected, url='/odoo', scripts=(), cookies=None):
        """Open the web client on a device in ``device`` scheme and check what the page opens in.

        :param expected: the documents the tab loaded, then for the last one its stamped theme,
            whether it loads the dark stylesheet and the ``color_scheme`` cookie it reads
        """
        navigate_to = ChromeBrowser.navigate_to

        def navigate_on_device(browser, target, wait_stop=False):
            browser._websocket_request('Emulation.setEmulatedMedia', params={
                'features': [{'name': 'prefers-color-scheme', 'value': device}],
            })
            for source in (*scripts, _OBSERVE_OPENING_JS):
                browser._websocket_request('Page.addScriptToEvaluateOnNewDocument', params={'source': source})
            navigate_to(browser, target, wait_stop=wait_stop)

        with patch.object(ChromeBrowser, 'navigate_to', navigate_on_device):
            self.browser_js(
                url, _CHECK_STATE_JS % json.dumps(expected), login=user.login, cookies=cookies,
                ready="Boolean(document.querySelector('.o_main_navbar'))", timeout=90,
            )

    def test_a_new_user_on_a_dark_device_gets_the_whole_dark_appearance_after_one_reload(self):
        self._assert_page(self._new_user('viin_device_dark'), 'dark', {
            'documents': 2, 'theme': 'dark', 'darkStylesheet': True, 'cookie': 'dark',
        })

    def test_a_new_user_on_a_light_device_gets_the_light_appearance_without_reload(self):
        self._assert_page(self._new_user('viin_device_light'), 'light', {
            'documents': 1, 'theme': 'light', 'darkStylesheet': False, 'cookie': 'light',
        })

    def test_a_stored_light_preference_stays_light_on_a_dark_device(self):
        user = self._new_user('viin_device_kept_light', viin_color_scheme='light')

        self._assert_page(user, 'dark', {
            'documents': 1, 'theme': 'light', 'darkStylesheet': False, 'cookie': 'light',
        })

    def test_a_follower_of_a_light_device_ignores_the_dark_cookie_the_previous_user_left(self):
        self._assert_page(self._new_user('viin_device_after_dark'), 'light', {
            'documents': 2, 'theme': 'light', 'darkStylesheet': False, 'cookie': 'light',
        }, cookies={'color_scheme': 'dark'})

    def test_a_browser_refusing_cookies_keeps_the_served_appearance_without_reload(self):
        self._assert_page(self._new_user('viin_device_no_cookie'), 'dark', {
            'documents': 1, 'theme': 'light', 'darkStylesheet': False, 'cookie': None,
        }, scripts=(_BLOCK_COOKIE_WRITES_JS,))

    def test_a_page_served_again_is_reloaded_once_and_its_cookie_matches_it(self):
        """Offline, the reload answers with the stored page, still in the scheme it was served in,
        and no response sets the cookie: the page itself brings it back to that scheme."""
        user = self._new_user('viin_device_replayed')
        set_cookie = FutureResponse.set_cookie

        def set_no_scheme_cookie(response, key, *args, **kwargs):
            if key != 'color_scheme':
                set_cookie(response, key, *args, **kwargs)

        with patch.object(self.env.registry['ir.http'], 'color_scheme', lambda self: 'light'), \
                patch.object(FutureResponse, 'set_cookie', set_no_scheme_cookie):
            self._assert_page(user, 'dark', {
                'documents': 2, 'theme': 'light', 'darkStylesheet': False, 'cookie': 'light',
            })

    def test_a_page_receiving_shared_files_is_not_reloaded(self):
        self._assert_page(self._new_user('viin_device_share'), 'dark', {
            'documents': 1, 'theme': 'light', 'darkStylesheet': False, 'cookie': 'light',
        }, url='/odoo?share_target=trigger')
