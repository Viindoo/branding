# Part of Viindoo. See LICENSE file for full copyright and licensing details.
from lxml import html

from odoo.tests.common import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestMailingSocialLinks(TransactionCase):
    """A mailing goes out under the sender's name, so it links to no account the sender does not own."""

    def _rendered_links(self, company):
        block = self.env["ir.qweb"]._render("mass_mailing.s_social_media_template", {"res_company": company})
        links = html.fragment_fromstring(str(block), create_parent="div").xpath("//a[@data-platform]")
        return {link.get("data-platform").removeprefix("customLink-"): link.get("href") for link in links}

    def test_a_company_without_accounts_links_to_nobody(self):
        company = self.env["res.company"].create({"name": "No social links"})

        links = self._rendered_links(company)

        self.assertTrue(links)
        self.assertEqual(set(links.values()), {"#"})

    def test_a_company_account_is_the_one_linked(self):
        company = self.env["res.company"].create({
            "name": "Own links",
            "social_facebook": "https://www.facebook.com/our.company",
        })

        links = self._rendered_links(company)

        self.assertEqual(links.pop("social_facebook"), "https://www.facebook.com/our.company")
        self.assertEqual(set(links.values()), {"#"})
