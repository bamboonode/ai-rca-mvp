from datetime import datetime, timezone

import pytest
from pydantic import ValidationError

from ai_rca_mvp.models.common import TimeWindow
from ai_rca_mvp.models.incident import IncidentContract
from ai_rca_mvp.models.reasoning import ValidationPlan


def test_incident_contract_requires_allowed_status():
    with pytest.raises(ValidationError):
        IncidentContract(
            incident_id="INC-1",
            service_name="svc",
            environment="prod",
            symptom_type="latency",
            primary_metric="p95",
            suspected_time_window=TimeWindow(
                start=datetime.now(timezone.utc),
                end=datetime.now(timezone.utc),
            ),
            affected_scope=["api"],
            baseline_window_minutes=30,
            dependencies=[],
            investigation_status="bad",
            description_summary="x",
        )


def test_validation_plan_requires_positive_rank():
    with pytest.raises(ValidationError):
        ValidationPlan(
            hypothesis_id="H1",
            rank=0,
            observational_checks=["compare baseline"],
            falsifier_checks=["no metric spike"],
            success_criteria=["signal confirmed"],
            expected_information_gain="High",
        )
