# -*- coding: utf-8 -*-
{
    'name': 'Customer Branches',
    'summary': 'Branch-wise invoicing addressed to the top (legal) company',
    'description': """
Customer branches
=================
* A branch is a company contact under the top company, ticked "Is Branch".
  It keeps its own receivables, follow-ups, credit limit and block status.
* Invoices for a branch print the top company's legal name, TIN and address,
  with the branch name shown separately (Sri Lankan tax invoice and the
  standard invoice).
* "Legal Entity" on contacts, invoices and journal items allows grouping
  by the top company.
    """,
    'category': 'Accounting',
    'version': '19.0.1.0.0',
    'author': 'KLOUDIP (Pvt) Ltd',
    'depends': ['contacts', 'account', 'vkd_lk_account_tax_report'],
    'data': [
        'views/res_partner_views.xml',
        'views/account_move_views.xml',
        'report/report_invoice.xml',
    ],
    'license': 'OPL-1',
    'application': False,
    'installable': True,
    'auto_install': False,
}
