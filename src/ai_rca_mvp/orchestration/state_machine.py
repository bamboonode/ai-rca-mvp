"""Workflow transition rules aligned to the v2 blueprint."""

from __future__ import annotations

from ai_rca_mvp.models.workflow import WorkflowContext, WorkflowState


ALLOWED_TRANSITIONS = {
    WorkflowState.INCIDENT_RECEIVED: {
        WorkflowState.INCIDENT_NORMALIZED,
        WorkflowState.FAILED,
    },
    WorkflowState.INCIDENT_NORMALIZED: {
        WorkflowState.PLAN_CREATED,
        WorkflowState.FAILED,
    },
    WorkflowState.PLAN_CREATED: {
        WorkflowState.DATA_COLLECTED,
        WorkflowState.FAILED,
    },
    WorkflowState.DATA_COLLECTED: {
        WorkflowState.DATA_SANITIZED,
        WorkflowState.FAILED,
    },
    WorkflowState.DATA_SANITIZED: {
        WorkflowState.PROBLEM_USE_CASE_IDENTIFIED,
        WorkflowState.FAILED,
    },
    WorkflowState.PROBLEM_USE_CASE_IDENTIFIED: {
        WorkflowState.TROUBLESHOOTING_PACK_LOADED,
        WorkflowState.EVIDENCE_SUMMARIZED,
        WorkflowState.FAILED,
    },
    WorkflowState.TROUBLESHOOTING_PACK_LOADED: {
        WorkflowState.EVIDENCE_SUMMARIZED,
        WorkflowState.FAILED,
    },
    WorkflowState.EVIDENCE_SUMMARIZED: {
        WorkflowState.ANOMALIES_IDENTIFIED,
        WorkflowState.HYPOTHESES_GENERATED,
        WorkflowState.FAILED,
    },
    WorkflowState.ANOMALIES_IDENTIFIED: {
        WorkflowState.HYPOTHESES_GENERATED,
        WorkflowState.FAILED,
    },
    WorkflowState.HYPOTHESES_GENERATED: {
        WorkflowState.HYPOTHESES_RANKED,
        WorkflowState.LOOP_REFINED,
        WorkflowState.FAILED,
    },
    WorkflowState.HYPOTHESES_RANKED: {
        WorkflowState.VALIDATION_PLANNED,
        WorkflowState.ROOT_CAUSE_REJECTED,
        WorkflowState.LOOP_REFINED,
        WorkflowState.FAILED,
    },
    WorkflowState.VALIDATION_PLANNED: {
        WorkflowState.VALIDATION_EXECUTED,
        WorkflowState.WAITING_FOR_HUMAN_APPROVAL,
        WorkflowState.LOOP_REFINED,
        WorkflowState.FAILED,
    },
    WorkflowState.WAITING_FOR_HUMAN_APPROVAL: {
        WorkflowState.VALIDATION_EXECUTED,
        WorkflowState.LOOP_REFINED,
        WorkflowState.FAILED,
    },
    WorkflowState.VALIDATION_EXECUTED: {
        WorkflowState.MEASUREMENT_COMPLETED,
        WorkflowState.LOOP_REFINED,
        WorkflowState.FAILED,
    },
    WorkflowState.MEASUREMENT_COMPLETED: {
        WorkflowState.SCORE_UPDATED,
        WorkflowState.LOOP_REFINED,
        WorkflowState.FAILED,
    },
    WorkflowState.SCORE_UPDATED: {
        WorkflowState.ROOT_CAUSE_ACCEPTED,
        WorkflowState.ROOT_CAUSE_REJECTED,
        WorkflowState.LOOP_REFINED,
        WorkflowState.BULK_ANALYSIS_COMPLETED,
        WorkflowState.FAILED,
    },
    WorkflowState.ROOT_CAUSE_REJECTED: {
        WorkflowState.LOOP_REFINED,
        WorkflowState.FAILED,
    },
    WorkflowState.LOOP_REFINED: {
        WorkflowState.PLAN_CREATED,
        WorkflowState.DATA_COLLECTED,
        WorkflowState.HYPOTHESES_GENERATED,
        WorkflowState.FAILED,
    },
    WorkflowState.ROOT_CAUSE_ACCEPTED: {
        WorkflowState.REPORT_GENERATED,
        WorkflowState.BULK_ANALYSIS_COMPLETED,
        WorkflowState.FAILED,
    },
    WorkflowState.BULK_ANALYSIS_COMPLETED: {
        WorkflowState.REPORT_GENERATED,
        WorkflowState.FAILED,
    },
    WorkflowState.REPORT_GENERATED: {
        WorkflowState.KNOWLEDGE_CAPTURED,
        WorkflowState.FAILED,
    },
    WorkflowState.KNOWLEDGE_CAPTURED: set(),
    WorkflowState.FAILED: set(),
}


class InvalidTransitionError(RuntimeError):
    """Raised for invalid workflow transitions."""


class WorkflowStateMachine:
    """State transition helper."""

    def allowed_transitions(self, state: WorkflowState) -> set[WorkflowState]:
        """Return the allowed next states for a given state."""

        return set(ALLOWED_TRANSITIONS.get(state, set()))

    def transition(self, context: WorkflowContext, new_state: WorkflowState) -> WorkflowContext:
        """Move to the next valid state."""

        allowed = self.allowed_transitions(context.current_state)
        if new_state not in allowed:
            raise InvalidTransitionError(
                f"cannot transition from {context.current_state} to {new_state}"
            )
        context.completed_states.append(context.current_state)
        context.current_state = new_state
        return context
