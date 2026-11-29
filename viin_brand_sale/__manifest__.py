{
    'name': "Sale Branding For Viindoo",
    'name_vi_VN': "Giao diện Viindoo cho module Sale",

    'summary': """
Theme branding Viindoo for module Sale""",
    'summary_vi_VN': """
Giao diện brand Viindoo cho module Sale
""",

    'description': """
What it does
============
This module will change color navigate bar, button and logo,v.v in Sale following Viindoo's brand

Editions Supported
==================
1. Community Edition
2. Enterprise Edition

    """,

    'description_vi_VN': """
Ứng dụng này làm gì
===================
Module này sẽ thay đổi giao diện các module Sale theo thương hiệu Viindoo

Ấn bản được Hỗ trợ
==================
1. Ấn bản Community
2. Ấn bản Enterprise

""",

    'author': "Viindoo",
    'website': "https://viindoo.com/apps/modules/19.0/viin_brand_sale?force_show=1",
    'live_test_url': "https://v19demo-int.viindoo.com",
    'live_test_url_vi_VN': "https://v19demo-vn.viindoo.com",
    'support': "apps.support@viindoo.com",

    'category': 'Sales/Sales',
    'version': '0.1.2',

    # viin_brand: owns the hook that hides the rows of Enterprise shipping connectors
    'depends': ['sale', 'viin_brand'],

    'data': [
        'views/sale_views.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'viin_brand_sale/static/src/js/sale_action_helper/sale_action_helper.js',
            'viin_brand_sale/static/src/views/sale_file_upload_kanban/sale_file_upload_kanban_renderer.js',
            'viin_brand_sale/static/src/views/sale_file_upload_list/sale_file_upload_list_renderer.js',
        ],
    },
    'installable': True,
    'auto_install': True,
    'price': 0.0,
    'currency': 'EUR',
    'license': 'OPL-1',
}
