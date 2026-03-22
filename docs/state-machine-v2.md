# v2 State Machine Reference

This document captures a practical v2 state-machine proposal derived from [`docs/blueprints/ai-rca-blueprint-v2.yaml`](/Users/georgetsang/git-workspace/ai-rca-mvp/docs/blueprints/ai-rca-blueprint-v2.yaml) and aligned to the functional requirements in [`docs/ai-rca-srs-v2.md`](/Users/georgetsang/git-workspace/ai-rca-mvp/docs/ai-rca-srs-v2.md).

## Transition Graph

```text
INCIDENT_RECEIVED
  -> INCIDENT_NORMALIZED
  -> FAILED

INCIDENT_NORMALIZED
  -> PLAN_CREATED
  -> FAILED

PLAN_CREATED
  -> DATA_COLLECTED
  -> FAILED

DATA_COLLECTED
  -> DATA_SANITIZED
  -> FAILED

DATA_SANITIZED
  -> PROBLEM_USE_CASE_IDENTIFIED
  -> FAILED

PROBLEM_USE_CASE_IDENTIFIED
  -> TROUBLESHOOTING_PACK_LOADED
  -> EVIDENCE_SUMMARIZED
  -> FAILED

TROUBLESHOOTING_PACK_LOADED
  -> EVIDENCE_SUMMARIZED
  -> FAILED

EVIDENCE_SUMMARIZED
  -> ANOMALIES_IDENTIFIED
  -> HYPOTHESES_GENERATED
  -> FAILED

ANOMALIES_IDENTIFIED
  -> HYPOTHESES_GENERATED
  -> FAILED

HYPOTHESES_GENERATED
  -> HYPOTHESES_RANKED
  -> LOOP_REFINED
  -> FAILED

HYPOTHESES_RANKED
  -> VALIDATION_PLANNED
  -> ROOT_CAUSE_REJECTED
  -> LOOP_REFINED
  -> FAILED

VALIDATION_PLANNED
  -> VALIDATION_EXECUTED
  -> WAITING_FOR_HUMAN_APPROVAL
  -> LOOP_REFINED
  -> FAILED

WAITING_FOR_HUMAN_APPROVAL
  -> VALIDATION_EXECUTED
  -> LOOP_REFINED
  -> FAILED

VALIDATION_EXECUTED
  -> MEASUREMENT_COMPLETED
  -> LOOP_REFINED
  -> FAILED

MEASUREMENT_COMPLETED
  -> SCORE_UPDATED
  -> LOOP_REFINED
  -> FAILED

SCORE_UPDATED
  -> ROOT_CAUSE_ACCEPTED
  -> ROOT_CAUSE_REJECTED
  -> LOOP_REFINED
  -> BULK_ANALYSIS_COMPLETED
  -> FAILED

ROOT_CAUSE_REJECTED
  -> LOOP_REFINED
  -> FAILED

LOOP_REFINED
  -> PLAN_CREATED
  -> DATA_COLLECTED
  -> HYPOTHESES_GENERATED
  -> FAILED

ROOT_CAUSE_ACCEPTED
  -> REPORT_GENERATED
  -> BULK_ANALYSIS_COMPLETED
  -> FAILED

BULK_ANALYSIS_COMPLETED
  -> REPORT_GENERATED
  -> FAILED

REPORT_GENERATED
  -> KNOWLEDGE_CAPTURED
  -> FAILED

KNOWLEDGE_CAPTURED
  -> terminal

FAILED
  -> terminal
```

## Transition Table

| From State | Event | Action | To State | Description |
| --- | --- | --- | --- | --- |
| `INCIDENT_RECEIVED` | `incident_normalization_requested` | Parse intake payload, infer missing fields where possible, and build the incident contract | `INCIDENT_NORMALIZED` | Convert incoming incident data into a structured incident contract and mark inferred fields |
| `INCIDENT_RECEIVED` | `incident_normalization_failed` | Record intake failure reason and terminate processing | `FAILED` | Intake is invalid, incomplete beyond tolerance, or cannot be parsed |
| `INCIDENT_NORMALIZED` | `planning_requested` | Build the initial investigation plan, data-source scope, constraints, and guardrails | `PLAN_CREATED` | Create the first investigation plan from the normalized incident |
| `INCIDENT_NORMALIZED` | `planning_failed` | Record planning failure and stop the workflow | `FAILED` | Planning prerequisites are missing or normalization output is unusable |
| `PLAN_CREATED` | `data_collection_started` | Execute evidence retrieval against metrics, logs, and database connectors | `DATA_COLLECTED` | Collect the first round of raw evidence |
| `PLAN_CREATED` | `data_collection_failed` | Capture connector or planning execution errors and terminate | `FAILED` | Collection cannot start because required connectors or plan inputs are unavailable |
| `DATA_COLLECTED` | `sanitization_started` | Transform raw evidence into sanitized evidence and persist it separately | `DATA_SANITIZED` | Move raw evidence into the sanitization pipeline before any AI reasoning |
| `DATA_COLLECTED` | `sanitization_failed` | Capture sanitization-prep or raw evidence processing failure | `FAILED` | Collected evidence is malformed or collection fatally fails |
| `DATA_SANITIZED` | `use_case_identification_requested` | Evaluate sanitized incident and evidence against the problem-use-case registry | `PROBLEM_USE_CASE_IDENTIFIED` | Identify the best-fit problem use case before pack loading |
| `DATA_SANITIZED` | `sanitization_policy_violation_detected` | Record forbidden-data violation and terminate | `FAILED` | Sanitization fails or forbidden data remains |
| `PROBLEM_USE_CASE_IDENTIFIED` | `pack_selected` | Load and validate the troubleshooting pack for the selected problem type | `TROUBLESHOOTING_PACK_LOADED` | Load the matching troubleshooting pack for case-specific logic |
| `PROBLEM_USE_CASE_IDENTIFIED` | `no_pack_required` | Continue with default summarization logic without pack customization | `EVIDENCE_SUMMARIZED` | Continue without a pack when no pack is required or none matches confidently |
| `PROBLEM_USE_CASE_IDENTIFIED` | `use_case_resolution_failed` | Capture use-case matching or pack lookup failure and terminate | `FAILED` | Use-case resolution or pack selection encounters a hard error |
| `TROUBLESHOOTING_PACK_LOADED` | `evidence_summarization_requested` | Summarize sanitized evidence using pack-specific entities, keys, and rules | `EVIDENCE_SUMMARIZED` | Summarize evidence using pack-specific entities, keys, and correlation rules |
| `TROUBLESHOOTING_PACK_LOADED` | `pack_validation_failed` | Record invalid or incompatible pack configuration and terminate | `FAILED` | Pack is invalid, incompatible, or incomplete |
| `EVIDENCE_SUMMARIZED` | `anomaly_extraction_requested` | Extract structured anomalies from the evidence summary and timeline | `ANOMALIES_IDENTIFIED` | Promote anomalies to a first-class workflow artifact |
| `EVIDENCE_SUMMARIZED` | `hypothesis_generation_requested` | Use the summary directly as input to hypothesis generation | `HYPOTHESES_GENERATED` | Allow a simplified path where summary feeds hypotheses directly |
| `EVIDENCE_SUMMARIZED` | `evidence_summarization_failed` | Capture summarization failure and terminate | `FAILED` | Summary generation fails schema or processing requirements |
| `ANOMALIES_IDENTIFIED` | `hypothesis_generation_requested` | Generate competing root-cause hypotheses from ranked anomalies and summary context | `HYPOTHESES_GENERATED` | Use ranked anomalies as inputs for competing root-cause hypotheses |
| `ANOMALIES_IDENTIFIED` | `anomaly_extraction_failed` | Record anomaly processing failure and terminate | `FAILED` | Anomaly extraction output is invalid or unusable |
| `HYPOTHESES_GENERATED` | `hypothesis_ranking_requested` | Score and order candidate hypotheses using evidence strength, risk, and pack hints | `HYPOTHESES_RANKED` | Rank competing hypotheses before validation planning |
| `HYPOTHESES_GENERATED` | `hypothesis_set_refinement_requested` | Refine assumptions, evidence priorities, or generation inputs | `LOOP_REFINED` | Regenerate after finding low-quality or insufficient hypotheses |
| `HYPOTHESES_GENERATED` | `hypothesis_generation_failed` | Record reasoning failure and terminate | `FAILED` | Hypothesis generation fails entirely |
| `HYPOTHESES_RANKED` | `validation_planning_requested` | Build validation plans for the top-ranked hypotheses | `VALIDATION_PLANNED` | Create validation plans for the highest-priority hypotheses |
| `HYPOTHESES_RANKED` | `candidate_rejected_pre_validation` | Reject the leading hypothesis before validation and record the rationale | `ROOT_CAUSE_REJECTED` | Reject the leading candidate immediately if ranking shows it does not meet minimum plausibility |
| `HYPOTHESES_RANKED` | `additional_iteration_needed` | Refine the investigation based on ranking gaps or contradictions | `LOOP_REFINED` | Ranking reveals missing evidence or the need to revisit earlier assumptions |
| `HYPOTHESES_RANKED` | `hypothesis_ranking_failed` | Record ranking failure and terminate | `FAILED` | Ranking or score preparation fails |
| `VALIDATION_PLANNED` | `validation_execution_requested` | Run observational validations and approved low-risk actions | `VALIDATION_EXECUTED` | Execute the planned validations |
| `VALIDATION_PLANNED` | `human_approval_required` | Persist pending action details and pause for approval | `WAITING_FOR_HUMAN_APPROVAL` | Pause because an intervention or risky action requires explicit approval |
| `VALIDATION_PLANNED` | `validation_plan_refinement_requested` | Rework the validation plan based on low information gain or missing evidence | `LOOP_REFINED` | Validation plan shows evidence gaps or poor information gain |
| `VALIDATION_PLANNED` | `validation_planning_failed` | Record planning or policy failure and terminate | `FAILED` | Validation planning fails or violates policy |
| `WAITING_FOR_HUMAN_APPROVAL` | `approval_granted` | Resume the pending validation or intervention workflow | `VALIDATION_EXECUTED` | Resume once approval is granted |
| `WAITING_FOR_HUMAN_APPROVAL` | `approval_denied` | Abandon the pending action and refine the investigation path | `LOOP_REFINED` | Approval is denied, so the workflow must choose another path |
| `WAITING_FOR_HUMAN_APPROVAL` | `approval_timed_out_or_cancelled` | Mark the paused workflow as failed | `FAILED` | Approval times out or the process is cancelled |
| `VALIDATION_EXECUTED` | `measurement_requested` | Collect and compare validation results against baseline and incident windows | `MEASUREMENT_COMPLETED` | Capture the results and compare incident, baseline, and post-check behavior |
| `VALIDATION_EXECUTED` | `validation_results_inconclusive` | Route back into investigation refinement with validation learnings | `LOOP_REFINED` | Validation produces ambiguous or conflicting results |
| `VALIDATION_EXECUTED` | `validation_execution_failed` | Record validation execution error and terminate | `FAILED` | Validation run errors or policy checks fail mid-execution |
| `MEASUREMENT_COMPLETED` | `score_update_requested` | Calculate updated hypothesis scores from evidence and validation results | `SCORE_UPDATED` | Convert measured validation outcomes into updated confidence and score components |
| `MEASUREMENT_COMPLETED` | `measurement_insufficient_for_decision` | Route back to refinement with measurement gaps | `LOOP_REFINED` | Measurements are insufficient or require more collection |
| `MEASUREMENT_COMPLETED` | `measurement_processing_failed` | Record measurement failure and terminate | `FAILED` | Measurement output is missing, invalid, or contradictory beyond tolerance |
| `SCORE_UPDATED` | `acceptance_threshold_met` | Accept the leading hypothesis as the root cause | `ROOT_CAUSE_ACCEPTED` | A hypothesis meets acceptance thresholds and becomes the RCA |
| `SCORE_UPDATED` | `acceptance_threshold_not_met` | Reject the tested candidate and record the reason | `ROOT_CAUSE_REJECTED` | The tested candidate fails the acceptance criteria |
| `SCORE_UPDATED` | `score_inconclusive` | Send the workflow back for another iteration | `LOOP_REFINED` | Scores are inconclusive, so the workflow iterates |
| `SCORE_UPDATED` | `bulk_analysis_requested` | Aggregate recurring-incident results and compute group-level findings | `BULK_ANALYSIS_COMPLETED` | For recurring incidents, group-level scoring and clustering finish here |
| `SCORE_UPDATED` | `score_update_failed` | Record scoring failure and terminate | `FAILED` | Score calculation or threshold evaluation fails |
| `ROOT_CAUSE_REJECTED` | `refinement_requested_after_rejection` | Feed rejected-hypothesis learnings into the next iteration | `LOOP_REFINED` | Feed rejection findings back into the next iteration |
| `ROOT_CAUSE_REJECTED` | `rejection_handling_failed` | Record rejection-handling failure or budget exhaustion | `FAILED` | Rejection handling itself fails or the workflow budget is exhausted |
| `LOOP_REFINED` | `replan_requested` | Rebuild the investigation plan with updated scope or priorities | `PLAN_CREATED` | Rebuild the plan with new scope, guardrails, or evidence priorities |
| `LOOP_REFINED` | `additional_collection_requested` | Collect additional evidence without fully replanning | `DATA_COLLECTED` | Collect additional evidence without fully replanning |
| `LOOP_REFINED` | `regenerate_hypotheses_requested` | Retry hypothesis generation from updated summary or anomaly context | `HYPOTHESES_GENERATED` | Retry hypothesis generation from updated summaries or anomaly sets |
| `LOOP_REFINED` | `refinement_failed` | Record inability to produce a viable next step and terminate | `FAILED` | Refinement cannot produce a viable next step |
| `ROOT_CAUSE_ACCEPTED` | `report_generation_requested` | Produce the formal RCA report for the accepted cause | `REPORT_GENERATED` | Generate the final RCA report after acceptance |
| `ROOT_CAUSE_ACCEPTED` | `bulk_reporting_mode_requested` | Run grouped recurring-error summarization before reporting | `BULK_ANALYSIS_COMPLETED` | Run grouped recurring-error summarization before reporting if needed |
| `ROOT_CAUSE_ACCEPTED` | `post_acceptance_processing_failed` | Record failure after acceptance and terminate | `FAILED` | Post-acceptance packaging or downstream steps fail |
| `BULK_ANALYSIS_COMPLETED` | `bulk_report_generation_requested` | Merge grouped findings into the reporting workflow | `REPORT_GENERATED` | Incorporate clustered or recurring-incident findings into reporting |
| `BULK_ANALYSIS_COMPLETED` | `bulk_analysis_failed` | Record bulk-processing failure and terminate | `FAILED` | Bulk processing fails after acceptance or scoring |
| `REPORT_GENERATED` | `knowledge_capture_requested` | Convert the report into a reusable learning artifact | `KNOWLEDGE_CAPTURED` | Turn the RCA into reusable learning artifacts and operational knowledge |
| `REPORT_GENERATED` | `report_generation_failed` | Record report failure and terminate | `FAILED` | Report generation fails schema, policy, or storage checks |
| `KNOWLEDGE_CAPTURED` | `workflow_completed` | Mark workflow completion and close the investigation | terminal | Successful end state |
| `FAILED` | `workflow_terminated` | Mark workflow termination and preserve failure context | terminal | Unsuccessful end state |

## Notes

- `PROBLEM_USE_CASE_IDENTIFIED -> EVIDENCE_SUMMARIZED` should remain available as a fallback path when no troubleshooting pack applies.
- `EVIDENCE_SUMMARIZED -> HYPOTHESES_GENERATED` can remain as a simplified path even if anomaly extraction becomes the preferred route.
- `SCORE_UPDATED -> BULK_ANALYSIS_COMPLETED` should usually be conditional on bulk-analysis mode.
- `WAITING_FOR_HUMAN_APPROVAL` should be backed by a persisted checkpoint so the workflow can resume safely.

## Business-Domain Scenario Example

The state machine is also intended to support business-domain RCA cases where the visible failure happens in one transaction, but the real cause was created by an earlier failure in a related transaction.

Example:

- current failing operation: `create_pnr`
- visible error: `assign seat failed`
- likely root cause: an earlier `modify_pnr` or `cancel_pnr` failed to release the same seat, leaving inventory inconsistent for the current request

In this kind of scenario, the state flow would typically look like:

1. `INCIDENT_RECEIVED`
   Intake captures the failing `create_pnr` transaction and business error context.
2. `INCIDENT_NORMALIZED`
   Normalization preserves business context such as `operation_name`, `error_message`, and business keys like `pnr_id`, `seat_id`, and `flight_segment_id`.
3. `PLAN_CREATED`
   The plan includes business transaction history, seat inventory evidence, and related `modify_pnr` or `cancel_pnr` records.
4. `DATA_COLLECTED`
   Logs, database evidence, and transaction-history evidence are collected across related PNR flows.
5. `DATA_SANITIZED`
   Business identifiers are tokenized into stable aliases so the same seat or related PNRs can still be correlated safely.
6. `PROBLEM_USE_CASE_IDENTIFIED`
   The workflow identifies a business-domain use case such as `pnr_seat_assignment_failure_due_to_unreleased_inventory`.
7. `TROUBLESHOOTING_PACK_LOADED`
   A business-aware pack defines relevant operations, entities, correlation rules, and candidate hypotheses.
8. `EVIDENCE_SUMMARIZED`
   The summary captures not only technical symptoms but also business transaction correlations and temporal order across operations.
9. `ANOMALIES_IDENTIFIED`
   Example anomalies include repeated seat conflicts on the same tokenized `seat_id` or failed release events preceding assignment failure.
10. `HYPOTHESES_GENERATED`
    The leading hypothesis may be that an earlier failed release left the seat unavailable for the current create flow.
11. `VALIDATION_PLANNED` and later states
    Validation checks compare seat state, booking state, release outcomes, and temporal precedence before scoring and acceptance.

This example shows why the v2 state machine includes both problem use case identification and troubleshooting-pack loading before deeper reasoning steps.
