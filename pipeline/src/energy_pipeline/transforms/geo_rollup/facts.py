"""Roll facts from one geography level up to another, using the correspondence table."""

from collections.abc import Iterable

from energy_pipeline.core.facts import FactRow
from energy_pipeline.geography.models import CorrespondenceRow


def rollup_facts(
    facts: Iterable[FactRow],
    correspondence: Iterable[CorrespondenceRow],
    *,
    additive_metrics: frozenset[str],
    source_type: str,
    target_type: str,
) -> list[FactRow]:
    """Apportion source-level facts to target areas: value * weight, summed per (target, period, metric).

    - Only facts with geo_type == source_type. A metric not in `additive_metrics` raises ValueError:
      rates must be recomputed from their summed numerator and denominator, never apportioned.
    - A source area WITH correspondence rows for target_type contributes value*weight to each target
      (including the UNALLOCATED row, if any).
    - A source area with NO correspondence rows (e.g. a postcode ABS has no area for) contributes its whole
      value to target_code UNALLOCATED. Nothing is ever dropped, so totals are conserved exactly.
    - UNALLOCATED facts are RETURNED (so reconcile can prove conservation); the publisher skips them.
    - Output geo_type = target_type, sorted by (geo_code, period, metric).
    """
    raise NotImplementedError