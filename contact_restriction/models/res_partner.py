# -*- coding: utf-8 -*-

from odoo import _, api, fields, models
from odoo.exceptions import UserError


class ResPartner(models.Model):
    _inherit = 'res.partner'

    is_blocked = fields.Boolean(string="Is Blocked", default=False, tracking=True)
    is_blocked_effective = fields.Boolean(
        string="Blocked (incl. company)",
        compute='_compute_is_blocked_effective',
        help="True when this contact, or the company/branch it belongs to "
             "(its commercial partner), is blocked.",
    )
    child_company_count = fields.Integer(compute='_compute_child_company_count')

    @api.depends('is_blocked', 'commercial_partner_id.is_blocked')
    def _compute_is_blocked_effective(self):
        for partner in self:
            partner.is_blocked_effective = partner.is_blocked or partner.commercial_partner_id.is_blocked

    def _compute_child_company_count(self):
        for partner in self:
            if partner.id and partner.is_company:
                partner.child_company_count = self.with_context(active_test=False).search_count(
                    [('id', 'child_of', partner.id), ('id', '!=', partner.id), ('is_company', '=', True)])
            else:
                partner.child_company_count = 0

    # ------------------------------------------------------------------
    # Buttons
    # ------------------------------------------------------------------
    def action_block_contact(self):
        """Block this contact only. On a company or branch this covers all of
        its own contacts (invoice/delivery/staff), because the checks look at
        the commercial partner. Child companies (branches) are NOT blocked."""
        self.write({'is_blocked': True})

    def action_unblock_contact(self):
        """Unblock this contact, and clear any flags left on its individual
        child contacts by the old cascading block. Child companies (branches)
        keep their own status."""
        individuals = self.with_context(active_test=False).search(
            [('id', 'child_of', self.ids), ('id', 'not in', self.ids), ('is_company', '=', False),
             ('commercial_partner_id', 'in', self.commercial_partner_id.ids)])
        (self | individuals).write({'is_blocked': False})

    def action_block_group(self):
        """Block this company and every company/branch under it."""
        companies = self.with_context(active_test=False).search(
            [('id', 'child_of', self.ids), ('is_company', '=', True)])
        (self | companies).write({'is_blocked': True})

    def action_unblock_group(self):
        """Unblock this company and every contact under it."""
        everyone = self.with_context(active_test=False).search([('id', 'child_of', self.ids)])
        (self | everyone).write({'is_blocked': False})

    # ------------------------------------------------------------------
    # Check used by sales, invoicing and deliveries
    # ------------------------------------------------------------------
    def _check_not_blocked(self, action):
        """Raise if any partner in self (or its company/branch) is blocked.
        :param action: translated text, e.g. _("confirm this quotation")"""
        for partner in self:
            if partner and partner.is_blocked_effective:
                blocked = partner if partner.is_blocked else partner.commercial_partner_id
                raise UserError(_("%(partner)s is blocked. You cannot %(action)s.",
                                  partner=blocked.display_name, action=action))
