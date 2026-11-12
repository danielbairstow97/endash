"""Build geography tables from ABS data. You write the logic; see docs/geography.md.

Shape: pure functions over row models (easy to test, no files), plus a thin file wrapper.
The meshblock is the hub: each ABS allocation file maps meshblocks to one structure, so any two
structures can be related by joining on the meshblock code.
"""

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

from energy_pipeline.geography.models import (
    AllocationRow,
    AreaLevel,
    AreaRow,
    AssignmentRow,
    CorrespondenceRow,
    MeshblockRow,
    OverrideRow,
    WeightBasis,
)
import pandas as pd


@dataclass(frozen=True)
class BuildInputs:
    allocations: Mapping[
        AreaLevel, Path
    ]  # AreaLevel -> alloc csv (AllocationRow); needs source_AreaLevel + every target
    meshblock_csv: Path  # MeshblockRow
    overrides_csv: Path  # OverrideRow
    source_AreaLevel: AreaLevel  # "postcode"
    targets: Sequence[AreaLevel]  # e.g. ["state", "lga", "ced"]; must include "state"
    basis: WeightBasis


@dataclass(frozen=True)
class BuildOutputs:
    correspondence_csv: Path  # CorrespondenceRow
    assignment_csv: Path  # AssignmentRow
    areas_csv: Path  # AreaRow


@dataclass(frozen=True)
class NormaliseReport:
    """What a normaliser did, so the caller can log it and gates can check it."""

    allocations_written: int
    rows_skipped_no_area: int  # meshblocks whose area cell was blank
    areas_written: int


def normalise_meshblock_allocation(
    raw_path: Path,
    allocation_csv: Path,
    area_csv: Path,
    area_level: AreaLevel,
    mb_column: str,
    code_column: str,
    name_column: str,
) -> NormaliseReport:
    """One ABS allocation xlsx -> AllocationRow csv (write_csv), sorted by mb_code."""

    df = pd.read_excel(
        raw_path,
        usecols=[mb_column, code_column, name_column],
        dtype={
            mb_column: str,
            code_column: str,
            name_column: str,
        },
    )

    # Allocation lookup
    allocation_df = df[[mb_column, code_column]].rename(
        columns={mb_column: "mb_code", code_column: "area_code"}
    )
    allocation_df.to_csv(allocation_csv, index=False)

    # Code lookup
    area_df = df[[code_column, name_column]].drop_duplicates()
    area_df = area_df.rename(
        columns={code_column: "code", name_column: "name"},
    )
    area_df["level"] = area_level
    area_df.to_csv(area_csv, index=False)

    return NormaliseReport(
        allocations_written=len(allocation_df), rows_skipped_no_area=0, areas_written=len(area_df)
    )


def normalise_counts(raw_path: Path, out_csv: Path) -> None:
    """ABS 2021 Census mesh block counts xlsx -> MeshblockCountRow csv.

    One third-party write-up says the national data is split across 12 worksheets (one per state/territory
    group) with the header on row 7: verify, then combine them. Treat these as approximate: ABS randomly
    adjusts small counts.
    """
    raise NotImplementedError


def compute_correspondence(
    source: Iterable[AllocationRow],
    target: Iterable[AllocationRow],
    meshblocks: Iterable[MeshblockRow],
    *,
    source_type: AreaLevel,
    target_type: AreaLevel,
    basis: WeightBasis,
) -> list[CorrespondenceRow]:
    """How each source area (postcode) divides across a target AreaLevel, via shared meshblocks.

      1. Meshblocks not in `source` are ignored (no postcode => cannot appear in postcode data).
      2. A source meshblock missing from `target` goes to target_code UNALLOCATED.
      3. Every source meshblock needs a counts row (raise ValueError otherwise), and a meshblock appearing
         twice in one allocation file is an error (ValueError).
      4. Group by (source_code, target_code): meshblocks, dwellings and population in the overlap.
      5. weight = overlap's share of the source total, by `basis`. If that total is 0, fall back to
         population, then to meshblock count, so a postcode never divides by zero.
    Returns rows sorted by (source_code, target_code). `counts` may be large (~368k meshblocks): fine to
    consume once, or do the join/group in DuckDB and return the same rows.
    """
    raise NotImplementedError


def derive_areas(area_type: str, allocation: Iterable[AllocationRow]) -> list[AreaRow]:
    """Distinct (code, name) pairs of one allocation file, sorted by code. A code with two different names
    is an error (ValueError)."""
    raise NotImplementedError


# def build_correspondence(inputs: BuildInputs, outputs: BuildOutputs) -> None:
#     """File wrapper: read -> compute -> write. Keep it thin; the logic lives in the functions above.

#     Reads whole CSVs into memory (~368k count rows is fine). Swap in DuckDB later without changing signatures.
#     """
#     if "state" not in inputs.targets:
#         raise ValueError("targets must include 'state' (primary state assignment needs it)")
#     meshblocks = read_csv(inputs.meshblock_csv, MeshblockRow)
#     source = read_csv(inputs.allocations[inputs.source_AreaLevel], AllocationRow)
#     rows: list[CorrespondenceRow] = []
#     areas = derive_areas(inputs.source_AreaLevel, source)
#     for target_AreaLevel in inputs.targets:
#         target = read_csv(inputs.allocations[target_AreaLevel], AllocationRow)
#         rows += compute_correspondence(
#             source,
#             target,
#             meshblocks,
#             source_type=inputs.source_AreaLevel,
#             target_type=target_AreaLevel,
#             basis=inputs.basis,
#         )
#         areas += derive_areas(target_AreaLevel, target)
#     rows.sort(key=lambda r: (r.source_type, r.source_code, r.target_type, r.target_code))
#     write_csv(outputs.correspondence_csv, rows, CorrespondenceRow)
#     write_csv(outputs.assignment_csv, assignments, AssignmentRow)
#     write_csv(outputs.areas_csv, areas, AreaRow)
