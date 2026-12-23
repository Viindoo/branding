import { describe, expect, test } from "@odoo/hoot";
import { animationFrame } from "@odoo/hoot-mock";
import { Component, providePlugins, proxy, xml } from "@odoo/owl";
import * as spreadsheet from "@odoo/o-spreadsheet";
import { useSubEnv } from "@web/owl2/utils";
import { mountWithCleanup, preloadBundle } from "@web/../tests/web_test_helpers";
import { createBasicChart } from "@spreadsheet/../tests/helpers/commands";
import { defineSpreadsheetModels } from "@spreadsheet/../tests/helpers/data";
import { createModelWithDataSource } from "@spreadsheet/../tests/helpers/model";
import { mountSpreadsheet } from "@spreadsheet/../tests/helpers/ui";

const { registries, stores, owlPlugins } = spreadsheet;

defineSpreadsheetModels();
preloadBundle("web.chartjs_lib");
describe.current.tags("desktop");

/** The opacity of the corner of a canvas, which only a background paints. */
const cornerOpacity = (canvas) => canvas.getContext("2d").getImageData(1, 1, 1, 1).data[3];

/** The corner of a chart another screen draws with the same Chart.js library. */
function otherChartCornerOpacity() {
    const canvas = document.createElement("canvas");
    canvas.width = 100;
    canvas.height = 100;
    const chart = new globalThis.Chart(canvas, {
        type: "bar",
        data: { labels: ["a"], datasets: [{ data: [1] }] },
        options: { animation: false, responsive: false, devicePixelRatio: 1 },
    });
    const opacity = cornerOpacity(canvas);
    chart.destroy();
    return opacity;
}

/** A chart shown with no spreadsheet around it, as the dashboard shows it on a phone. */
async function mountChartOutsideSpreadsheet() {
    const { model } = await createModelWithDataSource();
    createBasicChart(model, "chart");
    const sheetId = model.getters.getActiveSheetId();
    const [figure] = model.getters.getFigures(sheetId);
    const screen = proxy({ showsChart: true });

    class ChartScreen extends Component {
        static template = xml`
            <div class="o-spreadsheet" style="width: 300px; height: 200px">
                <t t-if="this.screen.showsChart" t-component="this.Figure" figureUI="this.figure"/>
            </div>`;

        setup() {
            this.screen = screen;
            this.figure = { ...figure, width: 300, height: 200 };
            this.Figure = registries.figureRegistry.get("chart").Component;
            stores.useStoreProvider().inject(stores.ModelStore, model);
            providePlugins([owlPlugins.PopoverContainerPlugin], {
                getPopoverContainerRect: () => ({ top: 0, left: 0, width: 300, height: 200 }),
            });
            useSubEnv({
                model,
                isDashboard: () => false,
                openSidePanel: () => {},
                isMobile: () => true,
            });
        }
    }

    await mountWithCleanup(ChartScreen);
    await animationFrame();
    return {
        async showChart(shown) {
            screen.showsChart = shown;
            await animationFrame();
            await animationFrame();
        },
        chartCanvas: () => document.querySelector(".o-figure-canvas"),
    };
}

test("a chart drawn after the last spreadsheet chart left the screen has no background", async () => {
    const screen = await mountChartOutsideSpreadsheet();
    expect(cornerOpacity(screen.chartCanvas())).toBe(255);

    await screen.showChart(false);

    expect(otherChartCornerOpacity()).toBe(0);
});

test("a spreadsheet chart shown again is drawn with its background", async () => {
    const screen = await mountChartOutsideSpreadsheet();
    await screen.showChart(false);

    await screen.showChart(true);

    expect(cornerOpacity(screen.chartCanvas())).toBe(255);
});

test("an open spreadsheet keeps its chart extensions when its last chart is deleted", async () => {
    const { model } = await createModelWithDataSource();
    createBasicChart(model, "chart");
    await mountSpreadsheet(model);
    await animationFrame();
    const sheetId = model.getters.getActiveSheetId();
    const [figure] = model.getters.getFigures(sheetId);

    model.dispatch("DELETE_FIGURE", { sheetId, figureId: figure.id });
    await animationFrame();

    // the side panel previews charts with these extensions while no chart is left in the grid
    expect(otherChartCornerOpacity()).toBe(255);
});
