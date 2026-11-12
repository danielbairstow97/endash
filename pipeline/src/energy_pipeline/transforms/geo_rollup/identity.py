"""An independent oracle for rollups: totals computed DIRECTLY from meshblocks, with plain dicts.

The identity: if you give every postcode a metric equal to its total dwellings and roll that up with
basis=dwellings, each target area's total must equal the direct sum of dwellings of its meshblocks that
have a postcode. That holds exactly, so any mismatch is a bug in the join, the weights or the rollup.
This module deliberately shares no code with the implementation it checks.
"""

from collections import defaultdict
from collections.abc import Iterable
from typing import Literal

from energy_pipeline.core.rows import UNALLOCATED_CODE
from energy_pipeline.geography.models import AllocationRow, MeshblockCountRow

Field = Literal["dwellings", "population"]


def _by_mb(counts: Iterable[MeshblockCountRow], field: Field) -> dict[str, int]:
    return {c.mb_code: (c.dwellings if field == "dwellings" else c.population) for c in counts}


def _count(by_mb: dict[str, int], mb_code: str) -> int:
    try:
        return by_mb[mb_code]
    except KeyError:
        raise ValueError(f"no counts for meshblock {mb_code}") from None


def source_totals(
    source: Iterable[AllocationRow], counts: Iterable[MeshblockCountRow], field: Field = "dwellings"
) -> dict[str, int]:
    """Total per source area (e.g. dwellings per postcode): the metric to feed into a rollup."""
    by_mb = _by_mb(counts, field)
    totals: dict[str, int] = defaultdict(int)
    for row in source:
        totals[row.area_code] += _count(by_mb, row.mb_code)
    return dict(totals)


def direct_target_totals(
    source: Iterable[AllocationRow],
    target: Iterable[AllocationRow],
    counts: Iterable[MeshblockCountRow],
    field: Field = "dwellings",
) -> dict[str, int]:
    """Total per target area over meshblocks that HAVE a source area. No target => UNALLOCATED."""
    by_mb = _by_mb(counts, field)
    target_of = {row.mb_code: row.area_code for row in target}
    totals: dict[str, int] = defaultdict(int)
    for row in source:
        totals[target_of.get(row.mb_code, UNALLOCATED_CODE)] += _count(by_mb, row.mb_code)
    return dict(totals)
