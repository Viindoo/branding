# Part of Viindoo. See LICENSE file for full copyright and licensing details.
#
# Core writes the due dates of the payment term preview in a dark plum fixed in the value, which the
# dark sheet swallows.
from odoo.tests import HttpCase, new_test_user, tagged

_READ_DATE_JS = """
const luminance = (colour) => {
    const [r, g, b] = colour.match(/[\\d.]+/g).slice(0, 3).map((channel) => {
        const value = channel / 255;
        return value <= 0.03928 ? value / 12.92 : ((value + 0.055) / 1.055) ** 2.4;
    });
    return 0.2126 * r + 0.7152 * g + 0.0722 * b;
};
const backgroundOf = (element) => {
    for (let node = element; node; node = node.parentElement) {
        const colour = getComputedStyle(node).backgroundColor;
        if (colour !== "rgba(0, 0, 0, 0)") {
            return colour;
        }
    }
    return "rgb(255, 255, 255)";
};
const date = document.querySelector("[name='example_preview'] b[style]");
const colour = getComputedStyle(date).color;
const [light, dark] = [luminance(colour), luminance(backgroundOf(date))].sort((a, b) => b - a);
const contrast = (light + 0.05) / (dark + 0.05);
if (%s) {
    console.log("test successful");
} else {
    console.error("the date shows " + JSON.stringify({ colour, contrast }));
}
"""


@tagged('post_install', '-at_install')
class TestPaymentTermPreview(HttpCase):

    def _open_preview(self, scheme, expectation):
        user = new_test_user(
            self.env, login='viin_terms_%s' % scheme, groups='account.group_account_manager',
            viin_color_scheme=scheme,
        )
        term = self.env['account.payment.term'].create({'name': 'Thirty days'})
        self.browser_js(
            '/odoo/account.payment.term/%d' % term.id,
            _READ_DATE_JS % expectation,
            login=user.login,
            ready="Boolean(document.querySelector(\"[name='example_preview'] b[style]\"))",
        )

    def test_the_due_date_of_the_preview_reads_in_the_dark_appearance(self):
        self._open_preview('dark', 'contrast >= 4.5')

    def test_the_due_date_of_the_preview_keeps_the_core_colour_in_the_light_appearance(self):
        self._open_preview('light', 'colour === "rgb(112, 74, 102)"')
