{
    'name': "Forum Branding For Viindoo",
    'name_vi_VN': "Giao diện Viindoo cho module Forum",

    'summary': """
Theme branding Viindoo for module Events""",
    'summary_vi_VN': """
Giao diện brand Viindoo cho module Events
""",

    'description': """
What it does
============
This module will change color in navigate bar, button and logo,v.v module Forum following Viindoo's brand


Editions Supported
==================
1. Community Edition
2. Enterprise Edition

    """,

    'description_vi_VN': """
Ứng dụng này làm gì
===================
Module này sẽ thay đổi giao diện module Forum theo thương hiệu Viindoo


Ấn bản được Hỗ trợ
==================
1. Ấn bản Community
2. Ấn bản Enterprise

""",

    'author': "Viindoo",
    'website': "https://viindoo.com/apps/modules/18.0/viin_brand_website_forum?force_show=1",
    'live_test_url': "https://v18demo-int.viindoo.com",
    'live_test_url_vi_VN': "https://v18demo-vn.viindoo.com",
    'support': "apps.support@viindoo.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/15.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Website/Website',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['website_forum'],
    'data': [
        'views/forum_forum_template_faq.xml',
    ],
    # always loaded
    'demo': [
        'data/forum_demo.xml',
    ],
    'post_init_hook': 'post_init_hook',
    'installable': True,
    'auto_install': True,
    'price': 0.0,
    'currency': 'EUR',
    'license': 'OPL-1',
}
