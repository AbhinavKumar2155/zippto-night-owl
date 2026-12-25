# Night Owl design handoff

The overview adapts the chart and grid approach documented in the [Carbon design resources](https://www.carbondesignsystem.com/getting-started/designing/design-resources). The defining layout decision is to give contribution per order the first, largest tile. Users can see whether it clears break-even and compare it with the opposite shift under the same filters. The weekly chart initially shows the same measure. The location table ranks stores or cities by that measure.

Import `desktop.svg` and `mobile.svg` into a Figma Design canvas. Each is a vector rendition of the default night view, with text, bars and panels drawn as individual elements. These are editable design references. Use the live dashboard to exercise filtering, chart selections and exports.

The Web layout uses a navy primary surface, pale neutral data tiles, jade controls and signed rupee amounts with a written break-even label. The Streamlit app uses the same theme colors. Regenerate the design references with `node tests/design_export.cjs` using the Playwright environment described in the project README.
