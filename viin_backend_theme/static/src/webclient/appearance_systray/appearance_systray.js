// The appearance controls: the color-scheme choice (Light / Dark / Device) and the density choice
// (Comfortable / Compact), delegating every change to the ViinThemePlugin, the single applier and
// persister. A wide screen offers them in a top bar dropdown, a phone at the end of the user menu,
// its top bar having no room for them. Each choice is a role=menuitemradio with aria-checked.

import { Component, t, usePlugin, useProps } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { _t } from "@web/core/l10n/translation";
import { Dropdown } from "@web/core/dropdown/dropdown";
import { DropdownItem } from "@web/core/dropdown/dropdown_item";
import { useService } from "@web/core/utils/hooks";
import { ViinThemePlugin } from "../viin_theme_plugin";

export class ViinAppearanceChoices extends Component {
    static template = "viin_backend_theme.ViinAppearanceChoices";
    static components = { DropdownItem };
    props = useProps({
        itemClass: t.string().optional(""),
    });
    viinTheme = usePlugin(ViinThemePlugin);

    setup() {
        this.schemes = [
            { value: "light", label: _t("Light"), icon: "light_mode" },
            { value: "dark", label: _t("Dark"), icon: "dark_mode" },
            { value: "auto", label: _t("Device"), icon: "desktop_windows" },
        ];
        this.densities = [
            { value: "comfortable", label: _t("Comfortable"), icon: "menu" },
            { value: "compact", label: _t("Compact"), icon: "view_list" },
        ];
    }

    optionClass(isActive) {
        // Core paints its own checkmark on an active item unless it opts out.
        const classes = `o_viin_appearance_option dropdown-item_active_noarrow ${this.props.itemClass}`;
        return isActive ? `${classes} active` : classes;
    }

    setScheme(value) {
        this.viinTheme.setScheme(value);
    }

    setDensity(value) {
        this.viinTheme.setDensity(value);
    }
}

export class ViinAppearanceSystray extends Component {
    static template = "viin_backend_theme.ViinAppearanceSystray";
    static components = { Dropdown, ViinAppearanceChoices };
    props = useProps({});
}

export class ViinAppearanceUserMenu extends Component {
    static template = "viin_backend_theme.ViinAppearanceUserMenu";
    static components = { ViinAppearanceChoices };
    props = useProps({});
}

// systrayItems = registry.getEntries() (sequence ascending) then .reverse() (navbar.js), so a higher
// sequence renders further left. 30 places the appearance toggle left of the mail messaging (25) and
// activity (20) menus and right of a call menu (100); SwitchCompanyMenu (1) and the user menu (0)
// stay rightmost.
registry
    .category("systray")
    .add("viin_backend_theme.appearance", { Component: ViinAppearanceSystray }, { sequence: 30 });

// Below the last core entry (log out, 70), on a phone only.
registry
    .category("user_menuitems")
    .add("viin_backend_theme.appearance_separator", () => {
        const ui = useService("ui");
        return { type: "separator", hide: !ui.isSmall, sequence: 80 };
    })
    .add("viin_backend_theme.appearance", () => {
        const ui = useService("ui");
        return {
            type: "component",
            contentComponent: ViinAppearanceUserMenu,
            hide: !ui.isSmall,
            sequence: 85,
        };
    });
