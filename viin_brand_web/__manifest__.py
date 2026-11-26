{
    'name': "Web Debranding for Viindoo",
    'name_vi_VN': "",

    'summary': """
Debranding Web Builder for Viindoo""",

    'summary_vi_VN': """
Làm lại màu sắc Bộ công cụ dựng web theo thương hiệu Viindoo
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
    'website': "https://viindoo.com/apps/modules/18.0/viin_brand_web?force_show=1",
    'live_test_url': "https://v18demo-int.viindoo.com",
    'live_test_url_vi_VN': "https://v18demo-vn.viindoo.com",
    'support': "apps.support@viindoo.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/Viindoo/odoo/blob/15.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Productivity',
    'version': '0.1.1',

    # any module necessary for this one to work correctly
    'depends': ['web'],

    # always loaded
    'assets': {
        'web.assets_backend': [
            'viin_brand_web/static/src/scss/mobile_apps_funnel.scss',
            'viin_brand_web/static/src/core/dialog/dialog.js',
            'viin_brand_web/static/src/core/errors/error_dialogs.xml',
            'viin_brand_web/static/src/core/webclient/settings_form_view/widgets/res_config_edition.xml',
            'viin_brand_web/static/src/core/webclient/settings_form_view/widgets/mobile_apps_funnel.xml',
        ],
        'web.assets_frontend': [
            'viin_brand_web/static/src/public/session_expired_notifications.js',
            'viin_brand_web/static/src/public/error_notifications.js',
        ],
        'web.assets_unit_tests': [
            'viin_brand_web/static/src/public/session_expired_notifications.js',
            'viin_brand_web/static/tests/dialog_title.test.js',
            'viin_brand_web/static/tests/public_error_notifications.test.js',
        ],
    },
    'images': [
        # 'static/description/main_screenshot.png'
        ],
    'installable': True,
    'auto_install': True,
    'price': 0.0,
    'currency': 'EUR',
    'license': 'OPL-1',
}
