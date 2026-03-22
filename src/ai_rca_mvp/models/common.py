"""Shared schema components."""

from __future__ import annotations

from datetime import datetime
from typing import List

from pydantic import BaseModel, ConfigDict, Field


class ModelBase(BaseModel):
    """Base model with strict validation defaults for the MVP."""

    model_config = ConfigDict(extra="forbid", populate_by_name=True)


class TimeWindow(ModelBase):
    """A bounded incident or evidence time window."""

    start: datetime
    end: datetime


class SanitizationToken(ModelBase):
    """Stable alias issued for a sensitive value."""

    token: str
    category: str


class PromptEnvelope(ModelBase):
    """Structured prompt payload passed to the reasoning adapter."""

    role: str
    instructions: str
    payload: dict


class TraceEntry(ModelBase):
    """Minimal trace entry for auditability in the MVP."""

    step: str
    detail: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ComponentList(ModelBase):
    """Reusable wrapper to preserve explicit typing over loose dictionaries."""

    items: List[str]
