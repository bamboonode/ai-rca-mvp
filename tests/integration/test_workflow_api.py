from fastapi.testclient import TestClient

from ai_rca_mvp.app import app


client = TestClient(app)


def test_workflow_endpoint_sanitizes_before_reasoning():
    response = client.post(
        "/api/v1/workflows/run",
        json={
            "incident": {
                "incident_id": "INC-100",
                "service_name": "reservation-api",
                "environment": "production",
                "symptom_type": "latency_spike",
                "primary_metric": "http_p95_latency_ms",
                "suspected_time_window": {
                    "start": "2026-03-22T16:52:00+08:00",
                    "end": "2026-03-22T17:08:00+08:00",
                },
                "affected_scope": ["reservation_api"],
                "baseline_window_minutes": 30,
                "dependencies": ["postgres"],
                "investigation_status": "received",
                "description": (
                    "Customer alice@example.com reported timeout against "
                    "api-prod-01.internal.example.com for account ACC-9912"
                ),
            },
            "include_mock_evidence": True,
            "max_hypotheses": 2,
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["metadata"]["final_state"] == "VALIDATION_PLANNED"
    assert body["metadata"]["sanitized_evidence_records"] == 4
    assert "alice@example.com" not in body["incident_contract"]["description_summary"]
    serialized = str(body)
    assert "alice@example.com" not in serialized
    assert "api-prod-01.internal.example.com" not in serialized
    assert len(body["hypotheses"]) == 2
    assert len(body["ranked_hypotheses"]) == 2
    assert body["ranked_hypotheses"][0]["rank"] == 1
    assert len(body["validation_plans"]) == 2
    assert body["validation_plans"][0]["observational_checks"]
