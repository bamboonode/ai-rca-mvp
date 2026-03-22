# v2 Event Payload Reference

This document defines the proposed event payload structures for the v2 workflow described in [`state-machine-v2.md`](/Users/georgetsang/git-workspace/ai-rca-mvp/docs/state-machine-v2.md). It is intended to make the state machine implementation-ready by specifying what data each transition event should carry.

## Purpose

Documenting event payloads helps with:

- orchestration implementation
- checkpoint and resume
- audit logging
- test fixture design
- branching decisions
- API and internal contract consistency

## Standard Event Envelope

All workflow events should follow a common envelope.

```json
{
  "event_name": "validation_execution_requested",
  "workflow_id": "wf-20260322-001",
  "incident_id": "INC-100",
  "timestamp": "2026-03-22T09:12:00Z",
  "from_state": "VALIDATION_PLANNED",
  "correlation_id": "corr-8d9f4c",
  "actor_type": "system",
  "actor_id": "workflow_orchestrator",
  "payload": {}
}
```

## Common Envelope Fields

| Field | Required | Description |
| --- | --- | --- |
| `event_name` | Yes | Canonical event identifier from the state machine |
| `workflow_id` | Yes | Unique workflow execution ID |
| `incident_id` | Yes | Incident identifier associated with the workflow |
| `timestamp` | Yes | Event creation timestamp in ISO 8601 format |
| `from_state` | Yes | State from which the event is emitted |
| `correlation_id` | Yes | Trace correlation ID for logs, prompts, and connector calls |
| `actor_type` | Yes | `system`, `user`, `approver`, `connector`, or `scheduler` |
| `actor_id` | Yes | Concrete actor identity such as component name or user ID |
| `payload` | Yes | Event-specific data object |
| `causation_id` | No | Prior event ID that directly caused this event |
| `tenant_id` | No | Tenant or organizational scope if multi-tenant support is added |
| `trace_id` | No | Distributed tracing identifier |
| `retry_count` | No | Retry number for idempotent event handling |

## Common Payload Fragments

These fragments will recur across many events.

### Incident Context

```json
{
  "incident_contract": {
    "incident_id": "INC-100",
    "service_name": "reservation-api",
    "environment": "production",
    "symptom_type": "latency_spike",
    "primary_metric": "http_p95_latency_ms"
  }
}
```

### Evidence Reference

```json
{
  "raw_evidence_refs": ["raw-001", "raw-002"],
  "sanitized_evidence_refs": ["san-001", "san-002"],
  "evidence_record_count": 4
}
```

### Failure Detail

```json
{
  "error_code": "SANITIZATION_POLICY_VIOLATION",
  "error_message": "forbidden sensitive data remains after sanitization",
  "failed_component": "sanitization_engine",
  "retryable": false
}
```

### Approval Detail

```json
{
  "approval_id": "apr-001",
  "approval_type": "interventional_validation",
  "requested_by": "workflow_orchestrator",
  "requested_action_id": "validation-step-3"
}
```

## Event Catalog

| Event | Required Payload Fields | Optional Payload Fields | Produced By | Consumed By |
| --- | --- | --- | --- | --- |
| `incident_normalization_requested` | `raw_incident`, `ingestion_source` | `ticket_id`, `alert_id`, `event_source` | Intake API or ingestion adapter | Planner or normalization component |
| `incident_normalization_failed` | `error_code`, `error_message`, `failed_fields` | `raw_incident_excerpt` | Normalization component | Orchestrator, audit logger |
| `planning_requested` | `incident_contract` | `prior_iteration`, `planning_hints` | Orchestrator | Planner component |
| `planning_failed` | `error_code`, `error_message` | `incident_contract` | Planner component | Orchestrator, audit logger |
| `data_collection_started` | `incident_contract`, `investigation_plan` | `connector_targets`, `collection_budget` | Orchestrator | Connector layer |
| `data_collection_failed` | `error_code`, `error_message`, `failed_connectors` | `partial_evidence_refs` | Connector layer | Orchestrator, audit logger |
| `sanitization_started` | `raw_evidence_refs`, `policy_version` | `classification_hints` | Orchestrator | Sanitization engine |
| `sanitization_policy_violation_detected` | `error_code`, `error_message`, `violations` | `raw_evidence_refs`, `sanitized_evidence_refs` | Sanitization engine | Orchestrator, audit logger |
| `use_case_identification_requested` | `incident_contract`, `sanitized_evidence_refs` | `candidate_use_cases`, `selection_mode` | Orchestrator | Problem use case registry |
| `pack_selected` | `problem_type_id`, `pack_id`, `pack_version` | `fit_score`, `selection_reason` | Problem use case registry | Pack loader, orchestrator |
| `no_pack_required` | `selection_reason` | `candidate_use_cases` | Problem use case registry | Orchestrator |
| `use_case_resolution_failed` | `error_code`, `error_message` | `candidate_use_cases` | Problem use case registry | Orchestrator, audit logger |
| `evidence_summarization_requested` | `incident_contract`, `sanitized_evidence_refs` | `pack_id`, `summary_scope` | Orchestrator | Analyst component |
| `evidence_summarization_failed` | `error_code`, `error_message` | `sanitized_evidence_refs` | Analyst component | Orchestrator, audit logger |
| `anomaly_extraction_requested` | `evidence_summary_ref` | `ranking_rules`, `pack_id` | Orchestrator | Analyst component |
| `anomaly_extraction_failed` | `error_code`, `error_message` | `evidence_summary_ref` | Analyst component | Orchestrator, audit logger |
| `hypothesis_generation_requested` | `incident_contract`, `evidence_summary_ref` | `anomaly_refs`, `pack_id`, `max_hypotheses`, `min_hypotheses` | Orchestrator | Hypothesis component |
| `hypothesis_generation_failed` | `error_code`, `error_message` | `evidence_summary_ref`, `anomaly_refs` | Hypothesis component | Orchestrator, audit logger |
| `hypothesis_ranking_requested` | `hypothesis_refs`, `sanitized_evidence_refs` | `pack_id`, `ranking_hints`, `risk_model` | Orchestrator | Scoring or ranking component |
| `hypothesis_set_refinement_requested` | `hypothesis_refs`, `refinement_reason` | `missing_evidence`, `contradictions` | Ranking or orchestrator | Orchestrator |
| `hypothesis_ranking_failed` | `error_code`, `error_message` | `hypothesis_refs` | Ranking component | Orchestrator, audit logger |
| `validation_planning_requested` | `ranked_hypothesis_refs` | `max_validations`, `pack_id`, `risk_constraints` | Orchestrator | Validator component |
| `candidate_rejected_pre_validation` | `hypothesis_id`, `rejection_reason` | `ranking_summary_ref` | Ranking component | Orchestrator |
| `additional_iteration_needed` | `iteration_reason` | `missing_evidence`, `contradictions`, `candidate_hypotheses` | Ranking component | Orchestrator |
| `validation_execution_requested` | `validation_plan_refs` | `approved_actions`, `execution_mode` | Orchestrator | Validator and connector layer |
| `human_approval_required` | `approval_id`, `approval_type`, `pending_action`, `justification` | `risk_summary`, `rollback_plan`, `validation_plan_ref` | Validator or policy engine | Human approver, orchestrator |
| `validation_plan_refinement_requested` | `validation_plan_refs`, `refinement_reason` | `information_gain_assessment` | Validator component | Orchestrator |
| `validation_planning_failed` | `error_code`, `error_message` | `ranked_hypothesis_refs` | Validator component | Orchestrator, audit logger |
| `approval_granted` | `approval_id`, `approved_by`, `pending_action_id` | `approval_comment`, `expires_at` | Human approver | Orchestrator |
| `approval_denied` | `approval_id`, `denied_by`, `pending_action_id` | `denial_reason`, `approval_comment` | Human approver | Orchestrator |
| `approval_timed_out_or_cancelled` | `approval_id`, `pending_action_id`, `timeout_or_cancel_reason` | `timeout_at` | Scheduler or approval service | Orchestrator |
| `measurement_requested` | `validation_result_refs` | `baseline_window`, `comparison_strategy` | Orchestrator | Measurement component |
| `validation_results_inconclusive` | `validation_result_refs`, `reason` | `observed_contradictions`, `additional_data_needed` | Validator component | Orchestrator |
| `validation_execution_failed` | `error_code`, `error_message` | `validation_plan_refs`, `partial_result_refs` | Validator or connector layer | Orchestrator, audit logger |
| `score_update_requested` | `hypothesis_refs`, `validation_result_refs`, `measurement_refs` | `acceptance_threshold`, `scoring_weights` | Orchestrator | Scoring engine |
| `measurement_insufficient_for_decision` | `measurement_refs`, `reason` | `required_follow_up_data` | Measurement component | Orchestrator |
| `measurement_processing_failed` | `error_code`, `error_message` | `validation_result_refs` | Measurement component | Orchestrator, audit logger |
| `acceptance_threshold_met` | `accepted_hypothesis_id`, `scorecard_ref`, `final_score` | `acceptance_reason`, `supporting_evidence_refs` | Scoring engine | Orchestrator, reporter |
| `acceptance_threshold_not_met` | `hypothesis_id`, `scorecard_ref`, `final_score` | `rejection_reason`, `contradictions` | Scoring engine | Orchestrator |
| `score_inconclusive` | `scorecard_ref`, `reason` | `follow_up_actions`, `required_evidence` | Scoring engine | Orchestrator |
| `bulk_analysis_requested` | `occurrence_refs`, `accepted_hypothesis_id` | `clustering_strategy`, `grouping_keys` | Orchestrator | Bulk analysis engine |
| `score_update_failed` | `error_code`, `error_message` | `score_inputs` | Scoring engine | Orchestrator, audit logger |
| `refinement_requested_after_rejection` | `rejected_hypothesis_id`, `rejection_reason` | `new_priorities`, `follow_up_queries` | Orchestrator | Planner or orchestrator |
| `rejection_handling_failed` | `error_code`, `error_message` | `rejected_hypothesis_id` | Orchestrator | Audit logger |
| `replan_requested` | `iteration_number`, `refinement_reason` | `previous_plan_ref`, `new_constraints` | Orchestrator | Planner component |
| `additional_collection_requested` | `investigation_plan`, `additional_queries` | `partial_evidence_refs` | Orchestrator | Connector layer |
| `regenerate_hypotheses_requested` | `evidence_summary_ref` | `anomaly_refs`, `refinement_reason` | Orchestrator | Hypothesis component |
| `refinement_failed` | `error_code`, `error_message` | `iteration_number` | Orchestrator | Audit logger |
| `report_generation_requested` | `accepted_hypothesis_id`, `scorecard_ref`, `validation_result_refs` | `bulk_summary_ref`, `report_template_id` | Orchestrator | Reporter component |
| `bulk_reporting_mode_requested` | `bulk_summary_ref`, `accepted_hypothesis_id` | `grouping_metadata` | Orchestrator | Bulk analysis engine or reporter |
| `post_acceptance_processing_failed` | `error_code`, `error_message` | `accepted_hypothesis_id` | Orchestrator | Audit logger |
| `bulk_report_generation_requested` | `bulk_summary_ref`, `report_context` | `accepted_hypothesis_id` | Bulk analysis engine | Reporter component |
| `bulk_analysis_failed` | `error_code`, `error_message` | `occurrence_refs`, `partial_cluster_refs` | Bulk analysis engine | Orchestrator, audit logger |
| `knowledge_capture_requested` | `report_ref` | `knowledge_base_target`, `artifact_type` | Orchestrator | Reporter or knowledge-capture component |
| `report_generation_failed` | `error_code`, `error_message` | `report_context` | Reporter component | Orchestrator, audit logger |
| `workflow_completed` | `final_report_ref`, `knowledge_artifact_ref` | `completion_summary` | Orchestrator | Audit logger, external consumers |
| `workflow_terminated` | `terminal_reason`, `failure_ref` | `last_successful_state` | Orchestrator | Audit logger, external consumers |

## `incident_normalization_requested` Field Definitions

The `incident_normalization_requested` event is the raw intake event, so its payload should be more permissive than the normalized Incident Contract.

Important distinction:

- In the raw intake event payload, `primary_metric` should be optional.
- In the normalized Incident Contract, `primary_metric` should be required to satisfy SRS v2 FR-2.
- If `primary_metric` is missing in raw intake, normalization should either infer it or populate a placeholder and record that choice in `inferred_fields`.

### Recommended `ingestion_source` Values

These values align with SRS v2 FR-1 and should be treated as a controlled vocabulary.

| Value | Meaning |
| --- | --- |
| `manual_prompt` | Manually entered incident description from an operator or engineer |
| `ticket` | Incident originated from a ticketing system |
| `alert_payload` | Incident originated from a monitoring or alerting payload |
| `event_notification` | Incident originated from an event bus or notification source |
| `api` | Incident was submitted directly through the RCA API |

### Recommended `symptom_type` Values

These are recommended controlled values for the raw incident and normalized contract. They can be extended, but using a controlled vocabulary will make use-case matching and pack selection much more reliable.

| Value | Meaning |
| --- | --- |
| `latency_spike` | Response time increased significantly |
| `error_rate_increase` | Error rate rose above baseline |
| `timeout_burst` | Timeout failures increased sharply |
| `throughput_drop` | Request or transaction volume fell unexpectedly |
| `availability_loss` | Service became unavailable or partially unavailable |
| `resource_saturation` | CPU, memory, thread, queue, or connection resources became constrained |
| `db_contention` | Database waits, locks, or query contention became a primary symptom |
| `deployment_regression` | Symptoms started after a deployment or rollout |
| `configuration_regression` | Symptoms started after a configuration change |
| `dependency_degradation` | A downstream dependency degraded and affected the service |
| `business_transaction_failure` | Business transactions failed even if infrastructure signals were secondary |
| `unknown` | Symptom is not yet known at intake time and must be inferred later |

### Recommended `primary_metric` Values

`primary_metric` should represent the main signal the incident is centered on. This field should be optional at raw intake and required after normalization.

Suggested values:

| Value | Meaning |
| --- | --- |
| `http_p95_latency_ms` | p95 HTTP latency in milliseconds |
| `http_p99_latency_ms` | p99 HTTP latency in milliseconds |
| `request_error_rate` | Request error ratio or percentage |
| `request_timeout_rate` | Timeout ratio or percentage |
| `request_throughput_rps` | Request throughput in requests per second |
| `availability_percent` | Availability or success percentage |
| `cpu_utilization_percent` | CPU usage percentage |
| `memory_utilization_percent` | Memory usage percentage |
| `gc_pause_ms` | Garbage collection pause duration |
| `db_pool_wait_ms` | Database connection-pool wait time |
| `db_query_latency_ms` | Database query latency |
| `db_lock_wait_ms` | Database lock wait duration |
| `queue_depth` | Queue backlog depth |
| `retry_rate` | Retry frequency or ratio |
| `business_failure_rate` | Failure ratio for business transactions |
| `custom` | A configured custom metric not covered by the standard list |
| `unknown` | Metric is not known at intake time and must be inferred later |

### Field Requirement Matrix for Raw Intake Payload

This matrix is for the `payload.raw_incident` object inside `incident_normalization_requested`.

| Field | Mandatory in Raw Intake Event | Mandatory in Normalized Incident Contract | Notes |
| --- | --- | --- | --- |
| `incident_id` | Yes | Yes | Stable incident identifier |
| `service_name` | Yes | Yes | Target system or service under investigation |
| `environment` | Yes | Yes | Examples: `production`, `staging`, `dev` |
| `ingestion_source` | Yes | No | Event-level field, not part of the normalized contract itself |
| `symptom_type` | Yes | Yes | Use controlled values where possible; `unknown` is acceptable at intake |
| `primary_metric` | No | Yes | If missing at intake, infer it during normalization and mark in `inferred_fields` |
| `suspected_time_window` | No | Yes | May be inferred from alert time, ticket timestamps, or event metadata |
| `affected_scope` | No | Yes | May be inferred if not supplied explicitly |
| `baseline_window_minutes` | No | Yes | Can default from policy or service profile |
| `dependencies` | No | Yes | May be an empty list if unknown |
| `investigation_status` | No | Yes | Can default to `received` at intake |
| `description` | Yes | No | Raw human-readable incident description before sanitization |
| `description_summary` | No | Yes | Produced during normalization from sanitized description |
| `inferred_fields` | No | Yes | Produced during normalization |

### Recommended Normalization Rules

If raw intake omits one of the later-required fields:

- `primary_metric`: infer from alert payload, symptom type, or service defaults; otherwise set `unknown` and add `primary_metric` to `inferred_fields`
- `symptom_type`: infer from intake source and description patterns; otherwise set `unknown`
- `suspected_time_window`: infer from alert or ticket timestamps
- `affected_scope`: infer from service name, labels, or impacted components in the intake
- `baseline_window_minutes`: default from configuration
- `dependencies`: allow empty list when unknown

## Recommended Payload Schemas for Key Events

### `incident_normalization_requested`

```json
{
  "event_name": "incident_normalization_requested",
  "workflow_id": "wf-20260322-001",
  "incident_id": "INC-100",
  "timestamp": "2026-03-22T08:52:00Z",
  "from_state": "INCIDENT_RECEIVED",
  "correlation_id": "corr-001",
  "actor_type": "system",
  "actor_id": "intake_api",
  "payload": {
    "ingestion_source": "api",
    "raw_incident": {
      "incident_id": "INC-100",
      "service_name": "reservation-api",
      "environment": "production",
      "symptom_type": "latency_spike",
      "primary_metric": "http_p95_latency_ms",
      "description": "Customer alice@example.com reported timeout for ACC-9912"
    }
  }
}
```

### `pack_selected`

```json
{
  "event_name": "pack_selected",
  "workflow_id": "wf-20260322-001",
  "incident_id": "INC-100",
  "timestamp": "2026-03-22T09:00:00Z",
  "from_state": "PROBLEM_USE_CASE_IDENTIFIED",
  "correlation_id": "corr-001",
  "actor_type": "system",
  "actor_id": "problem_use_case_registry",
  "payload": {
    "problem_type_id": "db-connection-saturation",
    "pack_id": "pack-db-saturation-v1",
    "pack_version": "1.0.0",
    "fit_score": 0.91,
    "selection_reason": "Matched latency spike plus database wait and timeout evidence"
  }
}
```

### `human_approval_required`

```json
{
  "event_name": "human_approval_required",
  "workflow_id": "wf-20260322-001",
  "incident_id": "INC-100",
  "timestamp": "2026-03-22T09:11:00Z",
  "from_state": "VALIDATION_PLANNED",
  "correlation_id": "corr-001",
  "actor_type": "system",
  "actor_id": "policy_engine",
  "payload": {
    "approval_id": "apr-001",
    "approval_type": "interventional_validation",
    "pending_action": {
      "action_id": "validation-step-3",
      "action_type": "feature_flag_toggle",
      "target": "reservation-api-canary",
      "description": "Reduce feature scope for canary cohort"
    },
    "justification": "Observational checks were inconclusive; low-risk canary validation proposed",
    "risk_summary": "Low operational risk with rollback available",
    "rollback_plan": "Re-enable the feature flag within 5 minutes if error rate increases"
  }
}
```

### `acceptance_threshold_met`

```json
{
  "event_name": "acceptance_threshold_met",
  "workflow_id": "wf-20260322-001",
  "incident_id": "INC-100",
  "timestamp": "2026-03-22T09:18:00Z",
  "from_state": "SCORE_UPDATED",
  "correlation_id": "corr-001",
  "actor_type": "system",
  "actor_id": "scoring_engine",
  "payload": {
    "accepted_hypothesis_id": "H1",
    "scorecard_ref": "score-001",
    "final_score": 0.84,
    "acceptance_reason": "Validation confirmation and cross-source evidence exceeded threshold",
    "supporting_evidence_refs": ["san-001", "san-003", "val-002", "meas-001"]
  }
}
```

### `workflow_terminated`

```json
{
  "event_name": "workflow_terminated",
  "workflow_id": "wf-20260322-001",
  "incident_id": "INC-100",
  "timestamp": "2026-03-22T09:05:00Z",
  "from_state": "FAILED",
  "correlation_id": "corr-001",
  "actor_type": "system",
  "actor_id": "workflow_orchestrator",
  "payload": {
    "terminal_reason": "sanitization_policy_violation",
    "failure_ref": "err-001",
    "last_successful_state": "DATA_COLLECTED"
  }
}
```

## Design Recommendations

- Keep event payloads reference-oriented rather than embedding large evidence blobs. Prefer IDs like `sanitized_evidence_refs` over full payload copies.
- Persist `approval_id`, `pending_action`, and resume context for `WAITING_FOR_HUMAN_APPROVAL`.
- Use explicit `error_code` values for all failure events so retries and dashboards can classify them consistently.
- Include `pack_id` and `pack_version` wherever pack-driven behavior affects a decision, so RCA outputs remain traceable.
- Make payloads forward-compatible by allowing optional metadata sections such as `risk_summary`, `selection_reason`, and `information_gain_assessment`.

## Business-Domain RCA Example

The event model must support incidents where the visible failure happens in one business operation, but the root cause was created by an earlier failure in a related operation.

Example scenario:

- current failing operation: `create_pnr`
- visible error message: `assign seat failed`
- actual root cause: an earlier `modify_pnr` or `cancel_pnr` on a different PNR failed to release the seat, leaving seat inventory in an inconsistent state

This kind of RCA requires the workflow to correlate business entities and business operations across multiple transactions, not just technical metrics and logs.

### Why This Matters

For this scenario, the workflow must preserve and correlate:

- `operation_name`
- `error_message`
- `pnr_id`
- `booking_id`
- `seat_id`
- `flight_segment_id`
- transaction or correlation IDs
- related upstream or downstream business operations

Sensitive business identifiers should be sanitized with stable aliases so the system can still detect that the same seat or PNR appears across multiple events.

### Example `incident_normalization_requested` Payload

```json
{
  "event_name": "incident_normalization_requested",
  "workflow_id": "wf-20260322-042",
  "incident_id": "INC-2401",
  "timestamp": "2026-03-22T10:15:00Z",
  "from_state": "INCIDENT_RECEIVED",
  "correlation_id": "corr-pnr-001",
  "actor_type": "system",
  "actor_id": "intake_api",
  "payload": {
    "ingestion_source": "api",
    "raw_incident": {
      "incident_id": "INC-2401",
      "service_name": "pnr-booking-service",
      "environment": "production",
      "symptom_type": "business_transaction_failure",
      "primary_metric": "business_failure_rate",
      "description": "Create PNR failed with error assign seat failed",
      "suspected_time_window": {
        "start": "2026-03-22T10:00:00Z",
        "end": "2026-03-22T10:10:00Z"
      },
      "business_context": {
        "operation_name": "create_pnr",
        "error_message": "assign seat failed",
        "product_domain": "air_reservation",
        "channel": "web"
      },
      "business_keys": {
        "pnr_id": "ABC123",
        "booking_id": "BKG789",
        "seat_id": "12A",
        "flight_segment_id": "SEG456"
      }
    }
  }
}
```

### Example Sanitized Business Correlation View

After sanitization, the evidence and downstream events should use stable aliases like:

```json
{
  "business_context": {
    "operation_name": "create_pnr",
    "error_message": "assign seat failed",
    "product_domain": "air_reservation"
  },
  "business_keys": {
    "pnr_id": "[PNR_ID_001]",
    "booking_id": "[BOOKING_ID_001]",
    "seat_id": "[SEAT_ID_014]",
    "flight_segment_id": "[FLIGHT_SEGMENT_ID_003]"
  },
  "related_operations": [
    {
      "operation_name": "modify_pnr",
      "pnr_id": "[PNR_ID_002]",
      "seat_id": "[SEAT_ID_014]",
      "outcome": "failed_release"
    },
    {
      "operation_name": "cancel_pnr",
      "pnr_id": "[PNR_ID_003]",
      "seat_id": "[SEAT_ID_014]",
      "outcome": "release_not_confirmed"
    }
  ]
}
```

### Event-Payload Implications

To support this scenario well, these events should carry business-domain context:

| Event | Business-Domain Fields That Matter |
| --- | --- |
| `incident_normalization_requested` | `business_context`, `business_keys`, `operation_name`, `error_message` |
| `use_case_identification_requested` | sanitized business entity refs, product domain, related operation patterns |
| `pack_selected` | business problem type such as `pnr_seat_release_failure` |
| `evidence_summarization_requested` | business transaction history refs and correlation rules |
| `anomaly_extraction_requested` | anomalies tied to `seat_id`, `pnr_id`, or `flight_segment_id` |
| `hypothesis_generation_requested` | candidate business causal chains across operations |
| `validation_planning_requested` | checks for seat-state divergence, failed release, or compensating-transaction gaps |
| `acceptance_threshold_met` | supporting business evidence refs, not just infrastructure evidence refs |

### Example Business-Aware Troubleshooting Pack

A pack for this scenario could define:

- `problem_type_id`: `pnr_seat_assignment_failure_due_to_unreleased_inventory`
- relevant operations:
  - `create_pnr`
  - `modify_pnr`
  - `cancel_pnr`
- relevant entities:
  - `pnr_id`
  - `seat_id`
  - `flight_segment_id`
- trigger phrases:
  - `assign seat failed`
  - `seat unavailable`
  - `seat assignment conflict`
- correlation rules:
  - find earlier failed seat-release operations for the same `seat_id`
  - compare seat inventory state with booking or PNR state
  - detect missing compensating release after `modify_pnr` or `cancel_pnr`
- candidate hypotheses:
  - failed seat release on prior transaction
  - stale seat inventory cache
  - duplicate seat ownership
  - compensating transaction failure

### Validation Examples

Validation for this scenario should usually be observational first:

- find whether the same sanitized `seat_id` appears in earlier failed `modify_pnr` or `cancel_pnr` flows
- confirm whether seat inventory remained unavailable without a successful release event
- compare business state in booking records against inventory state
- confirm temporal precedence: release failure before assignment failure

This example is a good illustration of why the v2 workflow needs both business-aware troubleshooting packs and stable tokenized business identifiers.

## Suggested Next Step

The next natural follow-up is to convert this document into Pydantic event models, for example:

- `WorkflowEventEnvelope`
- `IncidentNormalizationRequestedPayload`
- `PackSelectedPayload`
- `HumanApprovalRequiredPayload`
- `AcceptanceThresholdMetPayload`
- `FailureEventPayload`

That would let the orchestrator, audit layer, and tests all share the same event contracts.
