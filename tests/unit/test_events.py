from datetime import datetime, timezone

import pytest
from pydantic import ValidationError

from ai_rca_mvp.models.events import (
    AcceptanceThresholdMetPayload,
    ActorType,
    HumanApprovalRequiredPayload,
    IncidentNormalizationRequestedPayload,
    IngestionSource,
    PendingAction,
    RawIncidentPayload,
    SymptomType,
    WorkflowEventEnvelope,
    WorkflowEventName,
)
from ai_rca_mvp.models.workflow import WorkflowState


def test_incident_normalization_requested_allows_missing_primary_metric():
    payload = IncidentNormalizationRequestedPayload(
        ingestion_source=IngestionSource.API,
        raw_incident=RawIncidentPayload(
            incident_id="INC-100",
            service_name="reservation-api",
            environment="production",
            symptom_type=SymptomType.BUSINESS_TRANSACTION_FAILURE,
            description="Create PNR failed with assign seat failed",
        ),
    )

    assert payload.raw_incident.primary_metric is None


def test_workflow_event_envelope_accepts_typed_payload():
    envelope = WorkflowEventEnvelope[IncidentNormalizationRequestedPayload](
        event_name=WorkflowEventName.INCIDENT_NORMALIZATION_REQUESTED,
        workflow_id="wf-001",
        incident_id="INC-100",
        timestamp=datetime.now(timezone.utc),
        from_state=WorkflowState.INCIDENT_RECEIVED,
        correlation_id="corr-001",
        actor_type=ActorType.SYSTEM,
        actor_id="intake_api",
        payload=IncidentNormalizationRequestedPayload(
            ingestion_source=IngestionSource.API,
            raw_incident=RawIncidentPayload(
                incident_id="INC-100",
                service_name="reservation-api",
                environment="production",
                description="Latency spike observed",
            ),
        ),
    )

    assert envelope.event_name == WorkflowEventName.INCIDENT_NORMALIZATION_REQUESTED
    assert envelope.payload.ingestion_source == IngestionSource.API


def test_human_approval_payload_requires_pending_action():
    payload = HumanApprovalRequiredPayload(
        approval_id="apr-001",
        approval_type="interventional_validation",
        pending_action=PendingAction(
            action_id="validation-step-3",
            action_type="feature_flag_toggle",
            target="reservation-api-canary",
            description="Reduce feature scope for canary cohort",
        ),
        justification="Observational checks were inconclusive",
    )

    assert payload.pending_action.action_type == "feature_flag_toggle"


def test_acceptance_threshold_met_payload_validates_score_range():
    with pytest.raises(ValidationError):
        AcceptanceThresholdMetPayload(
            accepted_hypothesis_id="H1",
            scorecard_ref="score-001",
            final_score=1.2,
        )


def test_workflow_event_envelope_rejects_negative_retry_count():
    with pytest.raises(ValidationError):
        WorkflowEventEnvelope[IncidentNormalizationRequestedPayload](
            event_name=WorkflowEventName.INCIDENT_NORMALIZATION_REQUESTED,
            workflow_id="wf-001",
            incident_id="INC-100",
            timestamp=datetime.now(timezone.utc),
            from_state=WorkflowState.INCIDENT_RECEIVED,
            correlation_id="corr-001",
            actor_type=ActorType.SYSTEM,
            actor_id="intake_api",
            retry_count=-1,
            payload=IncidentNormalizationRequestedPayload(
                ingestion_source=IngestionSource.API,
                raw_incident=RawIncidentPayload(
                    incident_id="INC-100",
                    service_name="reservation-api",
                    environment="production",
                    description="Latency spike observed",
                ),
            ),
        )
