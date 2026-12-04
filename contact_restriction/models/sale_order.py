# -*- coding: utf-8 -*-

from odoo import _, models


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    # Draft quotations are allowed for blocked customers; only confirmation is blocked.
    def action_confirm(self):
        for order in self:
            (order.partner_id | order.partner_invoice_id)._check_not_blocked(_("confirm this quotation"))
        return super().action_confirm()
