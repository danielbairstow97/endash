"""Resolve a postcode to a state. Used by dataset rollups and by the pipeline's quality gates."""

from dataclasses import dataclass
from pathlib import Path
from typing import Self

from energy_pipeline.geography.models import AssignMethod


@dataclass(frozen=True)
class Resolution:
    state: str  # a code from states.csv, or models.UNALLOCATED_STATE
    method: AssignMethod
    has_boundary: bool  # False => cannot be drawn on a map (no POA polygon)


class PostcodeStateLookup:
    """Loads generated/postcode_state.csv plus postcode_ranges.csv.

    resolve() order (hierarchy.yaml `precedence`): table row (override or largest_population)
    -> range fallback (has_boundary=False) -> UNALLOCATED. Postcodes are 4-char strings.
    """

    def __init__(self, assignment_csv: Path, ranges_csv: Path) -> None:
        self._assignment_csv = assignment_csv
        self._ranges_csv = ranges_csv

    @classmethod
    def load(cls, assignment_csv: Path, ranges_csv: Path) -> Self:
        raise NotImplementedError

    def resolve(self, postcode: str) -> Resolution:
        raise NotImplementedError
