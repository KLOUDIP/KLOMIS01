# -*- coding: utf-8 -*-

from odoo import _, models


class AccountMove(models.Model):
    _inherit = 'account.move'

    # Drafts may be created; posting a customer invoice is blocked.
    # Credit notes and vendor bills are not affected.
    def _post(self, soft=True):
        for move in self.filtered(lambda m: m.move_type in ('out_invoice', 'out_receipt')):
            move.partner_id._check_not_blocked(_("post this invoice"))
        return super()._post(soft=soft)
