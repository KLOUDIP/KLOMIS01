# -*- coding: utf-8 -*-

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class ResPartner(models.Model):
    _inherit = 'res.partner'

    is_branch = fields.Boolean(
        string="Is Branch",
        tracking=True,
        help="Tick on a company contact that is a branch of its parent company. "
             "The branch keeps its own receivables, credit limit and block status, "
             "but invoices print the parent (legal) company's name, TIN and address.",
    )
    branch_name = fields.Char(
        string="Branch Name",
        help="Short branch name printed on invoices, e.g. 'Dehiwala Branch'. "
             "If empty, the contact name is used.",
    )
    legal_partner_id = fields.Many2one(
        'res.partner',
        string="Legal Entity",
        compute='_compute_legal_partner_id',
        store=True,
        recursive=True,
        index=True,
        help="The legal company invoices are addressed to: the top company for "
             "branches and their contacts, otherwise the company itself.",
    )
    branch_count = fields.Integer(compute='_compute_branch_count')

    @api.depends('is_company', 'is_branch', 'parent_id', 'parent_id.legal_partner_id')
    def _compute_legal_partner_id(self):
        for partner in self:
            if partner.parent_id and (not partner.is_company or partner.is_branch):
                partner.legal_partner_id = partner.parent_id.legal_partner_id or partner.parent_id
            else:
                partner.legal_partner_id = partner

    def _compute_branch_count(self):
        for partner in self:
            partner.branch_count = self.search_count(
                [('parent_id', '=', partner.id), ('is_branch', '=', True)]) if partner.id else 0

    @api.constrains('is_branch', 'is_company', 'parent_id')
    def _check_branch(self):
        for partner in self.filtered('is_branch'):
            if not partner.is_company or not partner.parent_id:
                raise ValidationError(_(
                    "%(partner)s: a branch must be a Company contact with a parent company.",
                    partner=partner.display_name))

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            self._branch_address_type(vals)
        return super().create(vals_list)

    def write(self, vals):
        self._branch_address_type(vals)
        return super().write(vals)

    @api.model
    def _branch_address_type(self, vals):
        """A branch keeps its own address. Odoo copies the parent's address onto
        every child of type "contact" (when it is linked and whenever the
        parent's address changes), so a branch is stored as type "other"."""
        if vals.get('is_branch') and vals.get('type', 'contact') == 'contact':
            vals['type'] = 'other'

    @api.onchange('is_branch')
    def _onchange_is_branch(self):
        """Copy the parent's commercial defaults when a contact becomes a branch.
        They can be changed independently afterwards."""
        parent = self.parent_id
        if self.is_branch and self.type == 'contact':
            self.type = 'other'
        if not self.is_branch or not parent:
            return
        if not self.vat:
            self.vat = parent.legal_partner_id.vat or parent.vat
        if not self.branch_name:
            self.branch_name = self.name
        for fname in ('property_payment_term_id', 'property_product_pricelist',
                      'property_account_position_id', 'user_id',
                      'use_partner_credit_limit', 'credit_limit'):
            if fname in self._fields and fname in parent._fields:
                self[fname] = parent[fname]

    def _compute_same_vat_partner_id(self):
        # Branches share the top company's TIN on purpose: do not warn about it.
        super()._compute_same_vat_partner_id()
        for partner in self:
            other = partner.same_vat_partner_id
            if other and other.legal_partner_id == partner.legal_partner_id:
                partner.same_vat_partner_id = False

    def action_view_branches(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _("Branches"),
            'res_model': 'res.partner',
            'view_mode': 'list,form',
            'domain': [('parent_id', '=', self.id), ('is_branch', '=', True)],
            'context': {'default_parent_id': self.id, 'default_is_company': True,
                        'default_is_branch': True},
        }
