"""Workflow event models aligned to the v2 event payload reference."""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Generic, List, Optional, TypeVar

from pydantic import Field

from ai_rca_mvp.models.common import ModelBase, TimeWindow
from ai_rca_mvp.models.workflow import WorkflowState


class WorkflowEventName(str, Enum):
    """Canonical workflow event names."""

    INCIDENT_NORMALIZATION_REQUESTED = "incident_normalization_requested"
    INCIDENT_NORMALIZATION_FAILED = "incident_normalization_failed"
    PLANNING_REQUESTED = "planning_requested"
    PLANNING_FAILED = "planning_failed"
    DATA_COLLECTION_STARTED = "data_collection_started"
    DATA_COLLECTION_FAILED = "data_collection_failed"
    SANITIZATION_STARTED = "sanitization_started"
    SANITIZATION_POLICY_VIOLATION_DETECTED = "sanitization_policy_violation_detected"
    USE_CASE_IDENTIFICATION_REQUESTED = "use_case_identification_requested"
    PACK_SELECTED = "pack_selected"
    NO_PACK_REQUIRED = "no_pack_required"
    USE_CASE_RESOLUTION_FAILED = "use_case_resolution_failed"
    EVIDENCE_SUMMARIZATION_REQUESTED = "evidence_summarization_requested"
    EVIDENCE_SUMMARIZATION_FAILED = "evidence_summarization_failed"
    ANOMALY_EXTRACTION_REQUESTED = "anomaly_extraction_requested"
    ANOMALY_EXTRACTION_FAILED = "anomaly_extraction_failed"
    HYPOTHESIS_GENERATION_REQUESTED = "hypothesis_generation_requested"
    HYPOTHESIS_GENERATION_FAILED = "hypothesis_generation_failed"
    HYPOTHESIS_RANKING_REQUESTED = "hypothesis_ranking_requested"
    HYPOTHESIS_SET_REFINEMENT_REQUESTED = "hypothesis_set_refinement_requested"
    HYPOTHESIS_RANKING_FAILED = "hypothesis_ranking_failed"
    VALIDATION_PLANNING_REQUESTED = "validation_planning_requested"
    CANDIDATE_REJECTED_PRE_VALIDATION = "candidate_rejected_pre_validation"
    ADDITIONAL_ITERATION_NEEDED = "additional_iteration_needed"
    VALIDATION_EXECUTION_REQUESTED = "validation_execution_requested"
    HUMAN_APPROVAL_REQUIRED = "human_approval_required"
    VALIDATION_PLAN_REFINEMENT_REQUESTED = "validation_plan_refinement_requested"
    VALIDATION_PLANNING_FAILED = "validation_planning_failed"
    APPROVAL_GRANTED = "approval_granted"
    APPROVAL_DENIED = "approval_denied"
    APPROVAL_TIMED_OUT_OR_CANCELLED = "approval_timed_out_or_cancelled"
    MEASUREMENT_REQUESTED = "measurement_requested"
    VALIDATION_RESULTS_INCONCLUSIVE = "validation_results_inconclusive"
    VALIDATION_EXECUTION_FAILED = "validation_execution_failed"
    SCORE_UPDATE_REQUESTED = "score_update_requested"
    MEASUREMENT_INSUFFICIENT_FOR_DECISION = "measurement_insufficient_for_decision"
    MEASUREMENT_PROCESSING_FAILED = "measurement_processing_failed"
    ACCEPTANCE_THRESHOLD_MET = "acceptance_threshold_met"
    ACCEPTANCE_THRESHOLD_NOT_MET = "acceptance_threshold_not_met"
    SCORE_INCONCLUSIVE = "score_inconclusive"
    BULK_ANALYSIS_REQUESTED = "bulk_analysis_requested"
    SCORE_UPDATE_FAILED = "score_update_failed"
    REFINEMENT_REQUESTED_AFTER_REJECTION = "refinement_requested_after_rejection"
    REJECTION_HANDLING_FAILED = "rejection_handling_failed"
    REPLAN_REQUESTED = "replan_requested"
    ADDITIONAL_COLLECTION_REQUESTED = "additional_collection_requested"
    REGENERATE_HYPOTHESES_REQUESTED = "regenerate_hypotheses_requested"
    REFINEMENT_FAILED = "refinement_failed"
    REPORT_GENERATION_REQUESTED = "report_generation_requested"
    BULK_REPORTING_MODE_REQUESTED = "bulk_reporting_mode_requested"
    POST_ACCEPTANCE_PROCESSING_FAILED = "post_acceptance_processing_failed"
    BULK_REPORT_GENERATION_REQUESTED = "bulk_report_generation_requested"
    BULK_ANALYSIS_FAILED = "bulk_analysis_failed"
    KNOWLEDGE_CAPTURE_REQUESTED = "knowledge_capture_requested"
    REPORT_GENERATION_FAILED = "report_generation_failed"
    WORKFLOW_COMPLETED = "workflow_completed"
    WORKFLOW_TERMINATED = "workflow_terminated"


class ActorType(str, Enum):
    """Actor categories used in workflow events."""

    SYSTEM = "system"
    USER = "user"
    APPROVER = "approver"
    CONNECTOR = "connector"
    SCHEDULER = "scheduler"


class IngestionSource(str, Enum):
    """Controlled raw-intake sources."""

    MANUAL_PROMPT = "manual_prompt"
    TICKET = "ticket"
    ALERT_PAYLOAD = "alert_payload"
    EVENT_NOTIFICATION = "event_notification"
    API = "api"


class SymptomType(str, Enum):
    """Recommended normalized symptom categories."""

    LATENCY_SPIKE = "latency_spike"
    ERROR_RATE_INCREASE = "error_rate_increase"
    TIMEOUT_BURST = "timeout_burst"
    THROUGHPUT_DROP = "throughput_drop"
    AVAILABILITY_LOSS = "availability_loss"
    RESOURCE_SATURATION = "resource_saturation"
    DB_CONTENTION = "db_contention"
    DEPLOYMENT_REGRESSION = "deployment_regression"
    CONFIGURATION_REGRESSION = "configuration_regression"
    DEPENDENCY_DEGRADATION = "dependency_degradation"
    BUSINESS_TRANSACTION_FAILURE = "business_transaction_failure"
    UNKNOWN = "unknown"


class PrimaryMetric(str, Enum):
    """Recommended primary metrics for incident intake and normalization."""

    HTTP_P95_LATENCY_MS = "http_p95_latency_ms"
    HTTP_P99_LATENCY_MS = "http_p99_latency_ms"
    REQUEST_ERROR_RATE = "request_error_rate"
    REQUEST_TIMEOUT_RATE = "request_timeout_rate"
    REQUEST_THROUGHPUT_RPS = "request_throughput_rps"
    AVAILABILITY_PERCENT = "availability_percent"
    CPU_UTILIZATION_PERCENT = "cpu_utilization_percent"
    MEMORY_UTILIZATION_PERCENT = "memory_utilization_percent"
    GC_PAUSE_MS = "gc_pause_ms"
    DB_POOL_WAIT_MS = "db_pool_wait_ms"
    DB_QUERY_LATENCY_MS = "db_query_latency_ms"
    DB_LOCK_WAIT_MS = "db_lock_wait_ms"
    QUEUE_DEPTH = "queue_depth"
    RETRY_RATE = "retry_rate"
    BUSINESS_FAILURE_RATE = "business_failure_rate"
    CUSTOM = "custom"
    UNKNOWN = "unknown"


class BusinessContext(ModelBase):
    """Optional business-domain context attached to an incident."""

    operation_name: str
    error_message: str
    product_domain: Optional[str] = None
    channel: Optional[str] = None


class BusinessKeys(ModelBase):
    """Business identifiers relevant to the incident."""

    pnr_id: Optional[str] = None
    booking_id: Optional[str] = None
    seat_id: Optional[str] = None
    flight_segment_id: Optional[str] = None
    order_id: Optional[str] = None
    transaction_id: Optional[str] = None


class RawIncidentPayload(ModelBase):
    """Permissive raw incident payload for pre-normalization intake."""

    incident_id: str
    service_name: str
    environment: str
    symptom_type: SymptomType = SymptomType.UNKNOWN
    primary_metric: Optional[PrimaryMetric] = None
    suspected_time_window: Optional[TimeWindow] = None
    affected_scope: List[str] = Field(default_factory=list)
    baseline_window_minutes: Optional[int] = Field(default=None, ge=1)
    dependencies: List[str] = Field(default_factory=list)
    investigation_status: Optional[str] = None
    description: str
    business_context: Optional[BusinessContext] = None
    business_keys: Optional[BusinessKeys] = None


class FailureEventPayload(ModelBase):
    """Common failure payload for failed workflow events."""

    error_code: str
    error_message: str
    failed_component: Optional[str] = None
    retryable: bool = False


class IncidentNormalizationRequestedPayload(ModelBase):
    """Payload for the raw incident normalization request."""

    raw_incident: RawIncidentPayload
    ingestion_source: IngestionSource
    ticket_id: Optional[str] = None
    alert_id: Optional[str] = None
    event_source: Optional[str] = None


class PackSelectedPayload(ModelBase):
    """Payload emitted when a troubleshooting pack is selected."""

    problem_type_id: str
    pack_id: str
    pack_version: str
    fit_score: Optional[float] = Field(default=None, ge=0.0, le=1.0)
    selection_reason: Optional[str] = None


class PendingAction(ModelBase):
    """Action awaiting explicit approval."""

    action_id: str
    action_type: str
    target: str
    description: str


class HumanApprovalRequiredPayload(ModelBase):
    """Payload for approval-gated workflow transitions."""

    approval_id: str
    approval_type: str
    pending_action: PendingAction
    justification: str
    risk_summary: Optional[str] = None
    rollback_plan: Optional[str] = None
    validation_plan_ref: Optional[str] = None


class AcceptanceThresholdMetPayload(ModelBase):
    """Payload emitted when a hypothesis is accepted as root cause."""

    accepted_hypothesis_id: str
    scorecard_ref: str
    final_score: float = Field(ge=0.0, le=1.0)
    acceptance_reason: Optional[str] = None
    supporting_evidence_refs: List[str] = Field(default_factory=list)


PayloadT = TypeVar("PayloadT", bound=ModelBase)


class WorkflowEventEnvelope(ModelBase, Generic[PayloadT]):
    """Common workflow event envelope."""

    event_name: WorkflowEventName
    workflow_id: str
    incident_id: str
    timestamp: datetime
    from_state: WorkflowState
    correlation_id: str
    actor_type: ActorType
    actor_id: str
    payload: PayloadT
    causation_id: Optional[str] = None
    tenant_id: Optional[str] = None
    trace_id: Optional[str] = None
    retry_count: Optional[int] = Field(default=None, ge=0)
