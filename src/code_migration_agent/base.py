"""Shared base model: every settings and spec model rejects unknown fields."""

from pydantic import BaseModel, ConfigDict


class StrictModel(BaseModel):
    """Base for config and migration specs: a typo in a field name is an error, not ignored."""

    model_config = ConfigDict(extra="forbid")
