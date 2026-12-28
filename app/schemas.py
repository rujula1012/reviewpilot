from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field


class Finding(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        strict=True
    )

    line: int = Field(ge=1, le=10_000_000)

    category: Literal[
        "bug",
        "security",
        "performance",
        "test"
    ]

    severity: Literal["high", "medium"]

    title: str = Field(min_length=3, max_length=140)

    explanation: str = Field(
        min_length=10,
        max_length=1200
    )

    suggestion: str = Field(
        min_length=3,
        max_length=1200
    )

    evidence_ids: list[
        Annotated[str, Field(pattern=r"^[a-f0-9]{64}$")]
    ] = Field(max_length=6)


class ReviewOutput(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        strict=True
    )

    findings: list[Finding] = Field(max_length=5)