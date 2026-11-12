from pathlib import Path

from energy_pipeline.geography.models import AreaLevel
from pydantic import BaseModel
import yaml


class MeshblockSource(BaseModel):
    file: Path
    extract_levels: list[AreaLevel]


class AreaSource(BaseModel):
    file: str
    code_column: str
    name_column: str


class Sources(BaseModel):
    downloads_dir: Path
    meshblocks: MeshblockSource
    areas: dict[AreaLevel, AreaSource]

    @classmethod
    def from_file(cls, path: Path):
        with open(path, "r") as f:
            raw_data = yaml.safe_load(f)

        return cls(**raw_data)
