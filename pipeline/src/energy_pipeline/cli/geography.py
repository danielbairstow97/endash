"""`edp geography ...` commands."""

import logging

from energy_pipeline.cli.config import SOURCES_YAML
from energy_pipeline.config import PROJ_ROOT
from energy_pipeline.geography.build import normalise_meshblock_allocation
from energy_pipeline.geography.models import MeshblockCategory
from energy_pipeline.geography.sources import Sources
import pandas as pd
import typer
import yaml

app = typer.Typer(no_args_is_help=True, help="Build and check geography reference tables")


@app.command()
def normalise() -> None:
    sources = Sources.from_file(SOURCES_YAML)
    download_root = PROJ_ROOT / sources.downloads_dir
    normalised_root = PROJ_ROOT / "data/raw/geography/normalised"
    normalised_root.mkdir(parents=True, exist_ok=True)

    logging.info("Normalising geography")
    meshblock_file = download_root / sources.meshblocks.file

    # Normalise meshblock data
    logging.info("Retrieving meshblock information")
    meshblock_df = pd.read_excel(
        meshblock_file,
        usecols=["MB_CODE_2026", "MB_CATEGORY_2026", "AREA_ALBERS_SQKM"],
        dtype={
            "MB_CODE_2026": str,
            "MB_CATEGORY_2026": str,
            "AREA_ALBERS_SQKM": str,
        },
    ).rename(
        columns={"MB_CODE_2026": "mb_code", "MB_CATEGORY_2026": "category", "AREA_ALBERS_SQKM": "area_sqkm"}
    )
    meshblock_df.to_csv(normalised_root / "meshblock_info.csv", index=False)

    # Allocate meshblock assignments
    for area in sources.meshblocks.extract_levels:
        logging.info(f"Allocating meshblocks for {area} level")
        report = normalise_meshblock_allocation(
            raw_path=meshblock_file,
            allocation_csv=normalised_root / f"alloc_{area}.csv",
            area_csv=normalised_root / f"area_{area}.csv",
            area_level=area,
            mb_column="MB_CODE_2026",
            code_column=f"{area.upper()}_CODE_2026",
            name_column=f"{area.upper()}_NAME_2026",
        )
        logging.debug(f"{report.allocations_written} allocations made for {report.areas_written} areas")

    # Allocate additional meshblock ownership
    for area, area_source in sources.areas.items():
        logging.info(f"Allocating meshblocks for {area} level")
        report = normalise_meshblock_allocation(
            raw_path=download_root / area_source.file,
            allocation_csv=normalised_root / f"alloc_{area}.csv",
            area_csv=normalised_root / f"area_{area}.csv",
            area_level=area,
            mb_column="MB_CODE_2026",
            code_column=area_source.code_column,
            name_column=area_source.name_column,
        )
        logging.debug(f"{report.allocations_written} allocations made for {report.areas_written} areas")


@app.command()
def build() -> None:
    """Regenerate geography/generated/*.csv from the raw ABS data."""
    raise NotImplementedError


@app.command()
def check() -> None:
    """Validate the committed generated tables (unique postcodes, valid state codes, weights sum to 1)."""
    raise NotImplementedError
