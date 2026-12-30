{
    'name': "Viindoo debranding for HTML Editor",
    'name_vi_VN': "Làm lại nhận diện thương hiệu cho HTML Editor",

    'summary': """This module debrands the HTML Editor module for Viindoo brand""",

    'summary_vi_VN': """Mô-đun này làm lại nhận diện thương hiệu Viindoo cho HTML Editor""",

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
    'website': "https://viindoo.com/apps/modules/20.0/viin_brand_html_editor?force_show=1",
    'live_test_url': "https://v20demo-int.viindoo.com",
    'live_test_url_vi_VN': "https://v20demo-vn.viindoo.com",
    'support': "apps.support@viindoo.com",
    'category': 'Productivity',
    'version': '0.1.5',
    'depends': ['html_editor', 'web', 'viin_brand'],
    'assets': {
        'web.assets_frontend': [
            # After core's colour combination rules, whose primary button it paints again.
            ('after', 'html_editor/static/src/scss/html_editor.common.scss',
             'viin_brand_html_editor/static/src/scss/primary_button_contrast.scss'),
        ],
        'html_editor.assets_media_dialog': [
            'viin_brand_html_editor/static/src/main/media_dialog_brand.js',
        ],
        'html_editor.assets_editor': [
            'viin_brand_html_editor/static/src/main/image_crop_brand.js',
            'viin_brand_html_editor/static/src/main/link_popover_brand.xml',
        ],
        'web.assets_unit_tests': [
            'viin_brand_html_editor/static/tests/html_editor_brand.test.js',
        ],
        # Core's colour tests of the editor compare computed colours with core's literals, those of
        # the content palette and of the editor's accents. The unit-test bundle seeds core's
        # colours; the production bundles keep the brand's (tests/test_core_palette_pin.py and
        # tests/test_brand_scheme.py).
        'web.assets_unit_tests_setup': [
            ('before', 'html_editor/static/src/scss/html_editor.variables.scss',
             'viin_brand_html_editor/static/tests/scss/core_palette_pin.scss'),
        ],
        # Ahead of the editor's defaults: the accent of its switches and of the website and email
        # builders is the brand cyan.
        'web._assets_primary_variables': [
            ('before', 'html_editor/static/src/scss/html_editor.variables.scss',
             'viin_brand_html_editor/static/src/scss/html_editor_accent.scss'),
        ],
    },
    'installable': True,
    'auto_install': ['html_editor'],
    'price': 0.0,
    'currency': 'EUR',
    'license': 'OPL-1',
}
