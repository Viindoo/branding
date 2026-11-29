{
    'name': "Slides Forum Branding For Viindoo",
    'name_vi_VN': "Giao diện Viindoo cho module Forum",

    'summary': """
Theme branding Viindoo for module Slides Forum""",
    'summary_vi_VN': """
Giao diện brand Viindoo cho module Slides Forum
""",

    'description': """
What it does
============
This module will change color in navigate bar, button and logo,v.v module Slides Forum following Viindoo's brand


Editions Supported
==================
1. Community Edition
2. Enterprise Edition

    """,

    'description_vi_VN': """
Ứng dụng này làm gì
===================
Module này sẽ thay đổi giao diện module Slides Forum theo thương hiệu Viindoo


Ấn bản được Hỗ trợ
==================
1. Ấn bản Community
2. Ấn bản Enterprise

""",

    'author': "Viindoo",
    'website': "https://viindoo.com/apps/modules/18.0/viin_brand_website_slides_forum?force_show=1",
    'live_test_url': "https://v18demo-int.viindoo.com",
    'live_test_url_vi_VN': "https://v18demo-vn.viindoo.com",
    'support': "apps.support@viindoo.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/15.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Website/eLearning',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['website_slides_forum', 'viin_brand_website_forum'],
    # always loaded
    'post_init_hook': 'post_init_hook',
    'installable': True,
    'auto_install': ['website_slides_forum'],
    'price': 0.0,
    'currency': 'EUR',
    'license': 'OPL-1',
}
