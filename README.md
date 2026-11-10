# energy-dashboard

Static-first pipeline + embeddable web component for solar/battery/energy statistics by state,
town/city and postcode (Australia). Python pipeline publishes versioned static files; a TypeScript
Lit web component reads them. The two halves only share `contracts/`.

## Quick start

Open in the devcontainer (VS Code → "Reopen in Container"), then:

```bash
just check        # lint + types + unit + contract tests (fast loop)
just serve        # harness pages on http://localhost:8080 (fixture data)
just e2e          # build widget + Playwright against the harness
just --list
```

## Layout

| Path | Purpose | Status |
|---|---|---|
| `.devcontainer/` | Python, Node, GDAL, tippecanoe, pmtiles, Playwright | done (see note) |
| `contracts/` | JSON Schemas for published artifacts | manifest + slice done |
| `fixtures/contract_examples/` | tiny valid + deliberately invalid artifacts | done |
| `pipeline/` | Python package, `edp` CLI | **stubs only** |
| `widget/` | Lit web component, themed via `--ed-*` CSS vars | **skeleton** |
| `harness/` | fake host sites + dev server | done |
| `tests/integration` | contract tests | done |
| `tests/e2e` | Playwright smoke tests | skeleton |
| `datasets/`, `dashboards/`, `geography/` | config; templates only | next |
| `.github/workflows/` | CI | empty (step 6) |

Note: the devcontainer has not been built from this repo yet. Pinned tool versions in
`.devcontainer/Dockerfile` (tippecanoe, pmtiles) are from memory; bump if the first build 404s.
