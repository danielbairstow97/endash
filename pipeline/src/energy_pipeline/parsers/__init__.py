"""Parsers: raw source file -> clean, typed table with the dataset's standard schema.

Contract (you define the exact types):
    parse(raw_path, source_config, options) -> clean table for that source only

Resolution per source: source.parser if set, else the dataset's parser.
Parsers never combine sources and never filter by `covers`; the framework does both, so a
parser only has to understand one file. Clean output is cached per source, keyed by
(raw hash, parser name, parser version).
"""
