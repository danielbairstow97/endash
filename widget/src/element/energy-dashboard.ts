import { LitElement, css, html } from "lit";
import { baseTokens } from "../theme/tokens";

/**
 * <energy-dashboard src="…/manifest.json" dataset="solar" geo="postcode:4000" view="chart">
 *
 * Skeleton: reflects its attributes only. TODO (your logic):
 *   - data/: load manifest, check schema_version, fetch slices via manifest URL templates
 *   - views/: chart, choropleth, timelapse, table
 *   - components/: geography picker, legend, "data as of", attribution footer
 */
export class EnergyDashboard extends LitElement {
  static properties = {
    src: { type: String },
    // property is datasetId because HTMLElement already has a `dataset` (data-* attributes) property
    datasetId: { type: String, attribute: "dataset" },
    geo: { type: String }, // "<geo_type>:<geo_code>", e.g. "postcode:4000"
    view: { type: String }, // "chart" | "map" | "timelapse" | "table"
  };

  declare src: string;
  declare datasetId: string;
  declare geo: string;
  declare view: string;

  constructor() {
    super();
    this.src = "";
    this.datasetId = "";
    this.geo = "";
    this.view = "chart";
  }

  static styles = [
    baseTokens,
    css`
      :host {
        display: block;
      }
      .root {
        background: var(--ed-bg);
        color: var(--ed-text);
        font-family: var(--ed-font);
        border-radius: var(--ed-radius);
        padding: 1rem;
      }
    `,
  ];

  render() {
    return html`<div class="root" part="root">
      <strong>energy-dashboard</strong>
      <p>dataset=${this.datasetId} geo=${this.geo} view=${this.view}</p>
    </div>`;
  }
}

if (!customElements.get("energy-dashboard")) {
  customElements.define("energy-dashboard", EnergyDashboard);
}
