import json

from odoo import Command
from odoo.tests import HttpCase, tagged
from odoo.tools import mute_logger

SUCCESS = "clickbot test succeeded"


@tagged("post_install", "-at_install")
class TestViinClickbotFullMode(HttpCase):
    """Core's click-everywhere in full mode on the themed shell, over apps built by the test."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.env.ref("base.user_admin").tour_enabled = False
        # The screens have views of their own: the default partner views grow with every installed
        # module (more columns, more filters to click), and so would the time a walk takes.
        list_view = cls._create_partner_view('<list><field name="name"/></list>')
        kanban_view = cls._create_partner_view(
            '<kanban><templates><t t-name="card"><field name="name"/></t></templates></kanban>'
        )
        search_view = cls._create_partner_view(
            '<search><filter name="clickbot_companies" string="Companies"'
            """ domain="[('is_company', '=', True)]"/></search>"""
        )
        form_view = cls._create_partner_view('<form><field name="name"/></form>')
        partner_screen = {
            "res_model": "res.partner",
            "view_mode": "list,kanban",
            "search_view_id": search_view.id,
            "view_ids": [
                Command.create({"sequence": 1, "view_mode": "list", "view_id": list_view.id}),
                Command.create({"sequence": 2, "view_mode": "kanban", "view_id": kanban_view.id}),
            ],
        }
        partners = cls.env["ir.actions.act_window"].create(
            {"name": "Clickbot partners", **partner_screen}
        )
        dialog = cls.env["ir.actions.act_window"].create(
            {
                "name": "Clickbot dialog",
                "res_model": "res.partner",
                "view_mode": "form",
                "view_id": form_view.id,
                "target": "new",
            }
        )
        # Opening it raises on the server, so the web client shows an error dialog.
        broken = cls.env["ir.actions.server"].create(
            {
                "name": "Clickbot broken screen",
                "model_id": cls.env.ref("base.model_res_partner").id,
                "state": "code",
                "code": "raise ValueError('this screen is broken on purpose')",
            }
        )
        cls.broken_app = cls._create_menu("broken_app")
        cls._create_menu("broken_app_sound", partners, cls.broken_app, sequence=1)
        cls._create_menu("broken_app_broken", broken, cls.broken_app, sequence=2)
        cls.first_app = cls._create_menu("first_app")
        cls._create_menu("first_app_menu", partners, cls.first_app)
        cls.dialog_app = cls._create_menu("dialog_app", dialog)
        # It reloads the page the first time only: after a reload core walks the menus of the app
        # again from the first one, so a menu reloading every time would never let the walk go on.
        reload = cls.env["ir.actions.server"].create(
            {
                "name": "Clickbot page reload",
                "model_id": cls.env.ref("base.model_res_partner").id,
                "state": "code",
                "code": """
parameters = env["ir.config_parameter"]
if parameters.get_param("viin_backend_theme.test_clickbot_reloaded"):
    action = {
        "type": "ir.actions.act_window",
        "res_model": "res.partner",
        "views": [(%d, "list")],
        "search_view_id": (%d, "search"),
    }
else:
    parameters.set_param("viin_backend_theme.test_clickbot_reloaded", "1")
    action = {"type": "ir.actions.client", "tag": "reload"}
"""
                % (list_view.id, search_view.id),
            }
        )
        # The app has a screen of its own for the reloaded page to come back to.
        contacts = cls.env["ir.actions.act_window"].create(
            {"name": "Clickbot contacts", **partner_screen}
        )
        cls.reload_app = cls._create_menu("reload_app", contacts)
        cls._create_menu("reload_app_reload", reload, cls.reload_app, sequence=1)
        cls._create_menu("reload_app_menu", partners, cls.reload_app, sequence=2)
        cls.last_app = cls._create_menu("last_app")
        cls._create_menu("last_app_menu", partners, cls.last_app)

    @classmethod
    def _create_partner_view(cls, arch):
        # A priority no default view has, so that it is only used where an action names it.
        return cls.env["ir.ui.view"].create(
            {
                "name": "clickbot partner view",
                "model": "res.partner",
                "arch": arch,
                "priority": 1000,
            }
        )

    @classmethod
    def _create_menu(cls, name, action=None, parent=None, sequence=10):
        menu = cls.env["ir.ui.menu"].create(
            {
                "name": name,
                "sequence": sequence,
                "parent_id": parent.id if parent else False,
                "action": f"{action._name},{action.id}" if action else False,
            }
        )
        cls.env["ir.model.data"]._update_xmlids(
            [{"xml_id": f"viin_backend_theme.test_clickbot_{name}", "record": menu}]
        )
        return menu

    def _click_everywhere(self, apps, app=None, code=None, **kwargs):
        """Run core's full-mode click-everywhere with ``apps`` as the only applications.

        :param app: the one app menu to limit the run to; ``None`` walks all of ``apps``
        :param code: the script starting the walk, instead of core's ``startClickEverywhere``
        """
        menu_model = self.env["ir.ui.menu"].with_context({"ir.ui.menu.full_list": True})
        (menu_model.search([("parent_id", "=", False)]) - menu_model.concat(*apps)).active = False
        if not code:
            code = (
                'odoo.loader.modules.get("@web/webclient/clickbot/clickbot_loader")'
                ".startClickEverywhere(%s);"
                % (json.dumps(app.get_external_id()[app.id]) if app else "")
            )
        self.browser_js(
            "/odoo",
            code,
            "odoo.isReady === true",
            login="admin",
            timeout=120,
            success_signal=SUCCESS,
            **kwargs,
        )

    def _assert_fails_on_broken_menu(self, apps, app=None):
        broken_menu = "viin_backend_theme.test_clickbot_broken_app_broken"
        with (
            mute_logger("odoo.http"),
            self.assertLogs(self._logger.getChild("browser"), "ERROR"),
            self.assertRaisesRegex(AssertionError, broken_menu),
        ):
            # Fail on the error naming the menu, not on the RPC details logged before it.
            self._click_everywhere(apps, app, error_checker=lambda message: broken_menu in message)

    def test_broken_sub_menu_fails_a_run_limited_to_its_app(self):
        self._assert_fails_on_broken_menu([self.broken_app], app=self.broken_app)

    def test_broken_sub_menu_fails_a_run_over_all_apps(self):
        self._assert_fails_on_broken_menu([self.broken_app, self.last_app])

    def test_a_walk_goes_on_after_a_menu_reloads_the_page(self):
        with self.assertLogs(self._logger.getChild("browser"), "INFO") as logs:
            self._click_everywhere([self.first_app, self.reload_app, self.last_app])

        lines = [record.getMessage() for record in logs.records]
        walked = [
            line.rsplit(" ", 1)[-1]
            for line in lines[: lines.index(SUCCESS)]
            if line.startswith("Testing menu ")
        ]
        # Walked before the page reload, then once more by the walk that goes on after it.
        self.assertEqual(walked.count("viin_backend_theme.test_clickbot_reload_app_reload"), 2)
        self.assertIn("viin_backend_theme.test_clickbot_reload_app_menu", walked)
        self.assertIn("viin_backend_theme.test_clickbot_last_app_menu", walked)
        # A walk started over after the reload would walk the apps before it a second time.
        self.assertEqual(walked.count("viin_backend_theme.test_clickbot_first_app_menu"), 1)

    def test_a_walk_resumed_before_the_navbar_is_rendered_walks_every_app(self):
        # After a page reload core's saved state is handed back as soon as the clickbot bundle is
        # loaded, which may be before the navbar is rendered. The apps menu is taken off the page
        # for the time of that call, the order of the two not being the test's to choose.
        saved_state = {
            "light": False,
            "studioCount": 0,
            "testedApps": [],
            "testedMenus": [],
            "testedFilters": 0,
            "testedModals": 0,
            "appIndex": 0,
            "menuIndex": 0,
            "subMenuIndex": 0,
        }
        code = """
            const { loadBundle } = odoo.loader.modules.get("@web/core/assets");
            loadBundle("web.assets_clickbot").then(() => {
                const appsMenu = document.querySelector(".o_navbar_apps_menu");
                const place = document.createComment("apps menu");
                appsMenu.replaceWith(place);
                window.clickEverywhere(undefined, false, %s);
                place.replaceWith(appsMenu);
            });
        """ % json.dumps(saved_state)
        with self.assertLogs(self._logger.getChild("browser"), "INFO") as logs:
            self._click_everywhere([self.first_app, self.last_app], code=code)

        lines = [record.getMessage() for record in logs.records]
        walked = [
            line.rsplit(" ", 1)[-1]
            for line in lines[: lines.index(SUCCESS)]
            if line.startswith("Testing menu ")
        ]
        self.assertIn("viin_backend_theme.test_clickbot_first_app_menu", walked)
        self.assertIn("viin_backend_theme.test_clickbot_last_app_menu", walked)

    def test_success_is_reported_after_every_app_is_walked(self):
        with self.assertLogs(self._logger.getChild("browser"), "INFO") as logs:
            self._click_everywhere([self.first_app, self.dialog_app, self.last_app])

        lines = [record.getMessage() for record in logs.records]
        walked = {}
        clicks = []
        for line in lines[: lines.index(SUCCESS)]:
            if line.startswith("Testing menu "):
                clicks = walked.setdefault(line.rsplit(" ", 1)[-1], [])
            else:
                clicks.append(line)
        for name in ("first_app_menu", "last_app_menu"):
            menu_clicks = walked.get(f"viin_backend_theme.test_clickbot_{name}", [])
            with self.subTest(menu=name):
                self.assertIn("Testing view switch: kanban", menu_clicks)
                self.assertTrue(
                    [line for line in menu_clicks if line.startswith("Clicking on: filter ")],
                    "no search filter was clicked",
                )
        # The app opening a dialog is walked too: its dialog is noticed and closed, and the walk
        # goes on. Core counts that dialog once per look at a page still busy, so how many times it
        # is counted depends on the speed of the machine.
        dialog_lines = walked.get("viin_backend_theme.test_clickbot_dialog_app", [])
        self.assertTrue(
            [line for line in dialog_lines if line.startswith("Modal detected: ")],
            "the dialog of the dialog app was not walked",
        )
        self.assertIn("Clicking on: modal close button", dialog_lines)
        self.assertIn("Successfully tested 3 apps", lines)
