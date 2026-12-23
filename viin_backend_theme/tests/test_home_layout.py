# Part of Viindoo. See LICENSE file for full copyright and licensing details.
from odoo import fields
from odoo.tests import HttpCase, new_test_user, tagged

_HELPERS_JS = """
const wait = async (find) => {
    for (let attempt = 0; attempt < 200; attempt++) {
        const found = find();
        if (found) {
            return found;
        }
        await new Promise((resolve) => setTimeout(resolve, 50));
    }
    throw new Error("timeout waiting for " + find);
};
const check = (condition, message) => {
    if (!condition) {
        throw new Error(message);
    }
};
const rect = (element) => element.getBoundingClientRect();
const visible = (selector) => [...document.querySelectorAll(selector)].filter(
    (element) => element.getClientRects().length
);
/** Space above each section label: header to the apps, the apps to the menu items. */
const sectionGaps = async () => {
    const input = await wait(() => document.querySelector(".o_viin_home_search_input"));
    input.value = "sale";
    input.dispatchEvent(new Event("input", { bubbles: true }));
    const [appsLabel, menuLabel] = await wait(() => {
        const labels = document.querySelectorAll(".o_viin_home_section_label");
        return labels.length === 2 && labels;
    });
    const header = document.querySelector(".o_viin_home_header");
    const grid = document.querySelector(".o_viin_home_grid");
    return [
        rect(appsLabel).top - rect(header).bottom,
        rect(menuLabel).top - rect(grid).bottom,
    ];
};
const checkSectionGaps = async () => {
    const [aboveApps, aboveMenus] = await sectionGaps();
    check(aboveMenus > 0, "the menu items label touches the app tiles");
    check(
        Math.abs(aboveMenus - aboveApps) < 1,
        `the gap above the menu items is ${aboveMenus}px, above the apps ${aboveApps}px`
    );
};
"""


def _script(body):
    run = "(async () => {\n%s\nconsole.log('test successful');\n})()" % body
    return "%s\n%s.catch((error) => console.error(error.message));" % (_HELPERS_JS, run)


# Names as long as those of real apps, several of them taking two lines on a phone tile.
_APP_NAMES = [
    'Calendar', 'To-do', 'Contacts', 'CRM', 'Sales', 'Dashboards', 'Point of Sale', 'Invoicing',
    'Project', 'Website', 'eLearning', 'Email Marketing', 'SMS Marketing', 'Events', 'Surveys',
    'Purchase', 'Inventory', 'Manufacturing', 'Employees', 'Attendances', 'Recruitment',
    'Time Off', 'Fleet', 'Expenses', 'Timesheets', 'Helpdesk', 'Planning', 'Documents',
    'Appraisal', 'Referrals', 'Maintenance',
]


class HomeLayoutCase(HttpCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        action = cls.env['ir.actions.act_window'].create({
            'name': 'Layout Contacts (test)',
            'res_model': 'res.partner',
            'view_mode': 'list',
        })
        action_ref = 'ir.actions.act_window,%d' % action.id
        apps = cls.env['ir.ui.menu'].create([
            {'name': name, 'action': action_ref} for name in _APP_NAMES
        ])
        cls.env['ir.ui.menu'].create(
            {'name': 'Sales Analysis', 'parent_id': apps[0].id, 'action': action_ref}
        )
        cls.user = new_test_user(
            cls.env, login='viin_theme_layout', name='Alexandra Montgomery-Fitzgerald',
            groups='base.group_user',
            viin_color_scheme='light',
        )

    def _run_in_browser(self, body):
        self.browser_js(
            '/odoo', _script(body), ready='odoo.isReady === true', login=self.user.login,
            timeout=90,
        )


@tagged('post_install', '-at_install')
class TestHomeLayoutPhone(HomeLayoutCase):
    browser_size = '375x812'
    touch_enabled = True

    def test_the_first_screen_holds_twenty_four_whole_apps_in_four_columns(self):
        self._run_in_browser("""
            const grid = await wait(() => document.querySelector(".o_viin_home_grid"));
            const columns = getComputedStyle(grid).gridTemplateColumns.split(" ").length;
            check(columns === 4, `${columns} columns`);
            const tiles = [...grid.querySelectorAll(".o_viin_home_app")];
            const whole = tiles.filter((tile) => rect(tile).bottom <= window.innerHeight);
            check(whole.length >= 24, `${whole.length} whole apps on the first screen`);
            const clipped = [...grid.querySelectorAll(".o_viin_home_app_name")].filter(
                (name) => name.scrollHeight > name.clientHeight + 1
                    || name.scrollWidth > name.clientWidth + 1
            );
            check(!clipped.length, `clipped names: ${clipped.map((name) => name.textContent)}`);
        """)

    def test_the_menu_items_are_spaced_like_the_other_sections(self):
        self._run_in_browser("await checkSectionGaps();")

    def test_the_appearance_is_chosen_from_the_user_menu_not_the_top_bar(self):
        self._run_in_browser("""
            await wait(() => document.querySelector(".o_viin_home_grid"));
            check(!visible(".o_viin_appearance_toggle").length, "the top bar keeps the toggle");
            (await wait(() => document.querySelector(".o_mobile_menu_toggle"))).click();
            const compact = await wait(() => visible(
                ".o_user_menu_mobile .o_viin_appearance_option[data-value='compact']"
            )[0]);
            compact.click();
            await wait(() => document.documentElement.dataset.viinDensity === "compact");
        """)


_GREETING_JS = """
// A phone's scrollbar takes no width, unlike the test browser's, and line breaks depend on it.
document.head.append(Object.assign(document.createElement("style"), {
    textContent: "* { scrollbar-width: none !important; }",
}));
const greeting = () => document.querySelector(".o_viin_home_greeting");
const checkApps = () => {
    const whole = [...document.querySelectorAll(".o_viin_home_app")]
        .filter((tile) => rect(tile).bottom <= window.innerHeight);
    check(whole.length >= 24, `${whole.length} apps under ${greeting().textContent}`);
};
const lineCount = () => Math.round(
    rect(greeting()).height / parseFloat(getComputedStyle(greeting()).lineHeight)
);
/** How the name is drawn: on how many lines, at the start of one, and within the greeting. */
const drawnName = (name) => {
    const walker = document.createTreeWalker(greeting(), NodeFilter.SHOW_TEXT);
    for (let node = walker.nextNode(); node; node = walker.nextNode()) {
        const at = node.textContent.indexOf(name);
        if (at >= 0) {
            const range = document.createRange();
            range.setStart(node, at);
            range.setEnd(node, at + name.length);
            const boxes = [...range.getClientRects()];
            return {
                lines: new Set(boxes.map((box) => Math.round(box.top))).size,
                startsLine: Math.abs(boxes[0].left - rect(greeting()).left) < 1,
                fits: boxes.every((box) => box.right <= rect(greeting()).right + 1),
            };
        }
    }
    throw new Error(`${name} is not in the greeting`);
};
/** Run `measure` under the morning, afternoon and evening greetings. */
const underEachGreeting = async (measure) => {
    await wait(() => document.querySelector(".o_viin_home_grid"));
    const input = document.querySelector(".o_viin_home_search_input");
    // Typing and clearing the search renders the header again, at the hour set here.
    const render = async (value) => {
        input.value = value;
        input.dispatchEvent(new Event("input", { bubbles: true }));
        await new Promise((resolve) => setTimeout(resolve, 200));
    };
    const seen = new Set();
    for (const hour of [9, 15, 20]) {
        Date.prototype.getHours = () => hour;
        await render("s");
        await render("");
        seen.add(greeting().textContent);
        measure();
    }
    check(seen.size === 3, `greetings seen: ${[...seen]}`);
};
"""


class HomeGreetingCase(HomeLayoutCase):
    browser_size = '375x812'
    touch_enabled = True

    def _open_as(self, name, lang, body):
        if lang != 'en_US':
            self.env['res.lang']._activate_lang(lang)
        self.user.write({'name': name, 'lang': lang})
        self.env.ref('base.partner_admin').activity_schedule(
            'mail.mail_activity_data_todo',
            date_deadline=fields.Date.context_today(self.user), user_id=self.user.id,
        )
        self._run_in_browser(_GREETING_JS + body)

    def _check_name_is_never_split(self, name, lang):
        self._open_as(name, lang, """
            await underEachGreeting(() => {
                const drawn = drawnName(%r);
                const shown = greeting().textContent;
                check(drawn.lines === 1, `name split over lines: ${shown}`);
                check(drawn.startsLine || lineCount() === 1, `name starts mid-line: ${shown}`);
                check(drawn.fits, `name cut: ${shown}`);
                checkApps();
            });
        """ % name)


@tagged('post_install', '-at_install')
class TestHomeGreetingPhone(HomeGreetingCase):

    def test_a_vietnamese_name_too_wide_for_the_greeting_line_takes_the_next_line_whole(self):
        self._check_name_is_never_split('Nguyễn Thị Hồng Nhung', 'vi_VN')

    def test_the_same_holds_in_english(self):
        self._check_name_is_never_split('Nguyễn Thị Hồng Nhung', 'en_US')

    def test_a_name_that_fits_beside_the_greeting_stays_on_one_line(self):
        self._open_as('Trần Thị Minh Khai', 'vi_VN', """
            await underEachGreeting(() => {
                check(
                    lineCount() === 1,
                    `${lineCount()} lines in ${greeting().clientWidth}px: ${greeting().textContent}`
                );
                checkApps();
            });
        """)

    def test_a_name_longer_than_a_line_stays_within_two_lines(self):
        self._open_as('Công Tằng Tôn Nữ Thị Ngọc Phương Thảo Nguyên Khanh', 'vi_VN', """
            await underEachGreeting(() => {
                check(lineCount() <= 2, `${lineCount()} lines`);
                check(
                    greeting().scrollWidth <= greeting().clientWidth + 1,
                    "the greeting runs off the screen"
                );
                checkApps();
            });
        """)


@tagged('post_install', '-at_install')
class TestHomeLayoutDesktop(HomeLayoutCase):
    browser_size = '1280x800'

    def test_the_menu_items_are_spaced_like_the_other_sections(self):
        self._run_in_browser("await checkSectionGaps();")

    def test_the_appearance_toggle_stays_in_the_top_bar(self):
        self._run_in_browser("""
            await wait(() => visible(".o_viin_appearance_toggle").length);
        """)
