from datetime import datetime, timezone

from ai_rca_mvp.connectors.database import MockDatabaseConnector
from ai_rca_mvp.connectors.elasticsearch import MockElasticSearchConnector
from ai_rca_mvp.connectors.prometheus import MockPrometheusConnector
from ai_rca_mvp.models.common import TimeWindow
from ai_rca_mvp.models.incident import IncidentContract


def build_incident() -> IncidentContract:
    return IncidentContract(
        incident_id="INC-1",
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
        description_summary="sanitized",
    )


def test_mock_connectors_return_evidence():
    incident = build_incident()

    assert len(MockPrometheusConnector().collect(incident)) == 2
    assert len(MockElasticSearchConnector().collect(incident)) == 1
    assert len(MockDatabaseConnector().collect(incident)) == 1
    assert MockDatabaseConnector().access_mode == "read_only"
