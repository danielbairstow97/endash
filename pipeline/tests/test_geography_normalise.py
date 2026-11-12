"""Executable spec for geography/build.py: normalise_allocation (strict xfail until implemented).

Each test builds a tiny xlsx that mimics the traps in real ABS files: preamble rows above the header,
numbers stored as numbers (read back as floats), a postcode that lost its leading zero, blank cells.
Rows are built as AllocationRow / AreaRow, so malformed values fail where they are created.
"""

from collections.abc import Sequence
from pathlib import Path
from typing import Any

import pytest
from openpyxl import Workbook

from energy_pipeline.core.csvio import read_csv
from energy_pipeline.geography.build import NormaliseReport, normalise_meshblock_allocation
from energy_pipeline.geography.models import AllocationRow, AreaRow

todo = pytest.mark.xfail(raises=NotImplementedError, strict=True, reason="not implemented yet")
HEADER = ["MB_CODE_2026", "POA_CODE_2026", "POA_NAME_2026"]
STATE_HEADER = ["MB_CODE_2026", "STATE_CODE_2026", "STATE_NAME_2026"]


def make_xlsx(
    path: Path, rows: Sequence[Sequence[Any]], header: Sequence[str] = HEADER, preamble: int = 2
) -> Path:
    wb = Workbook()
    notes = wb.active
    assert notes is not None
    notes.title = "Notes"  # a sheet that must be ignored when sheet=None
    notes.append(["Explanatory notes"])
    data = wb.create_sheet("Table 1")
    for i in range(preamble):
        data.append([f"preamble {i}"])
    data.append(list(header))
    for row in rows:
        data.append(list(row))
    wb.save(path)
    return path


def run(
    tmp_path: Path,
    rows: Sequence[Sequence[Any]],
    *,
    header: Sequence[str] = HEADER,
    preamble: int = 2,
    **kwargs: Any,
) -> tuple[list[AllocationRow], list[AreaRow], NormaliseReport]:
    src = make_xlsx(tmp_path / "in.xlsx", rows, header, preamble)
    alloc_csv, areas_csv = tmp_path / "alloc.csv", tmp_path / "areas.csv"
    kwargs.setdefault("area_type", "postcode")
    kwargs.setdefault("code_column", "POA_CODE_2021")
    kwargs.setdefault("name_column", "POA_NAME_2021")
    report = normalise_meshblock_allocation(src, alloc_csv, areas_csv, **kwargs)
    return read_csv(alloc_csv, AllocationRow), read_csv(areas_csv, AreaRow), report


@todo
def test_numeric_cells_become_clean_strings_sorted_by_meshblock(tmp_path: Path) -> None:
    alloc, _, _ = run(tmp_path, [(30000000004, 4000, "4000"), (10000000001, 2000, "2000")])
    assert [(r.mb_code, r.area_code) for r in alloc] == [("10000000001", "2000"), ("30000000004", "4000")]


@todo
def test_leading_zero_restored_with_code_width(tmp_path: Path) -> None:
    alloc, areas, _ = run(tmp_path, [(10000000001, 872, "0872"), (10000000002, "0200", "0200")], code_width=4)
    assert [r.area_code for r in alloc] == ["0872", "0200"]
    assert [a.area_code for a in areas] == ["0200", "0872"]


@todo
def test_header_is_found_below_preamble_rows(tmp_path: Path) -> None:
    alloc, _, _ = run(tmp_path, [(10000000001, 2000, "2000")], preamble=6)
    assert len(alloc) == 1


@todo
def test_blank_area_is_skipped_and_counted(tmp_path: Path) -> None:
    alloc, _, report = run(tmp_path, [(10000000001, 2000, "2000"), (10000000002, None, None)])
    assert (report.allocations_written, report.rows_skipped_no_area) == (1, 1)
    assert [r.mb_code for r in alloc] == ["10000000001"]


@todo
def test_duplicate_meshblock_is_an_error(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="10000000001"):
        run(tmp_path, [(10000000001, 2000, "2000"), (10000000001, 4000, "4000")])


@todo
def test_names_are_written_once_per_area(tmp_path: Path) -> None:
    rows = [(10000000001, 2000, "2000"), (10000000002, 2000, "2000"), (10000000003, 4000, "4000")]
    alloc, areas, report = run(tmp_path, rows)
    assert len(alloc) == 3
    assert [(a.level, a.area_code, a.name) for a in areas] == [
        ("postcode", "2000", "2000"),
        ("postcode", "4000", "4000"),
    ]
    assert report.areas_written == 2


@todo
def test_a_code_with_two_names_is_an_error(tmp_path: Path) -> None:
    rows = [(10000000001, 10001, "Testville"), (10000000002, 10001, "Other Name")]
    with pytest.raises(ValueError, match="10001"):
        run(tmp_path, rows, area_type="lga", code_column="POA_CODE_2021", name_column="POA_NAME_2021")


@todo
def test_a_blank_name_is_an_error(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="name"):
        run(tmp_path, [(10000000001, 10001, "")], area_type="lga")


@todo
def test_state_codes_are_mapped_and_names_come_from_area_names(tmp_path: Path) -> None:
    kwargs: dict[str, Any] = {
        "area_type": "state",
        "code_column": "STATE_CODE_2021",
        "name_column": None,
        "code_map": {"1": "NSW", "3": "QLD"},
        "area_names": {"NSW": "New South Wales", "QLD": "Queensland"},
    }
    rows = [(10000000001, 1, "ignored"), (30000000002, 3, "ignored")]
    alloc, areas, _ = run(tmp_path, rows, header=STATE_HEADER, **kwargs)
    assert [r.area_code for r in alloc] == ["NSW", "QLD"]
    assert [(a.area_code, a.name) for a in areas] == [("NSW", "New South Wales"), ("QLD", "Queensland")]
    with pytest.raises(ValueError, match="9"):  # ABS code 9 is not in code_map
        run(tmp_path, [(90000000003, 9, "x")], header=STATE_HEADER, **kwargs)


@todo
def test_exactly_one_name_source_is_required(tmp_path: Path) -> None:
    rows = [(10000000001, 2000, "2000")]
    with pytest.raises(ValueError, match="name"):  # both given
        run(tmp_path, rows, area_names={"2000": "Two Thousand"})
    with pytest.raises(ValueError, match="name"):  # neither given
        run(tmp_path, rows, name_column=None)


@todo
def test_missing_column_is_named_in_the_error(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="NOPE_COLUMN"):
        run(tmp_path, [(10000000001, 2000, "2000")], code_column="NOPE_COLUMN")


@todo
def test_named_sheet_is_used(tmp_path: Path) -> None:
    alloc, _, _ = run(tmp_path, [(10000000001, 2000, "2000")], sheet="Table 1")
    assert len(alloc) == 1


@todo
def test_a_malformed_meshblock_code_names_the_sheet_row(tmp_path: Path) -> None:
    # preamble 2 + header (row 3) + first data row (row 4): the bad code is on row 5
    rows = [(10000000001, 2000, "2000"), (1000000002, 4000, "4000")]  # second code has only 10 digits
    with pytest.raises(ValueError, match="row 5"):
        run(tmp_path, rows)


@todo
def test_postcode_level_rejects_codes_that_are_not_four_digits(tmp_path: Path) -> None:
    # 872 without code_width: AllocationRow can't know it is a postcode, so the normaliser must check
    with pytest.raises(ValueError, match="872"):
        run(tmp_path, [(10000000001, 872, "0872")], area_type="postcode")
