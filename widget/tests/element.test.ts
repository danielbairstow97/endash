import { describe, expect, it } from "vitest";
import "../src/index";

describe("<energy-dashboard>", () => {
  it("registers and reflects attributes", async () => {
    const el = document.createElement("energy-dashboard") as HTMLElement & {
      updateComplete: Promise<boolean>;
    };
    el.setAttribute("dataset", "solar");
    el.setAttribute("geo", "postcode:4000");
    document.body.appendChild(el);
    await el.updateComplete;
    expect(el.shadowRoot?.textContent).toContain("solar");
    expect(el.shadowRoot?.textContent).toContain("postcode:4000");
  });
});
