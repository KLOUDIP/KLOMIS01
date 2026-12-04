# -*- coding: utf-8 -*-

from odoo import _, models


class StockPicking(models.Model):
    _inherit = 'stock.picking'

    # Outgoing deliveries to a blocked customer cannot be validated.
    # Receipts and internal transfers are not affected.
    def button_validate(self):
        for picking in self.filtered(lambda p: p.picking_type_code == 'outgoing'):
            partners = picking.partner_id | picking.sale_id.partner_id | picking.sale_id.partner_invoice_id
            partners._check_not_blocked(_("validate this delivery"))
        return super().button_validate()
