"""Reasoning, hypothesis, validation, and workflow output schemas."""

from __future__ import annotations

from typing import List

from pydantic import Field

from ai_rca_mvp.models.common import ModelBase, TraceEntry
from ai_rca_mvp.models.evidence import EvidenceSummary, SanitizedEvidenceRecord
from ai_rca_mvp.models.incident import IncidentContract


class Hypothesis(ModelBase):
    """Candidate root cause generated from sanitized evidence."""

    hypothesis_id: str
    title: str
    description: str
    causal_chain: List[str]
    impacted_components: List[str]
    expected_observations: List[str]
    falsifiers: List[str]
    required_validations: List[str]
    initial_confidence: float = Field(ge=0.0, le=1.0)


class RankedHypothesis(ModelBase):
    """Hypothesis plus ranking metadata for downstream validation."""

    hypothesis: Hypothesis
    rank: int = Field(ge=1)
    ranking_reason: str
    evidence_strength: float = Field(ge=0.0, le=1.0)
    validation_cost: float = Field(ge=0.0, le=1.0)
    ranking_score: float = Field(ge=0.0, le=1.0)


class ValidationPlan(ModelBase):
    """Deterministic validation plan for a ranked hypothesis."""

    hypothesis_id: str
    rank: int = Field(ge=1)
    observational_checks: List[str]
    falsifier_checks: List[str]
    optional_interventions: List[str] = Field(default_factory=list)
    success_criteria: List[str]
    rollback_criteria: List[str] = Field(default_factory=list)
    expected_information_gain: str
    requires_human_approval: bool = False


class WorkflowOutput(ModelBase):
    """MVP workflow output within the implemented scope."""

    incident_contract: IncidentContract
    sanitized_evidence: List[SanitizedEvidenceRecord]
    evidence_summary: EvidenceSummary
    hypotheses: List[Hypothesis]
    ranked_hypotheses: List[RankedHypothesis] = Field(default_factory=list)
    validation_plans: List[ValidationPlan] = Field(default_factory=list)
    trace: List[TraceEntry] = Field(default_factory=list)
