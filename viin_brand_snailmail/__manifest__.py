{
    'name': "Snail Mail Branding For Viindoo",
    'name_vi_VN': "Giao diện Viindoo cho module Snail Mail",

    'summary': """
Theme branding Viindoo for module Snail Mail""",
    'summary_vi_VN': """
Giao diện brand Viindoo cho module Snail Mail
""",

    'description': """
What it does
============
This module will change color navigate bar, button and logo,v.v in Snail Mail following Viindoo's brand


Editions Supported
==================
1. Community Edition
2. Enterprise Edition

    """,

    'description_vi_VN': """
Ứng dụng này làm gì
===================
Module này sẽ thay đổi giao diện các module Snail Mail theo thương hiệu Viindoo


Ấn bản được Hỗ trợ
==================
1. Ấn bản Community
2. Ấn bản Enterprise

""",

    'author': "Viindoo",
    'website': "https://viindoo.com/apps/modules/18.0/viin_brand_snailmail?force_show=1",
    'live_test_url': "https://v18demo-int.viindoo.com",
    'live_test_url_vi_VN': "https://v18demo-vn.viindoo.com",
    'support': "apps.support@viindoo.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/14.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Productivity/Discuss',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['snailmail'],
    'assets': {
        'web.assets_backend': [
            'viin_brand_snailmail/static/src/components/*/*.xml',
        ],
    },

    'installable': True,
    'auto_install': True,
    'price': 0.0,
    'currency': 'EUR',
    'license': 'OPL-1',
}
