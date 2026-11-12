"""Row models for every geography table. One class per CSV; the field order IS the column order.

How they fit together:

    ABS raw file ──load_abs_meshblocks──▶ MeshblockRow      (normalised meshblock CSV)
    MeshblockRow ──compute_weights──────▶ WeightRow         (generated/postcode_state_weights.csv)
    WeightRow + OverrideRow + StateRow
                 ──assign_states────────▶ AssignmentRow     (generated/postcode_state.csv)
    AssignmentRow + RangeRow
                 ──PostcodeStateLookup──▶ Resolution        (in memory, per postcode)

CSV I/O goes through energy_pipeline.core.csvio, which reads/writes these models, so a column
rename here is a single change and a mismatched file fails with a file:line error.
"""

from enum import StrEnum
import re
from typing import Annotated, Self

from energy_pipeline.core.rows import AreaCode, Count, Share
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

# Constrained types. These are what catch Excel-mangled files: a postcode that lost its
# leading zero ("872") fails the pattern instead of silently becoming a different postcode.
MbCode = Annotated[str, StringConstraints(pattern=r"^\d{11}$")]
SA1Code = Annotated[str, StringConstraints(pattern=r"^\d{11}$")]
SA2Code = Annotated[str, StringConstraints(pattern=r"^\d{9}$")]
SA3Code = Annotated[str, StringConstraints(pattern=r"^\d{5}$")]
SA4Code = Annotated[str, StringConstraints(pattern=r"^\d{3}$")]
GCCSACode = Annotated[str, StringConstraints(pattern=r"^\d{1}[A-Z]{4}$")]
StateCode = int
Postcode = Annotated[str, StringConstraints(pattern=r"^\d{4}$")]

UNALLOCATED_STATE = "UNALLOCATED"  # a Resolution value only; never written to a table


class AreaLevel(StrEnum):
    # Core meshblock levels
    MESHBLOCK = "mb"
    SA2 = "sa2"
    SA3 = "sa3"
    SA4 = "sa4"
    GCCSA = "gccsa"
    STATE = "state"

    # Additional
    POSTCODE = "postcode"
    LGA = "lga"


class WeightBasis(StrEnum):
    """What a postcode is split by."""

    DWELLINGS = "dwellings"
    POPULATIONN = "population"
    RESIDENTAIL_AREA = "residential_area"


class AssignMethod(StrEnum):
    OVERRIDE = "override"  # forced by geography/overrides.csv
    LARGEST_POPULATION = "largest_share"  # computed from correspondance table
    RANGE_FALLBACK = "range_fallback"  # resolved at lookup time from postcode_ranges.csv
    UNALLOCATED = "unallocated"  # nothing matched; kept for reconciliation, never published


class Row(BaseModel):
    """Base for all CSV row models: immutable, and unknown columns are an error."""

    model_config = ConfigDict(frozen=True, extra="forbid")


class MeshblockCategory(StrEnum):
    """
    MeshblockCategory for dominant land use.
    """

    # Taken from https://www.abs.gov.au/statistics/standards/australian-statistical-geography-standard-asgs/edition-4-july-2026-june-2031/main-structure-and-greater-capital-city-statistical-areas/mesh-blocks
    RESIDENTIAL = "Residential"
    COMMERCIAL = "Commercial"
    INDUSTRIAL = "Industrial"
    PARKLAND = "Parkland"
    EDUCATION = "Education"
    MEDICAL = "Hospital/Medical"
    TRANSPORT = "Transport"
    PRIMARY_PRODUCTION = "Primary Production"
    WATER = "Water"
    OTHER = "Other"


class MeshblockRow(Row):
    """Normalised meshblock input. load_abs_meshblocks must produce exactly this.

    poa_code is a real 4-digit postcode. If the ABS file contains special non-postcode area codes,
    the loader must drop (and count) them; this model rejects them on purpose.
    """

    mb_code: str
    category: MeshblockCategory
    area_sqkm: int
    dwellings: Count
    population: Count


class AllocationRow(Row):
    mb_code: MbCode
    area_code: AreaCode


class AreaRow(Row):
    area_code: AreaCode
    level: AreaLevel
    name: str


class CorrespondenceRow(Row):
    """How one source area (a postcode) divides across areas of a target level.

    meshblocks/dwellings/population are the totals for the OVERLAP (source ∩ target).
    weight is the overlap's share of the source: for a given (source, target_type) all weights,
    including the UNALLOCATED row if present, sum to 1. Sorted by source_type, source_code,
    target_type, target_code (plain string order).
    """

    source_type: AreaLevel
    source_code: AreaCode
    target_type: AreaLevel
    target_code: AreaCode
    meshblocks: Count
    dwellings: Count
    population: Count
    weight: Share

    @model_validator(mode="after")
    def _postcodes_are_four_digits(self) -> Self:
        if self.source_type == "postcode" and not re.fullmatch(r"\d{4}", self.source_code):
            raise ValueError(f"postcode must be 4 digits, got {self.source_code!r}")
        return self


class OverrideRow(Row):
    """geography/overrides.csv. A reason is mandatory so overrides stay reviewable."""

    postcode: Postcode
    state: StateCode
    reason: str = Field(min_length=1)


class AssignmentRow(Row):
    """One row per postcode. Sorted by postcode. Booleans are written as true/false."""

    postcode: Postcode
    state: StateCode
    method: AssignMethod
    has_boundary: bool
    top_weight: Share
    note: str = ""


class RangeRow(Row):
    """geography/postcode_ranges.csv: inclusive range of postcodes that belong to a state."""

    start: Postcode
    end: Postcode
    state: StateCode
    note: str = ""

    @model_validator(mode="after")
    def _ordered(self) -> Self:
        if self.start > self.end:  # same-length digit strings compare correctly
            raise ValueError(f"range start {self.start} is after end {self.end}")
        return self
