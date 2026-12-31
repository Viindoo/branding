{
    'name': "Recruitment Branding For Viindoo",
    'name_vi_VN': "Giao diện Viindoo cho module Tuyển dụng",

    'summary': "This module brands Recruitment with Viindoo: the empty state of the applications names Viindoo.",
    'summary_vi_VN': "Mô-đun này thay đổi giao diện Tuyển dụng theo thương hiệu Viindoo: màn hình trống của danh sách ứng viên nhắc tới Viindoo.",

    'description': """
What it does
============
This module brands Recruitment with Viindoo: the empty state of the applications names Viindoo.

It also hides the purchase of SMS credits, a paid service of Odoo S.A., from the Recruitment
settings. Sending text messages is unchanged.

Editions Supported
==================
1. Community Edition
2. Enterprise Edition

    """,

    'description_vi_VN': """
Ứng dụng này làm gì
===================
Mô-đun này thay đổi giao diện Tuyển dụng theo thương hiệu Viindoo: màn hình trống của danh sách ứng
viên nhắc tới Viindoo.

Mô-đun cũng ẩn mục mua credit SMS, một dịch vụ trả phí của Odoo S.A., khỏi phần thiết lập Tuyển dụng.
Việc gửi tin nhắn SMS không đổi.

Ấn bản được Hỗ trợ
==================
1. Ấn bản Community
2. Ấn bản Enterprise

""",

    'author': "Viindoo",
    'website': "https://viindoo.com/apps/modules/20.0/viin_brand_hr_recruitment",
    'live_test_url': "https://v20demo-int.viindoo.com",
    'live_test_url_vi_VN': "https://v20demo-vn.viindoo.com",
    # 'demo_video_url': "https://www.youtube.com/watch?v=xa8pxRnZpWs",
    # 'demo_video_url_vi_VN': "https://www.youtube.com/watch?v=xa8pxRnZpWs",
    'support': "apps.support@viindoo.com",

    'category': 'Human Resources/Recruitment',
    'version': '0.1.1',

    # viin_brand: owns the hook that hides the settings Viindoo does not offer
    'depends': ['hr_recruitment', 'viin_brand'],

    'data': [
        'views/hr_applicant_views.xml',
    ],
    # 'demo': [],
    'assets': {
        'web.assets_backend': [
            'viin_brand_hr_recruitment/static/src/views/recruitment_helper_view.xml',
        ],
        'web.assets_unit_tests': [
            'viin_brand_hr_recruitment/static/tests/recruitment_helper.test.js',
        ],
    },
    'installable': True,
    'auto_install': True,
    'price': 0.0,
    'currency': 'EUR',
    'license': 'OPL-1',
}
