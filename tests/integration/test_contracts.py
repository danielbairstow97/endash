"""Checks example artifacts against contracts/*.schema.json plus the rules JSON Schema can't express.

The `check_slice_consistency` function is a starting point: when you build
pipeline/core/quality, move it there and import it from here.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[2]
CONTRACTS = ROOT / "contracts"
EXAMPLES = ROOT / "fixtures" / "contract_examples"
PUBLISHED = EXAMPLES / "published"


def load(path: Path) -> Any:
    return json.loads(path.read_text())


def validator(name: str) -> Draft202012Validator:
    schema = load(CONTRACTS / f"{name}.schema.json")
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema, format_checker=FormatChecker())


def check_slice_consistency(slice_: dict[str, Any]) -> list[str]:
    """Rules JSON Schema can't express. Returns a list of problems (empty = OK)."""
    problems: list[str] = []
    periods = slice_["periods"]
    if periods != sorted(periods):
        problems.append("periods are not ascending")
    for metric_id, series in slice_["metrics"].items():
        for key in ("values", "flags"):
            if key in series and len(series[key]) != len(periods):
                problems.append(f"{metric_id}.{key} has {len(series[key])} items, expected {len(periods)}")
        for value, flag in zip(series["values"], series.get("flags", []), strict=False):
            if flag == "suppressed" and value is not None:
                problems.append(f"{metric_id}: suppressed value must be null")
    return problems


def slice_files() -> list[Path]:
    return sorted(PUBLISHED.glob("*/data/*/*/*.json"))


def test_schemas_are_valid_json_schema() -> None:
    for name in ("manifest", "slice"):
        validator(name)


def test_manifest_example_is_valid() -> None:
    errors = list(validator("manifest").iter_errors(load(PUBLISHED / "manifest.json")))
    assert not errors, [e.message for e in errors]


def test_manifest_base_path_exists() -> None:
    manifest = load(PUBLISHED / "manifest.json")
    assert manifest["base_path"] == manifest["data_version"] + "/"
    assert (PUBLISHED / manifest["base_path"]).is_dir()


@pytest.mark.parametrize(
    "path", slice_files(), ids=lambda p: f"{p.parent.parent.name}/{p.parent.name}/{p.name}"
)
def test_slice_examples_are_valid_and_consistent(path: Path) -> None:
    slice_ = load(path)
    errors = list(validator("slice").iter_errors(slice_))
    assert not errors, [e.message for e in errors]
    assert check_slice_consistency(slice_) == []


def test_slices_agree_with_manifest() -> None:
    manifest = load(PUBLISHED / "manifest.json")
    datasets = {d["id"]: d for d in manifest["datasets"]}
    assert slice_files(), "no slice examples found"
    for path in slice_files():
        slice_ = load(path)
        ds = datasets[slice_["dataset"]]
        assert slice_["geo"]["type"] in ds["geo_levels"]
        assert slice_["period_granularity"] == ds["period_granularity"]
        assert slice_["periods"][0] >= ds["periods"]["first"]
        assert slice_["periods"][-1] <= ds["periods"]["last"]
        known_metrics = {m["id"] for m in ds["metrics"]}
        assert set(slice_["metrics"]) <= known_metrics
        # the URL template must resolve to the file we found
        expected = ds["paths"]["slice"].format(geo_type=slice_["geo"]["type"], geo_code=slice_["geo"]["code"])
        assert PUBLISHED / manifest["base_path"] / expected == path


def test_bad_flag_is_rejected_by_schema() -> None:
    errors = list(validator("slice").iter_errors(load(EXAMPLES / "invalid" / "slice_bad_flag.json")))
    assert errors


def test_unequal_lengths_pass_schema_but_fail_consistency() -> None:
    slice_ = load(EXAMPLES / "invalid" / "slice_unequal_lengths.json")
    assert not list(validator("slice").iter_errors(slice_))
    assert check_slice_consistency(slice_)
