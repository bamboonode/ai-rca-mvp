import pytest

from ai_rca_mvp.models.workflow import WorkflowContext, WorkflowState
from ai_rca_mvp.orchestration.state_machine import InvalidTransitionError, WorkflowStateMachine


def test_valid_transitions_follow_mvp_path():
    machine = WorkflowStateMachine()
    context = WorkflowContext()

    for state in [
        WorkflowState.INCIDENT_NORMALIZED,
        WorkflowState.PLAN_CREATED,
        WorkflowState.DATA_COLLECTED,
        WorkflowState.DATA_SANITIZED,
        WorkflowState.PROBLEM_USE_CASE_IDENTIFIED,
        WorkflowState.EVIDENCE_SUMMARIZED,
        WorkflowState.HYPOTHESES_GENERATED,
    ]:
        machine.transition(context, state)

    assert context.current_state == WorkflowState.HYPOTHESES_GENERATED


def test_state_machine_allows_no_pack_fallback_path():
    machine = WorkflowStateMachine()
    context = WorkflowContext(current_state=WorkflowState.DATA_SANITIZED)

    machine.transition(context, WorkflowState.PROBLEM_USE_CASE_IDENTIFIED)
    machine.transition(context, WorkflowState.EVIDENCE_SUMMARIZED)

    assert context.current_state == WorkflowState.EVIDENCE_SUMMARIZED


def test_state_machine_supports_ranking_validation_and_scoring_path():
    machine = WorkflowStateMachine()
    context = WorkflowContext(current_state=WorkflowState.HYPOTHESES_GENERATED)

    for state in [
        WorkflowState.HYPOTHESES_RANKED,
        WorkflowState.VALIDATION_PLANNED,
        WorkflowState.VALIDATION_EXECUTED,
        WorkflowState.MEASUREMENT_COMPLETED,
        WorkflowState.SCORE_UPDATED,
    ]:
        machine.transition(context, state)

    assert context.current_state == WorkflowState.SCORE_UPDATED


def test_invalid_transition_raises():
    machine = WorkflowStateMachine()
    context = WorkflowContext()

    with pytest.raises(InvalidTransitionError):
        machine.transition(context, WorkflowState.DATA_COLLECTED)
