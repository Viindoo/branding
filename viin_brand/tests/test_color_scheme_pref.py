# Dark-mode preference and the server-side ir.http.color_scheme() resolver, both owned by
# viin_brand so dark mode resolves server-side without the redesign theme.
#
#  1. res.users.viin_color_scheme is a per-user Selection (light/dark/auto, default auto).
#  2. SECURITY: it is SELF-writeable - a plain internal user sets their OWN preference with no admin
#     rights, but writing ANOTHER user's preference raises AccessError. This is the only security
#     surface of the feature (no ir.access / sudo), so the SELF scope is what must
#     be asserted.
#  3. ir.http.color_scheme() resolution order: the user's own explicit light/dark preference > the
#     request `color_scheme` cookie > super(). The cookie ranks BELOW an explicit preference because
#     it is per-BROWSER while the preference is per-USER. It ranks ABOVE super() only so that 'auto'
#     works: the server cannot read the OS, so the client resolves 'auto' and caches the effective
#     light|dark in that same cookie. 'auto' is never FORCED server-side - with no cached
#     resolution it falls to super(). The cookie branch is exercised by patching the module-level
#     `request` (it reads request.httprequest.cookies).
from unittest.mock import patch

from odoo.tests import Form
from odoo.tests.common import TransactionCase, new_test_user, tagged
from odoo.exceptions import AccessError

# The module path whose `request` symbol color_scheme() reads. Patched (not the global
# odoo.http.request) so the cookie branch is exercised without a live HTTP request.
_IR_HTTP_MODULE = "odoo.addons.viin_brand.models.ir_http"


class _FakeHttpRequest:
    """Minimal stand-in for odoo.http.request exposing only .httprequest.cookies.get()."""

    def __init__(self, cookies):
        self.httprequest = type("_HR", (), {"cookies": dict(cookies)})()


@tagged("post_install", "-at_install")
class TestViinColorSchemePref(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.user_a = new_test_user(cls.env, login="viin_pref_a", groups="base.group_user")
        cls.user_b = new_test_user(cls.env, login="viin_pref_b", groups="base.group_user")

    def test_the_preference_offers_light_dark_and_following_the_device(self):
        field = self.env["res.users"]._fields["viin_color_scheme"]

        self.assertEqual({key for key, _label in field.selection}, {"light", "dark", "auto"})

    def test_a_user_the_administrator_creates_follows_the_device(self):
        """The administrator reads the scheme on the user form of the account they create."""
        users = self.env["res.users"].with_user(self.env.ref("base.user_admin"))
        with Form(users, view="base.view_users_form") as user_form:
            user_form.name = "Device Scheme Newcomer"
            user_form.login = "viin_pref_newcomer"
            self.assertEqual(user_form.viin_color_scheme, "auto")

        self.assertEqual(user_form.record.viin_color_scheme, "auto")

    def test_user_sets_own_scheme_without_admin(self):
        """A non-admin internal user writes their OWN scheme (user_writeable) - no admin rights."""
        self.user_a.with_user(self.user_a).write({"viin_color_scheme": "dark"})
        self.assertEqual(self.user_a.viin_color_scheme, "dark")

    def test_user_cannot_write_another_users_scheme(self):
        """Writing ANOTHER user's scheme must raise AccessError - SELF scope, not a broad grant."""
        with self.assertRaises(AccessError):
            self.user_b.with_user(self.user_a).write({"viin_color_scheme": "dark"})

    def test_explicit_preference_outranks_a_browser_cookie(self):
        """A user's own explicit light/dark preference decides, even against a contrary cookie.

        The preference is per-USER; the `color_scheme` cookie is per-BROWSER and outlives the
        session that wrote it. Were the cookie to win, whoever used a shared browser last would
        choose the scheme for whoever logs in next, for that cookie's whole lifetime."""
        ir_http = self.env["ir.http"]
        self.env.user.viin_color_scheme = "light"
        with patch(_IR_HTTP_MODULE + ".request", _FakeHttpRequest({"color_scheme": "dark"})):
            self.assertEqual(
                ir_http.color_scheme(), "light",
                "A stored 'light' preference must survive a contrary `color_scheme=dark` cookie.",
            )
        self.env.user.viin_color_scheme = "dark"
        with patch(_IR_HTTP_MODULE + ".request", _FakeHttpRequest({"color_scheme": "light"})):
            self.assertEqual(
                ir_http.color_scheme(), "dark",
                "A stored 'dark' preference must survive a contrary `color_scheme=light` cookie.",
            )

    def test_auto_resolves_from_the_client_cached_cookie(self):
        """Under 'auto' the cookie decides - it is the only place the OS resolution exists.

        The server cannot read the device preference. The client resolves 'auto' via matchMedia
        and caches the effective light|dark in the same `color_scheme` cookie, so for 'auto' -
        and only for 'auto' - that cookie is what the server must honour."""
        ir_http = self.env["ir.http"]
        self.env.user.viin_color_scheme = "auto"
        with patch(_IR_HTTP_MODULE + ".request", _FakeHttpRequest({"color_scheme": "dark"})):
            self.assertEqual(
                ir_http.color_scheme(), "dark",
                "With preference 'auto', a cached `color_scheme=dark` must resolve to 'dark'.",
            )
        with patch(_IR_HTTP_MODULE + ".request", _FakeHttpRequest({"color_scheme": "light"})):
            self.assertEqual(
                ir_http.color_scheme(), "light",
                "With preference 'auto', a cached `color_scheme=light` must resolve to 'light'.",
            )

    def test_color_scheme_falls_back_to_stored_preference_without_cookie(self):
        """With no cookie, color_scheme() returns the user's explicit light/dark preference."""
        ir_http = self.env["ir.http"]
        # No cookie at all (request absent) - only the stored preference decides.
        with patch(_IR_HTTP_MODULE + ".request", None):
            self.env.user.viin_color_scheme = "dark"
            self.assertEqual(ir_http.color_scheme(), "dark")
            self.env.user.viin_color_scheme = "light"
            self.assertEqual(ir_http.color_scheme(), "light")

    def test_color_scheme_auto_defers_to_super_light(self):
        """'auto' with no cached resolution falls through to super() - never forced server-side.

        Until the client has resolved the OS and cached it in the cookie, the server has nothing
        to go on and keeps rendering core's default ('light'). This is the invariant that keeps
        'auto' a CLIENT decision, so a regression that guessed 'dark' server-side is caught here."""
        ir_http = self.env["ir.http"]
        with patch(_IR_HTTP_MODULE + ".request", None):
            self.env.user.viin_color_scheme = "auto"
            self.assertEqual(
                ir_http.color_scheme(), "light",
                "'auto' must defer to super() (core default 'light'), not be forced to a scheme "
                "server-side.",
            )
