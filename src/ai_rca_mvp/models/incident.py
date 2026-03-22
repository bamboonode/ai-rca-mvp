"""Incident and request schemas."""

from __future__ import annotations

from typing import List, Optional

from pydantic import Field, field_validator

from ai_rca_mvp.models.common import ModelBase, TimeWindow


class IncidentIntake(ModelBase):
    """Raw incident input accepted by the API before sanitization."""

    incident_id: str
    service_name: str
    environment: str
    symptom_type: str
    primary_metric: str
    suspected_time_window: TimeWindow
    affected_scope: List[str] = Field(min_length=1)
    baseline_window_minutes: int = Field(ge=1)
    dependencies: List[str] = Field(default_factory=list)
    investigation_status: str = "received"
    description: str


class IncidentContract(ModelBase):
    """Structured incident representation used by the workflow."""

    incident_id: str
    service_name: str
    environment: str
    symptom_type: str
    primary_metric: str
    suspected_time_window: TimeWindow
    affected_scope: List[str]
    baseline_window_minutes: int = Field(ge=1)
    dependencies: List[str]
    investigation_status: str
    description_summary: str
    inferred_fields: List[str] = Field(default_factory=list)

    @field_validator("investigation_status")
    @classmethod
    def validate_status(cls, value: str) -> str:
        allowed = {"received", "normalized", "investigating"}
        if value not in allowed:
            raise ValueError(f"investigation_status must be one of {sorted(allowed)}")
        return value


class InvestigationPlan(ModelBase):
    """Minimal plan for mock evidence retrieval."""

    metrics_queries: List[str]
    log_queries: List[str]
    db_queries: List[str]
    constraints: List[str] = Field(default_factory=list)
    guardrails: List[str] = Field(default_factory=list)


class WorkflowRequest(ModelBase):
    """Top-level API request."""

    incident: IncidentIntake
    include_mock_evidence: bool = True
    max_hypotheses: int = Field(default=5, ge=1, le=8)
    trace: bool = True


class WorkflowResponseMetadata(ModelBase):
    """Response metadata for client visibility."""

    final_state: str
    raw_evidence_records: int
    sanitized_evidence_records: int
    sanitization_passed: bool
    trace_entries: int
    warnings: List[str] = Field(default_factory=list)


class IncidentNormalizationInput(ModelBase):
    """Sanitized input used by the planner reasoning path."""

    incident: IncidentIntake
    sanitized_description: str
    extracted_tokens: List[str] = Field(default_factory=list)
