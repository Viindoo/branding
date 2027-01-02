import json

from odoo.fields import Command
from odoo.tests.common import new_test_user, tagged

from odoo.addons.account.tests.common import AccountTestInvoicingCommon

ACCOUNTING_GROUPS = (
    'account.group_account_invoice',
    'account.group_account_basic',
    'account.group_account_readonly',
    'account.group_account_user',
    'account.group_account_manager',
)


@tagged('post_install', '-at_install')
class TestDashboardAccess(AccountTestInvoicingCommon):

    def test_accounting_users_read_the_journal_cards_of_a_company_without_sale_invoice(self):
        company = self.company_data['company']
        for group in ACCOUNTING_GROUPS:
            with self.subTest(group=group):
                user = new_test_user(
                    self.env, login=group, groups=group,
                    company_id=company.id, company_ids=[Command.set(company.ids)],
                )
                journals = self.env['account.journal'].with_user(user).search([('company_id', '=', company.id)])
                cards = {journal.type: json.loads(journal.kanban_dashboard) for journal in journals}
                # the guide of a sales journal without invoice is what brings a settings action to the card
                self.assertTrue(cards['sale']['show_invoice_guide'])
