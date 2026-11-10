# geography/

Build config for boundaries and the postcode → place → state hierarchy.
Nothing here yet; this is the next step. Files to add:

- `sources.yaml`: boundary source references (ABS POA, state boundaries, town/city layer) and download URLs
- `hierarchy.yaml`: levels, and the rule for postcodes that straddle places (largest overlap vs population-weighted)
- `overrides.csv`: hand-maintained fixes and display names
- `vintages.yaml`: which boundary edition applies to which period

See `docs/decisions.md` for the open decision on the town/city source of truth.
