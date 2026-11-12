"""The facts table: the tidy shape every dataset is converted to before rollup and publishing."""

from typing import Annotated

from pydantic import StringConstraints

from energy_pipeline.core.rows import AreaCode, Level, Row

# Same label format as contracts/manifest.schema.json ($defs/period).
Period = Annotated[
    str,
    StringConstraints(
        pattern=r"^\d{4}(-(Q[1-4]|W(0[1-9]|[1-4]\d|5[0-3])|(0[1-9]|1[0-2])(-(0[1-9]|[12]\d|3[01]))?))?$"
    ),
]
MetricId = Annotated[str, StringConstraints(pattern=r"^[a-z][a-z0-9_]*$")]


class FactRow(Row):
    """One observation. Missing data is the absence of a row, never a 0."""

    geo_type: Level
    geo_code: AreaCode
    period: Period
    metric: MetricId
    value: float
