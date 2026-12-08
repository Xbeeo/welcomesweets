# -*- coding: utf-8 -*-
{
    "name": "SSOL WS Reporting",

    'version': '18.0.0.0',

    'summary': """SSOL WS Reporting""",

    'sequence': -1,

    'description': """SSOL WS Reporting""",

    'category': 'all',

    'author': "SelectaSol",

    'website': 'https://selectasol.com',

    "depends": ['base', 'stock', 'mrp', 'point_of_sale', 'ssol_ws_customization'],

    "data": [
        'security/ir.model.access.csv',
        'wizard/pos_profit_loss_report_wizard.xml',
        'wizard/performance_analysis_report_wizard.xml',
        'wizard/mrp_department_report_wizard.xml',
        'wizard/transfer_order_wizard_view.xml',
        'report/action_report.xml',
        'report/performance_analysis_template.xml',
        'report/department_mrp_template.xml',
        'report/pos_sale_report_template.xml',
        'report/custom_report_invoice.xml',
        'report/transfer_order_template.xml',

    ],

    'license': 'LGPL-3',
    'installable': True,
    'auto_install': False,
}
