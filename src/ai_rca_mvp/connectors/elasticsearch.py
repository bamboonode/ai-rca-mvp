"""Mock ElasticSearch connector."""

from __future__ import annotations

from datetime import timedelta, timezone
from typing import List

from ai_rca_mvp.models.evidence import RawEvidenceRecord
from ai_rca_mvp.models.incident import IncidentContract


class MockElasticSearchConnector:
    """Returns deterministic log evidence for the MVP."""

    def collect(self, incident: IncidentContract) -> List[RawEvidenceRecord]:
        base = incident.suspected_time_window.start.astimezone(timezone.utc)
        return [
            RawEvidenceRecord(
                source_type="log",
                timestamp=base + timedelta(minutes=1),
                source_system="elasticsearch",
                component=incident.affected_scope[0],
                correlation_key=incident.incident_id,
                severity="high",
                payload={
                    "message": (
                        "Timeout while calling postgres-prod-02.internal.example.com "
                        "for account_id ACC-9912 user alice@example.com"
                    ),
                    "deployment": "reservation-api-v231",
                    "count": 42,
                },
            )
        ]
