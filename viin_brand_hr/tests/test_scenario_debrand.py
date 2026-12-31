from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestScenarioDebrand(TransactionCase):

    def _assert_job_description_names_no_product(self):
        description = self.env.ref('hr.job_ceo').description
        self.assertNotIn('Odoo', description)
        self.assertNotIn('Viindoo', description)
        self.assertTrue(description)

    def test_scenario_job_description_names_no_product(self):
        self.env['hr.employee']._load_scenario()
        self._assert_job_description_names_no_product()

    def test_demo_data_job_description_names_no_product(self):
        self.env['hr.employee'].load_demo_data()
        self._assert_job_description_names_no_product()

    def test_company_without_employees_gets_no_employee_onboarding(self):
        company = self.env.ref('base.main_company')
        self.env['hr.employee'].search([('company_id', '=', company.id)]).write({'active': False})
        self.assertFalse(
            self.env['hr.employee'].is_onboarding(company.ids),
            "the employee screen offers no sample employees and showcases no application",
        )

    def test_employee_list_help_offers_no_other_application_nor_sample_data(self):
        help_html = str(self.env.ref('hr.open_view_employee_list_my').help)
        self.assertIn('o_view_nocontent_smiling_face', help_html)
        self.assertNotIn('<img', help_html, "no showcase of other applications")
        self.assertNotIn('type="action"', help_html, "no button loading sample employees")

    def test_employee_directory_help_offers_no_other_application(self):
        help_html = str(self.env.ref('hr.hr_employee_public_action').help)
        self.assertIn('o_view_nocontent_smiling_face', help_html)
        self.assertNotIn('<img', help_html, "no showcase of other applications")
