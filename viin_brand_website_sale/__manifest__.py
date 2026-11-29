{
    'name': "Website eCommerce Debranding for Viindoo",
    'name_vi_VN': "",

    'summary': """
Debranding Website eCommerce for Viindoo""",

    'summary_vi_VN': """
Làm lại màu sắc Phần mềm thương mại điện tử theo thương hiệu Viindoo
        """,

    'description': """

Editions Supported
==================
1. Community Edition

    """,

    'description_vi_VN': """

Ấn bản được Hỗ trợ
==================
1. Ấn bản Community

    """,

    'author': "Viindoo",
    'website': "https://viindoo.com/apps/modules/18.0/viin_brand_website_sale?force_show=1",
    'live_test_url': "https://v18demo-int.viindoo.com",
    'live_test_url_vi_VN': "https://v18demo-vn.viindoo.com",
    'support': "apps.support@viindoo.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/Viindoo/odoo/blob/15.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Website/Website',
    'version': '0.2.0',

    # any module necessary for this one to work correctly
    'depends': ['website_sale'],

    # always loaded
    'data': [
        # 'security/ir.model.access.csv',
        'views/templates.xml',
    ],

    'images': [
        # 'static/description/main_screenshot.png'
        ],
    'installable': True,
    'auto_install': ['website_sale'],
    'price': 0.0,
    'currency': 'EUR',
    'license': 'OPL-1',
}
