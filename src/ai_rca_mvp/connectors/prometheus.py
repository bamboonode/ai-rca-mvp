"""Mock Prometheus connector."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import List

from ai_rca_mvp.models.evidence import RawEvidenceRecord
from ai_rca_mvp.models.incident import IncidentContract


class MockPrometheusConnector:
    """Returns deterministic metric evidence for the MVP."""

    def collect(self, incident: IncidentContract) -> List[RawEvidenceRecord]:
        base = incident.suspected_time_window.start.astimezone(timezone.utc)
        return [
            RawEvidenceRecord(
                source_type="metric",
                timestamp=base,
                source_system="prometheus",
                component=incident.affected_scope[0],
                correlation_key=incident.incident_id,
                severity="high",
                payload={
                    "metric": incident.primary_metric,
                    "hostname": "api-prod-01.internal.example.com",
                    "value": 845,
                    "baseline": 180,
                    "query": f"histogram_quantile(0.95, rate({incident.primary_metric}[5m]))",
                    "note": "Latency increased on api-prod-01.internal.example.com",
                },
            ),
            RawEvidenceRecord(
                source_type="metric",
                timestamp=base + timedelta(minutes=3),
                source_system="prometheus",
                component="postgres",
                correlation_key=incident.incident_id,
                severity="medium",
                payload={
                    "metric": "db_pool_wait_ms",
                    "hostname": "postgres-prod-02.internal.example.com",
                    "value": 320,
                    "baseline": 15,
                    "note": "Connection pool wait surge observed on postgres-prod-02.internal.example.com",
                },
            ),
        ]
