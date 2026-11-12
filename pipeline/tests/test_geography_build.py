"""Executable spec for geography/build.py, using hand-worked answers in fixtures/geography/.

Each test is xfail(strict) while the function raises NotImplementedError. When you implement it, the test
starts passing, strict xfail then FAILS the run: that is your cue to delete the marker from that test.
"""

from pathlib import Path

import pytest

from energy_pipeline.core.csvio import read_csv
from energy_pipeline.core.rows import UNALLOCATED_CODE
from energy_pipeline.geography.build import (
    BuildInputs,
    BuildOutputs,
    assign_states,
    build_correspondence,
    compute_correspondence,
)
from energy_pipeline.geography.models import (
    AllocationRow,
    AreaRow,
    AssignmentRow,
    CorrespondenceRow,
    MeshblockCountRow,
    OverrideRow,
    StateRow,
    WeightBasis,
)

ROOT = Path(__file__).resolve().parents[2]
FIX = ROOT / "fixtures" / "geography"
todo = pytest.mark.xfail(raises=NotImplementedError, strict=True, reason="not implemented yet")
TARGETS = ["state", "lga", "ced"]


def alloc(level: str) -> list[AllocationRow]:
    return read_csv(FIX / f"alloc_{level}.csv", AllocationRow)


def counts() -> list[MeshblockCountRow]:
    return read_csv(FIX / "counts.csv", MeshblockCountRow)


def states() -> list[StateRow]:
    return read_csv(ROOT / "geography" / "states.csv", StateRow)


def correspondence(target: str, basis: WeightBasis = WeightBasis.DWELLINGS) -> list[CorrespondenceRow]:
    return compute_correspondence(
        alloc("postcode"), alloc(target), counts(), source_type="postcode", target_type=target, basis=basis
    )


def expected(target: str) -> list[CorrespondenceRow]:
    rows = read_csv(FIX / "expected_correspondence.csv", CorrespondenceRow)
    return [r for r in rows if r.target_type == target]


def weight(rows: list[CorrespondenceRow], postcode: str, target_code: str) -> float:
    return next(r.weight for r in rows if r.source_code == postcode and r.target_code == target_code)


# ---- compute_correspondence -------------------------------------------------------------------


@todo
@pytest.mark.parametrize("target", TARGETS)
def test_correspondence_matches_hand_worked_answer(target: str) -> None:
    got, want = correspondence(target), expected(target)
    key = lambda r: (r.source_code, r.target_code, r.meshblocks, r.dwellings, r.population)  # noqa: E731
    assert [key(r) for r in got] == [key(r) for r in want]
    for g, w in zip(got, want, strict=True):
        assert g.weight == pytest.approx(w.weight)


@todo
@pytest.mark.parametrize("target", TARGETS)
def test_weights_sum_to_one_per_postcode_including_unallocated(target: str) -> None:
    totals: dict[str, float] = {}
    for r in correspondence(target):
        totals[r.source_code] = totals.get(r.source_code, 0.0) + r.weight
    assert all(t == pytest.approx(1.0) for t in totals.values())


@todo
def test_basis_changes_the_weights() -> None:
    # 0872: dwellings 30/60/10 vs population 120/300/80
    assert weight(correspondence("state", WeightBasis.DWELLINGS), "0872", "NT") == pytest.approx(0.3)
    assert weight(correspondence("state", WeightBasis.POPULATION), "0872", "NT") == pytest.approx(0.24)


@todo
def test_meshblock_without_a_postcode_is_ignored() -> None:
    lga_10001 = next(r for r in correspondence("lga") if r.target_code == "10001")
    assert lga_10001.dwellings == 100  # not 125: the postcode-less meshblock (25 dwellings) is excluded


@todo
def test_meshblock_missing_from_target_is_unallocated() -> None:
    assert weight(correspondence("lga"), "2500", UNALLOCATED_CODE) == pytest.approx(0.25)


@todo
def test_zero_counts_fall_back_to_meshblock_count() -> None:
    rows = correspondence("lga")
    assert weight(rows, "3000", "10007") == pytest.approx(0.5)
    assert weight(rows, "3000", "10008") == pytest.approx(0.5)


@todo
def test_duplicate_meshblock_in_allocation_is_an_error() -> None:
    source = alloc("postcode")
    with pytest.raises(ValueError):
        compute_correspondence(
            [*source, source[0]],
            alloc("lga"),
            counts(),
            source_type="postcode",
            target_type="lga",
            basis=WeightBasis.DWELLINGS,
        )


@todo
def test_missing_counts_is_an_error() -> None:
    with pytest.raises(ValueError):
        compute_correspondence(
            alloc("postcode"),
            alloc("lga"),
            counts()[1:],
            source_type="postcode",
            target_type="lga",
            basis=WeightBasis.DWELLINGS,
        )


# ---- assign_states ----------------------------------------------------------------------------


@todo
def test_assignment_matches_hand_worked_answer() -> None:
    got = assign_states(expected("state"), [], states())
    want = read_csv(FIX / "expected_assignment.csv", AssignmentRow)
    key = lambda r: (r.postcode, r.state, r.method, r.has_boundary)  # noqa: E731
    assert [key(r) for r in got] == [key(r) for r in want]


@todo
def test_one_primary_state_per_postcode() -> None:
    postcodes = [r.postcode for r in assign_states(expected("state"), [], states())]
    assert len(postcodes) == len(set(postcodes))


@todo
def test_override_beats_computed_value() -> None:
    override = OverrideRow(postcode="0872", state="NT", reason="test override")
    rows = {r.postcode: r for r in assign_states(expected("state"), [override], states())}
    assert (rows["0872"].state, rows["0872"].method) == ("NT", "override")


@todo
def test_unallocated_never_wins() -> None:
    rows = [
        CorrespondenceRow(
            source_type="postcode",
            source_code="2500",
            target_type="state",
            target_code=code,
            meshblocks=1,
            dwellings=d,
            population=d,
            weight=w,
        )
        for code, d, w in [(UNALLOCATED_CODE, 60, 0.6), ("NSW", 40, 0.4)]
    ]
    assert assign_states(rows, [], states())[0].state == "NSW"


@todo
def test_state_missing_from_states_table_is_an_error() -> None:
    without_sa = [s for s in states() if s.state != "SA"]
    with pytest.raises(ValueError):
        assign_states(expected("state"), [], without_sa)


# ---- the file wrapper, end to end on the fixtures ---------------------------------------------


@todo
def test_build_correspondence_end_to_end(tmp_path: Path) -> None:
    inputs = BuildInputs(
        allocations={lvl: FIX / f"alloc_{lvl}.csv" for lvl in ["postcode", *TARGETS]},
        areas={lvl: FIX / f"areas_{lvl}.csv" for lvl in ["postcode", *TARGETS]},
        counts_csv=FIX / "counts.csv",
        overrides_csv=FIX / "overrides_empty.csv",
        states_csv=ROOT / "geography" / "states.csv",
        source_level="postcode",
        targets=TARGETS,
        basis=WeightBasis.DWELLINGS,
    )
    out = BuildOutputs(tmp_path / "corr.csv", tmp_path / "assign.csv", tmp_path / "areas.csv")
    build_correspondence(inputs, out)
    got = read_csv(out.correspondence_csv, CorrespondenceRow)
    want = read_csv(FIX / "expected_correspondence.csv", CorrespondenceRow)
    assert [(r.source_code, r.target_type, r.target_code) for r in got] == [
        (r.source_code, r.target_type, r.target_code) for r in want
    ]
    areas = read_csv(out.areas_csv, AreaRow)
    assert {(a.area_type, a.area_code) for a in areas} >= {
        ("lga", "10001"),
        ("state", "NSW"),
        ("postcode", "0872"),
    }