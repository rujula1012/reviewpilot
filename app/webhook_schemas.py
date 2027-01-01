
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class WebhookRepository(BaseModel):

    model_config = ConfigDict(
        extra="ignore",
        strict=True
    )

    full_name: str = Field(
        min_length=3,
        max_length=200,
        pattern=r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$"
    )


class WebhookInstallation(BaseModel):

    model_config = ConfigDict(
        extra="ignore",
        strict=True
    )

    id: int = Field(gt=0)


class PullRequestWebhookPayload(BaseModel):

    model_config = ConfigDict(
        extra="ignore",
        strict=True
    )

    action: str = Field(
        min_length=1,
        max_length=50
    )

    number: int = Field(gt=0)

    repository: WebhookRepository

    installation: WebhookInstallation


SUPPORTED_ACTIONS = {
    "opened",
    "synchronize",
    "reopened"
}
