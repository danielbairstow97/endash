# Published-data contract

```
published/
├── manifest.json                       mutable pointer, short cache TTL
└── v2026-10-13/                        immutable, long cache TTL
    ├── registry/                       (contract TODO)
    ├── geo/                            boundaries + hierarchy + search (contracts TODO)
    └── data/<dataset>/<geo_type>/<geo_code>.json     slice.schema.json
```

- Widget flow: fetch `manifest.json` → resolve `base_path` against the manifest URL →
  fill the dataset's `paths.slice` template → fetch slice.
- Publish flow: write `vYYYY-MM-DD/`, validate it, **then** replace `manifest.json`.
  Readers never see a half-written version.
- Rollups: only metrics with `additive: true` may be summed up the hierarchy;
  rates must be recomputed from their numerator and denominator.
- Missing data is `null`, never `0`. Suppressed values are `null` with a `"suppressed"` flag.
- Codes are strings (`"0800"` keeps its leading zero).
