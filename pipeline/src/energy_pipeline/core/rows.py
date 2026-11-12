"""Shared building blocks for every CSV row model (pydantic). See core/csvio.py for reading/writing."""

from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

# A geography level name, e.g. "postcode", "state", "lga", "ced". Lowercase so a new level is a
# config entry, not a code change.
# Level = Annotated[str, StringConstraints(pattern=r"^[a-z][a-z0-9_]*$")]
# The code of one area at a level. ABS codes are numeric strings; keep them as strings.
MbCode = Annotated[str, StringConstraints(pattern=rf"^[A-Za-z0-9_-]{11}$")]
AreaCode = Annotated[str, StringConstraints(pattern=r"^[A-Za-z0-9_-]+$")]
Share = Annotated[float, Field(ge=0, le=1)]
Count = Annotated[int, Field(ge=0)]

# Target code used when something cannot be placed in any area at that level. It keeps totals
# conserved (shares always sum to 1) and is reported, but never published as a real area.
UNALLOCATED_CODE = "UNALLOCATED"


class Row(BaseModel):
    """Base for all CSV row models: immutable, and unknown columns are an error."""

    model_config = ConfigDict(frozen=True, extra="forbid")
