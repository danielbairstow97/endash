import { css } from "lit";

/**
 * Public theming surface. Hosts override these CSS custom properties on the element
 * (custom properties inherit through Shadow DOM). Treat the names as a stable API.
 * Defaults inherit from the host where possible so it blends in with zero config.
 */
export const baseTokens = css`
  :host {
    --ed-font: inherit;
    --ed-text: inherit;
    --ed-bg: transparent;
    --ed-accent: #0b7285;
    --ed-radius: 6px;
  }
`;
