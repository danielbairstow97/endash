# contract_examples

Hand-written, tiny, obviously fake artifacts that conform to `contracts/`.

- `published/` mirrors the real published layout and is what the harness/e2e serve until the pipeline can generate its own.
- `invalid/` holds files that must be **rejected**, to prove the gates actually gate:
  - `slice_bad_flag.json` fails the JSON Schema.
  - `slice_unequal_lengths.json` passes the schema but fails the cross-field checks.
