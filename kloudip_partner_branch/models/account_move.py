# -*- coding: utf-8 -*-

from odoo import api, fields, models


class AccountMove(models.Model):
    _inherit = 'account.move'

    legal_partner_id = fields.Many2one(
        'res.partner', string="Legal Entity",
        related='partner_id.legal_partner_id', store=True, index=True)
    branch_partner_id = fields.Many2one(
        'res.partner', string="Customer Branch",
        compute='_compute_branch_partner_id',
        help="Set when the customer is a branch: invoices are then addressed "
             "to the Legal Entity and show this branch separately.")
    branch_display_name = fields.Char(compute='_compute_branch_partner_id')

    @api.depends('partner_id.commercial_partner_id.is_branch', 'partner_id.commercial_partner_id.branch_name')
    def _compute_branch_partner_id(self):
        for move in self:
            branch = move.partner_id.commercial_partner_id
            if branch.is_branch:
                move.branch_partner_id = branch
                move.branch_display_name = branch.branch_name or branch.name
            else:
                move.branch_partner_id = False
                move.branch_display_name = False


class AccountMoveLine(models.Model):
    _inherit = 'account.move.line'

    legal_partner_id = fields.Many2one(
        'res.partner', string="Legal Entity",
        related='partner_id.legal_partner_id', store=True, index=True)
