# -*- coding: utf-8 -*-
{
    "name": "Xbo Pos Daily Sale Report",

    'version': '19.0.0.0',

    'summary': """Xbo Pos Daily Sale Report""",

    'description': """Xbo Pos Daily Sale Report button hide group wise""",

    'category': 'POS',

    'author': "Xbeeo",

    'website': 'https://xbeeo.com/',

    'depends': ['base','point_of_sale'],

    "data": [
        'security/security.xml',
    ],
    "assets": {
            "point_of_sale._assets_pos": [
                "xbo_pos_daily_sale_report/static/src/**/*",
            ],
        },

}
