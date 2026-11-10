# contracts/

JSON Schemas for every artifact the pipeline publishes and the widget reads.
**This folder is the only coupling between `pipeline/` and `widget/`.**

| Schema                  | Artifact                                                        | Status   |
| ----------------------- | --------------------------------------------------------------- | -------- |
| `manifest.schema.json`  | `published/manifest.json`                                       | v1       |
| `slice.schema.json`     | `…/data/<dataset>/<geo_type>/<geo_code>.json`                   | v1       |
| `matrix.schema.json`    | all geographies × periods for one metric (choropleth/timelapse) | **TODO** |
| `hierarchy.schema.json` | postcode → place → state, with allocation weights               | **TODO** |
| `search.schema.json`    | geography picker index                                          | **TODO** |
| `registry.schema.json`  | compiled dashboard definitions                                  | **TODO** |

## Rules

- Schemas are strict (`additionalProperties: false`) on the producer side so typos fail loudly.
  The **widget must be tolerant**: ignore unknown fields.
- Adding an optional field = edit schema, keep `schema_version`.
  Removing/renaming a field or changing meaning = bump `schema_version` and publish under a new `$id` (`/v2/`).
- What JSON Schema can't express (equal array lengths, sorted periods, manifest ↔ slice consistency)
  lives in code: see `tests/integration/test_contracts.py`.
- Examples live in `fixtures/contract_examples/`; `just contracts-test` checks them against the schemas.
- `just contracts-types` generates TypeScript types for the widget from these files.
