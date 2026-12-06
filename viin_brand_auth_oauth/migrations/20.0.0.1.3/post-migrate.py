from odoo import SUPERUSER_ID, api


def migrate(cr, version):
    # The module used to delete the Odoo.com Accounts provider; core creates it again, allowed, when it updates.
    # Turn it off as a fresh installation does: an administrator allows it like any other sign-in provider.
    env = api.Environment(cr, SUPERUSER_ID, {})
    provider = env.ref('auth_oauth.provider_openerp', raise_if_not_found=False)
    if provider:
        provider.enabled = False
