# Part of Viindoo. See LICENSE file for full copyright and licensing details.
from odoo.tests import HttpCase, new_test_user, tagged

# The inline colour core writes on the welcome note it creates for every new user, in the two forms a
# stored note can hold it.
TITLE_COLOURS = ('#374151', 'rgb(55, 65, 81)')

_READ_NOTE_JS = """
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
const read = (selector) => {
    const element = document.querySelector(selector);
    const colour = getComputedStyle(element).color;
    const [light, dark] = [luminance(colour), luminance(backgroundOf(element))].sort().reverse();
    return { colour, contrast: (light + 0.05) / (dark + 0.05) };
};
const titles = [".viin_title_hex", ".viin_title_rgb"].map(read);
const highlighted = read(".viin_highlighted");
if (%s) {
    console.log("test successful");
} else {
    console.error("the note shows " + JSON.stringify({ titles, highlighted }));
}
"""


@tagged('post_install', '-at_install')
class TestTodoWelcomeNote(HttpCase):

    def _open_note(self, scheme, expectation):
        user = new_test_user(
            self.env, login='viin_note_%s' % scheme, groups='project.group_project_user',
            viin_color_scheme=scheme,
        )
        spans = ''.join(
            '<h1><span class="%s" style="font-size: 36px; color: %s">Welcome</span></h1>' % pair
            for pair in zip(('viin_title_hex', 'viin_title_rgb'), TITLE_COLOURS)
        )
        task = self.env['project.task'].create({
            'name': 'Welcome note',
            'user_ids': user.ids,
            'description': spans + (
                '<p><span class="viin_highlighted" style="color: #374151; background-color: #FFFFFF">'
                'Highlight</span></p>'
            ),
        })
        self.browser_js(
            '/odoo/project.task/%d' % task.id,
            _READ_NOTE_JS % expectation,
            login=user.login,
            ready="Boolean(document.querySelector('.o_field_html .viin_highlighted'))",
        )

    def test_the_welcome_title_reads_in_the_dark_appearance(self):
        # A text with a background of its own keeps its colour: a light one on white would vanish.
        self._open_note('dark', (
            'titles.every((title) => title.contrast >= 4.5)'
            ' && highlighted.colour === "rgb(55, 65, 81)" && highlighted.contrast >= 4.5'
        ))

    def test_the_welcome_title_keeps_its_colour_in_the_light_appearance(self):
        self._open_note('light', 'titles.every((title) => title.colour === "rgb(55, 65, 81)")')
