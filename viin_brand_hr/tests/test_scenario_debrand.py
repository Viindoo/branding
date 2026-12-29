from odoo.tests.common import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestScenarioDebrand(TransactionCase):

    def _assert_job_description_names_no_product(self):
        description = self.env.ref('hr.job_ceo').description
        self.assertNotIn('Odoo', description)
        self.assertNotIn('Viindoo', description)
        self.assertIn('Demonstration of different services for each client', description)

    def test_scenario_job_description_names_no_product(self):
        self.env['hr.employee']._load_scenario()
        self._assert_job_description_names_no_product()

    def test_demo_data_job_description_names_no_product(self):
        self.env['hr.employee']._load_demo_data()
        self._assert_job_description_names_no_product()

    def test_employee_list_help_offers_no_other_application_nor_sample_data(self):
        help_html = str(self.env.ref('hr.open_view_employee_list_my').help)
        self.assertIn('Add a new employee', help_html)
        self.assertNotIn('<img', help_html, "no showcase of other applications")
        self.assertNotIn('type="action"', help_html, "no button loading sample employees")

    def test_employee_directory_help_offers_no_other_application(self):
        help_html = str(self.env.ref('hr.hr_employee_public_action').help)
        self.assertIn('Add a new employee', help_html)
        self.assertNotIn('<img', help_html, "no showcase of other applications")
