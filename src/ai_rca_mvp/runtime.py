"""Runtime wiring helpers."""

from __future__ import annotations

from ai_rca_mvp.config.settings import get_settings
from ai_rca_mvp.connectors.database import MockDatabaseConnector
from ai_rca_mvp.connectors.elasticsearch import MockElasticSearchConnector
from ai_rca_mvp.connectors.prometheus import MockPrometheusConnector
from ai_rca_mvp.orchestration.state_machine import WorkflowStateMachine
from ai_rca_mvp.orchestration.workflow import WorkflowOrchestrator
from ai_rca_mvp.reasoning.adapter import MockReasoningAdapter
from ai_rca_mvp.sanitization.engine import SanitizationEngine
from ai_rca_mvp.sanitization.policy import SanitizationPolicy
from ai_rca_mvp.storage.evidence_store import RawEvidenceStore, SanitizedEvidenceStore


def build_orchestrator() -> WorkflowOrchestrator:
    """Build a fresh orchestrator with mock-only dependencies."""

    settings = get_settings()
    policy = SanitizationPolicy.from_file(settings.policy_path)
    sanitization_engine = SanitizationEngine(policy)
    reasoning_adapter = MockReasoningAdapter(sanitization_engine=sanitization_engine)
    return WorkflowOrchestrator(
        sanitization_engine=sanitization_engine,
        reasoning_adapter=reasoning_adapter,
        prometheus_connector=MockPrometheusConnector(),
        elasticsearch_connector=MockElasticSearchConnector(),
        database_connector=MockDatabaseConnector(),
        raw_store=RawEvidenceStore(),
        sanitized_store=SanitizedEvidenceStore(),
        state_machine=WorkflowStateMachine(),
    )
