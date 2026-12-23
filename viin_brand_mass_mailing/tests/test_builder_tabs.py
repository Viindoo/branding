# Part of Viindoo. See LICENSE file for full copyright and licensing details.
#
# The email builder opens inside a tab of the mailing form, so the brand rules of the form's tabs
# share the page with the tabs of the builder's sidebar.
from odoo.tests import HttpCase, new_test_user, tagged

BRAND_TAB_COLOUR = {'light': 'rgb(127, 66, 130)', 'dark': 'rgb(0, 187, 206)'}

_READ_TABS_JS = """
const channels = (colour) => colour.match(/[\\d.]+/g).slice(0, 3).map(Number);
const luminance = (colour) => {
    const [r, g, b] = channels(colour).map((channel) => {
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
const resolved = (value) => {
    const probe = document.body.appendChild(document.createElement("span"));
    probe.style.color = value;
    const colour = getComputedStyle(probe).color;
    probe.remove();
    return colour;
};
const sidebarTabs = [...document.querySelectorAll(".o-snippets-menu .o-snippets-tabs .nav-link")];
const tabs = sidebarTabs.map((tab) => {
    const style = getComputedStyle(tab);
    const declared = tab.classList.contains("active")
        ? "--nav-underline-link-active-color"
        : "--nav-link-color";
    const [light, dark] = [luminance(style.color), luminance(backgroundOf(tab))]
        .sort((a, b) => b - a);
    return {
        name: tab.dataset.name,
        colour: style.color,
        builderColour: resolved(style.getPropertyValue(declared)),
        contrast: (light + 0.05) / (dark + 0.05),
    };
});
const formTab = getComputedStyle(
    document.querySelector(".o_notebook > .o_notebook_headers .nav-link.active")
).color;
if (
    tabs.length > 0 &&
    tabs.every((tab) => tab.colour === tab.builderColour && tab.contrast >= 4.5) &&
    formTab === "%s"
) {
    console.log("test successful");
} else {
    console.error("the tabs show " + JSON.stringify({ tabs, formTab }));
}
"""


@tagged("post_install", "-at_install")
class TestMailingBuilderTabs(HttpCase):

    def _check_tabs(self, scheme):
        user = new_test_user(
            self.env, login="viin_mailer_%s" % scheme,
            groups="mass_mailing.group_mass_mailing_user", viin_color_scheme=scheme,
        )
        body = (
            '<div data-name="Mailing" class="o_layout oe_unremovable oe_unmovable o_empty_theme">'
            '<div class="container o_mail_wrapper o_mail_regular oe_unremovable"><div class="row">'
            '<div class="col o_mail_no_options o_mail_wrapper_td bg-white oe_structure o_editable">'
            '<p>Hello</p></div></div></div></div>'
        )
        mailing = self.env["mailing.mailing"].create({
            "subject": "Sidebar tabs", "body_arch": body, "body_html": body,
        })
        self.browser_js(
            "/odoo/mailing.mailing/%d" % mailing.id,
            _READ_TABS_JS % BRAND_TAB_COLOUR[scheme],
            login=user.login,
            ready="Boolean(document.querySelector('.o-snippets-menu #theme-tab'))",
            timeout=120,
        )

    def test_the_builder_tabs_read_in_the_builder_colour_in_the_light_appearance(self):
        self._check_tabs("light")

    def test_the_builder_tabs_read_in_the_builder_colour_in_the_dark_appearance(self):
        self._check_tabs("dark")
