"""Evidence storage and summary schemas."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List

from pydantic import Field

from ai_rca_mvp.models.common import ModelBase, TimeWindow


class EvidenceRecord(ModelBase):
    """Common evidence model shared by raw and sanitized stores."""

    source_type: str
    timestamp: datetime
    source_system: str
    component: str
    correlation_key: str
    severity: str
    payload: Dict[str, Any]


class RawEvidenceRecord(EvidenceRecord):
    """Raw evidence as retrieved from a connector."""


class SanitizedEvidenceRecord(EvidenceRecord):
    """Evidence after deterministic sanitization and leak checks."""

    sanitization_summary: Dict[str, int] = Field(default_factory=dict)


class EvidencePack(ModelBase):
    """Wrapper for evidence list transport."""

    records: List[EvidenceRecord]


class EvidenceSummary(ModelBase):
    """Sanitized evidence summary for downstream reasoning."""

    incident_id: str
    timeline: List[str]
    key_findings: List[str]
    anomalies: List[str]
    contradictions: List[str]
    suspected_dependencies: List[str]
    evidence_sources: List[str]


class Anomaly(ModelBase):
    """Ranked anomaly requiring explanation."""

    anomaly_id: str
    description: str
    affected_component: str
    time_range: TimeWindow
    evidence_sources: List[str]
    severity: str
    impact: str
