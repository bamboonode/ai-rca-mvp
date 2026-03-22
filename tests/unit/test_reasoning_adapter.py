from datetime import datetime, timezone

from ai_rca_mvp.models.common import TimeWindow
from ai_rca_mvp.models.evidence import EvidenceSummary, SanitizedEvidenceRecord
from ai_rca_mvp.models.incident import IncidentContract
from ai_rca_mvp.reasoning.adapter import MockReasoningAdapter
from ai_rca_mvp.sanitization.engine import SanitizationEngine
from ai_rca_mvp.sanitization.policy import SanitizationPolicy


def build_adapter() -> MockReasoningAdapter:
    return MockReasoningAdapter(SanitizationEngine(SanitizationPolicy()))


def build_incident() -> IncidentContract:
    return IncidentContract(
        incident_id="INC-200",
        service_name="reservation-api",
        environment="production",
        symptom_type="latency_spike",
        primary_metric="http_p95_latency_ms",
        suspected_time_window=TimeWindow(
            start=datetime(2026, 3, 22, 8, 52, tzinfo=timezone.utc),
            end=datetime(2026, 3, 22, 9, 8, tzinfo=timezone.utc),
        ),
        affected_scope=["reservation_api"],
        baseline_window_minutes=30,
        dependencies=["postgres"],
        investigation_status="normalized",
        description_summary="Timeout spike on reservation api with sanitized identifiers only.",
    )


def build_evidence() -> list[SanitizedEvidenceRecord]:
    return [
        SanitizedEvidenceRecord(
            timestamp=datetime(2026, 3, 22, 8, 54, tzinfo=timezone.utc),
            source_system="prometheus",
            source_type="metric",
            component="postgres",
            correlation_key="corr-1",
            severity="high",
            payload={"metric": "db_wait"},
            sanitization_summary={"hostname_tokenize": 1},
        ),
        SanitizedEvidenceRecord(
            timestamp=datetime(2026, 3, 22, 8, 56, tzinfo=timezone.utc),
            source_system="elasticsearch",
            source_type="log",
            component="reservation_api",
            correlation_key="corr-2",
            severity="high",
            payload={"message": "sanitized timeout burst"},
            sanitization_summary={"email_redact": 1},
        ),
    ]


def build_summary() -> EvidenceSummary:
    return EvidenceSummary(
        incident_id="INC-200",
        timeline=["2026-03-22T08:54:00+00:00 prometheus postgres high"],
        key_findings=["Cross-source concentration is strongest on postgres"],
        anomalies=[
            "postgres showed abnormal metric behavior",
            "reservation_api showed abnormal log behavior",
        ],
        contradictions=[],
        suspected_dependencies=["postgres dependency saturation"],
        evidence_sources=["elasticsearch", "prometheus"],
    )


def test_hypothesis_ranking_explains_ordering():
    adapter = build_adapter()
    hypotheses = adapter.generate_hypotheses(build_summary(), build_evidence(), max_hypotheses=2)

    ranked = adapter.rank_hypotheses(hypotheses, build_summary())

    assert [item.rank for item in ranked] == [1, 2]
    assert ranked[0].hypothesis.hypothesis_id == "H1"
    assert ranked[0].ranking_reason
    assert ranked[0].ranking_score >= ranked[1].ranking_score


def test_validation_planning_produces_observational_checks_first():
    adapter = build_adapter()
    hypotheses = adapter.generate_hypotheses(build_summary(), build_evidence(), max_hypotheses=1)
    ranked = adapter.rank_hypotheses(hypotheses, build_summary())

    plans = adapter.create_validation_plans(ranked)

    assert len(plans) == 1
    assert plans[0].hypothesis_id == "H1"
    assert plans[0].observational_checks[:2] == hypotheses[0].required_validations
    assert plans[0].falsifier_checks == hypotheses[0].falsifiers
    assert plans[0].expected_information_gain == "High"
