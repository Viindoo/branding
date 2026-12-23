import * as spreadsheet from "@odoo/o-spreadsheet";
import { patch } from "@web/core/utils/patch";
import { onMounted, onWillUnmount } from "@odoo/owl";

// The dashboard shows spreadsheet charts on a phone with no spreadsheet around them. The Chart.js
// extensions they register are shared by every chart of the page, and the one that paints a
// background would stay on the charts of the next screens. They are released when the last chart
// leaves, as a spreadsheet does when it closes; an open spreadsheet draws with them and releases
// them itself.
const { chartJsExtensionRegistry } = spreadsheet.registries;
let openSpreadsheets = 0;
let shownCharts = 0;

patch(spreadsheet.Spreadsheet.prototype, {
    setup() {
        super.setup(...arguments);
        onMounted(() => openSpreadsheets++);
        onWillUnmount(() => openSpreadsheets--);
    },
});

patch(spreadsheet.components.ChartJsComponent.prototype, {
    setup() {
        super.setup(...arguments);
        onMounted(() => shownCharts++);
    },
    unmount() {
        super.unmount();
        shownCharts--;
        if (!shownCharts && !openSpreadsheets && globalThis.Chart) {
            for (const extension of chartJsExtensionRegistry.getAll()) {
                extension.unregister(globalThis.Chart);
            }
        }
    },
});
