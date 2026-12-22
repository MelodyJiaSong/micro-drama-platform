from __future__ import annotations

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


Key = Annotated[str, Field(pattern=r"^[a-zA-Z0-9_-]{1,80}$")]
Text = Annotated[str, Field(min_length=1, max_length=4000)]
Hash = Annotated[str, Field(pattern=r"^[a-f0-9]{64}$")]


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, str_strip_whitespace=True)


class Dimension(StrictModel):
    id: Key
    name: Text
    weight: int = Field(gt=0, le=100)
    critical: bool
    applicable: bool
    anchors: list[Text] = Field(min_length=3, max_length=3)


class Rating(StrictModel):
    id: Key
    score: int | Literal["unknown", "na"]
    quote: str = Field(max_length=4000)
    reason: Text


class RubricCdto(StrictModel):
    revision: int = Field(ge=1)
    trial_id: Text
    reviewer: Text
    definition_sha256: Hash
    output_sha256: Hash
    ratings: list[Rating] = Field(min_length=1, max_length=100)


class Rubric(StrictModel):
    dataset_id: Key
    case_id: Key
    version: Key
    frame: Text
    frame_sha256: Hash
    partial_min: int = Field(gt=0)
    pass_min: int = Field(le=100)
    dimensions: list[Dimension] = Field(min_length=1, max_length=100)

    @model_validator(mode="after")
    def validate_policy(self) -> Rubric:
        if self.partial_min >= self.pass_min or sum(d.weight for d in self.dimensions) != 100:
            raise ValueError("分界值或权重总和无效")
        if len({d.id for d in self.dimensions}) != len(self.dimensions):
            raise ValueError("维度重复")
        if any(d.critical and not d.applicable for d in self.dimensions):
            raise ValueError("关键项不可豁免")
        return self

