from lxml import etree

from odoo.fields import Domain
from odoo.tests.common import TransactionCase, tagged
from odoo.tools import convert_file
from odoo.tools.safe_eval import safe_eval

ARCH = """
<form>
    <app name="kept">
        <block title="Kept">
            <setting id="plain"><field name="company_id"/></setting>
            <setting id="installable"><field name="module_base_import"/></setting>
        </block>
        <block title="Emptied">
            <setting id="upsell"><field name="module_enterprise_only" widget="upgrade_boolean"/></setting>
            <setting id="no_module"><field name="module_ghost"/></setting>
        </block>
    </app>
    <app name="emptied">
        <block title="Emptied too">
            <setting id="upsell_too"><field name="module_other_enterprise" widget="upgrade_boolean"/></setting>
        </block>
    </app>
</form>
"""


@tagged('post_install', '-at_install')
class TestHideEnterpriseUpsell(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.settings = cls.env['res.config.settings']
        cls.env['ir.module.module'].create({'name': 'ghost', 'state': 'uninstallable'})

    def test_hides_upsell_settings_and_the_containers_they_empty(self):
        doc = etree.fromstring(ARCH)

        self.settings._hide_unusable_settings(doc)

        hidden = {
            node.get('id') or node.get('title') or node.get('name')
            for node in doc.xpath('//*[@invisible="1"]')
        }
        self.assertEqual(
            hidden,
            {'upsell', 'no_module', 'upsell_too', 'Emptied', 'Emptied too', 'emptied'},
        )

    def test_real_settings_view_hides_the_upsell_setting_and_its_app(self):
        view = self.env['ir.ui.view'].create({
            'name': 'viin_brand upsell test',
            'type': 'form',
            'model': 'res.config.settings',
            'inherit_id': self.env.ref('base.res_config_settings_view_form').id,
            'arch': """
                <xpath expr="//form" position="inside">
                    <app string="Upsell" name="viin_upsell_test">
                        <block title="Upsell">
                            <setting id="viin_upsell_test">
                                <field name="module_base_import" widget="upgrade_boolean"/>
                            </setting>
                        </block>
                    </app>
                </xpath>
            """,
        })

        doc = etree.fromstring(self.settings.get_view(view.id)['arch'])

        self.assertEqual(doc.xpath('//setting[@id="viin_upsell_test"]')[0].get('invisible'), '1')
        self.assertEqual(doc.xpath('//app[@name="viin_upsell_test"]')[0].get('invisible'), '1')

    def _block_after_hiding(self, content):
        """Return the block of a settings app holding an upsell and ``content``, once hidden."""
        doc = etree.fromstring("""
            <form>
                <app name="scanning">
                    <block title="Scanning">
                        <setting id="scan_upsell">
                            <field name="module_enterprise_only" widget="upgrade_boolean"/>
                        </setting>
                        %s
                    </block>
                </app>
            </form>
        """ % content)
        self.settings._hide_unusable_settings(doc)
        return doc.find('app/block')

    def test_a_block_left_with_only_placeholders_is_hidden_with_its_app(self):
        block = self._block_after_hiding("""
            <!-- filled by the modules that add a scanning option -->
            <div id="scan_moves" class="row"/>
            <field name="company_id" invisible="1"/>
        """)

        self.assertEqual(block.get('invisible'), '1')
        self.assertEqual(block.getparent().get('invisible'), '1')

    def test_a_block_holding_anything_a_user_sees_stays(self):
        for content in (
            '<div id="scan_message"><span>Save first.</span></div>',
            '<div class="alert">Save first.</div>',
            '<field name="company_id"/>',
            '<widget name="res_config_edition"/>',
            'Save first.',
        ):
            with self.subTest(content=content):
                block = self._block_after_hiding(content)

                self.assertNotEqual(block.get('invisible'), '1')
                self.assertNotEqual(block.getparent().get('invisible'), '1')

    def test_a_setting_added_to_an_emptied_block_shows_with_its_title(self):
        view = self.env['ir.ui.view'].create({
            'name': 'viin_brand placeholder block',
            'type': 'form',
            'model': 'res.config.settings',
            'inherit_id': self.env.ref('base.res_config_settings_view_form').id,
            'arch': """
                <xpath expr="//form" position="inside">
                    <app string="Scanning" name="viin_scanning_test">
                        <block title="Scanning" id="viin_scanning_block">
                            <setting id="viin_scan_upsell">
                                <field name="module_base_import" widget="upgrade_boolean"/>
                            </setting>
                            <div id="viin_scan_slot"/>
                        </block>
                    </app>
                </xpath>
            """,
        })
        arch = self.settings.get_view(self.env.ref('base.res_config_settings_view_form').id)['arch']
        emptied = etree.fromstring(arch).xpath('//block[@id="viin_scanning_block"]')[0]
        self.assertEqual(emptied.get('invisible'), '1')

        self.env['ir.ui.view'].create({
            'name': 'viin_brand placeholder block filled',
            'type': 'form',
            'model': 'res.config.settings',
            'inherit_id': view.id,
            'arch': """
                <xpath expr="//div[@id='viin_scan_slot']" position="before">
                    <setting id="viin_scan_usable">
                        <field name="module_base_import"/>
                    </setting>
                </xpath>
            """,
        })

        arch = self.settings.get_view(self.env.ref('base.res_config_settings_view_form').id)['arch']
        doc = etree.fromstring(arch)
        block = doc.xpath('//block[@id="viin_scanning_block"]')[0]
        self.assertNotEqual(block.get('invisible'), '1')
        self.assertNotEqual(block.getparent().get('invisible'), '1')
        self.assertNotEqual(doc.xpath('//setting[@id="viin_scan_usable"]')[0].get('invisible'), '1')

    def test_company_suggestion_setting_is_hidden(self):
        doc = etree.fromstring(self.settings.get_view(self.env.ref('base.res_config_settings_view_form').id)['arch'])

        self.assertEqual(doc.xpath('//setting[@id="partner_autocomplete"]')[0].get('invisible'), '1')

    def test_apps_action_hides_to_buy_modules_and_keeps_other_domains(self):
        Module = self.env['ir.module.module']
        stub = Module.create({'name': 'enterprise_stub', 'to_buy': True, 'state': 'uninstallable'})
        theme = Module.create({'name': 'theme_stub', 'state': 'uninstalled'})
        action = self.env.ref('base.open_module_tree')
        action.domain = "['!', ('name', '=like', 'theme_%')]"

        for _loaded_twice in range(2):
            convert_file(self.env, 'viin_brand', 'data/viin_brand_data.xml', None)

        candidates = stub | theme | Module.search([('name', '=', 'base')])
        found = Module.search(Domain(safe_eval(action.domain)) & Domain('id', 'in', candidates.ids))
        self.assertEqual(found.mapped('name'), ['base'])
        self.assertEqual(action.domain.count('to_buy'), 1)

    def test_restoring_the_apps_action_drops_only_the_to_buy_condition(self):
        Module = self.env['ir.module.module']
        action = self.env.ref('base.open_module_tree')
        action.domain = "['!', ('name', '=like', 'theme_%')]"
        convert_file(self.env, 'viin_brand', 'data/viin_brand_data.xml', None)

        Module._restore_domain_for_action()

        self.assertNotIn('to_buy', action.domain)
        theme = Module.create({'name': 'theme_stub', 'state': 'uninstalled'})
        self.assertFalse(Module.search(Domain(safe_eval(action.domain)) & Domain('id', '=', theme.id)))

        action.domain = "[('to_buy', '=', False)]"
        Module._restore_domain_for_action()
        self.assertFalse(action.domain)
