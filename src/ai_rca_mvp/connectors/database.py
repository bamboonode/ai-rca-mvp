"""Mock relational database connector."""

from __future__ import annotations

from datetime import timedelta, timezone
from typing import List

from ai_rca_mvp.models.evidence import RawEvidenceRecord
from ai_rca_mvp.models.incident import IncidentContract


class MockDatabaseConnector:
    """Returns deterministic read-only database evidence for the MVP."""

    access_mode = "read_only"

    def collect(self, incident: IncidentContract) -> List[RawEvidenceRecord]:
        base = incident.suspected_time_window.start.astimezone(timezone.utc)
        return [
            RawEvidenceRecord(
                source_type="database",
                timestamp=base + timedelta(minutes=2),
                source_system="relational_database",
                component="postgres",
                correlation_key=incident.incident_id,
                severity="high",
                payload={
                    "query_type": "slow_query",
                    "hostname": "postgres-prod-02.internal.example.com",
                    "sql": (
                        "SELECT * FROM reservations WHERE account_id = 'ACC-9912' "
                        "AND email = 'alice@example.com'"
                    ),
                    "duration_ms": 2900,
                    "wait_event": "ClientRead",
                },
            )
        ]
