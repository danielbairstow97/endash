"""Reference geography: which state (later: place) each postcode belongs to.

build.py   - turn ABS meshblock data into the committed postcode->state tables (run rarely)
lookup.py  - load those tables and resolve a postcode (used by every dataset's rollup)
models.py  - column names and enums shared by both

See docs/geography.md.
"""
