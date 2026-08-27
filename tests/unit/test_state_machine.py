import pytest

from backend.models.recovery_case import RecoveryState
from backend.state_machine.machine import IllegalStateTransition, StateMachine


def test_full_success_path():
    s = RecoveryState.NEW
    s = StateMachine.transition(s, RecoveryState.RISK_DETECTED)
    s = StateMachine.transition(s, RecoveryState.DIAGNOSING)
    s = StateMachine.transition(s, RecoveryState.INTERVENTION_PROPOSED)
    s = StateMachine.transition(s, RecoveryState.POLICY_CHECK)
    s = StateMachine.transition(s, RecoveryState.EXECUTING)
    s = StateMachine.transition(s, RecoveryState.OUTCOME_RECEIVED)
    s = StateMachine.transition(s, RecoveryState.RECOVERED)
    assert s == RecoveryState.RECOVERED
    assert StateMachine.is_terminal(s)


def test_retry_loop_back_to_diagnosing():
    s = StateMachine.transition(RecoveryState.OUTCOME_RECEIVED, RecoveryState.DIAGNOSING)
    assert s == RecoveryState.DIAGNOSING


def test_policy_rejection_to_stopped():
    s = StateMachine.transition(RecoveryState.POLICY_CHECK, RecoveryState.STOPPED)
    assert s == RecoveryState.STOPPED


def test_policy_rejection_to_escalated():
    s = StateMachine.transition(RecoveryState.POLICY_CHECK, RecoveryState.ESCALATED)
    assert s == RecoveryState.ESCALATED


def test_escalated_resolves_to_recovered_or_written_off():
    assert StateMachine.transition(RecoveryState.ESCALATED, RecoveryState.RECOVERED) == RecoveryState.RECOVERED
    assert StateMachine.transition(RecoveryState.ESCALATED, RecoveryState.WRITTEN_OFF) == RecoveryState.WRITTEN_OFF


def test_cannot_skip_policy_check():
    with pytest.raises(IllegalStateTransition):
        StateMachine.transition(RecoveryState.INTERVENTION_PROPOSED, RecoveryState.EXECUTING)


def test_cannot_transition_out_of_terminal_state():
    with pytest.raises(IllegalStateTransition):
        StateMachine.transition(RecoveryState.RECOVERED, RecoveryState.DIAGNOSING)


def test_cannot_jump_new_directly_to_executing():
    with pytest.raises(IllegalStateTransition):
        StateMachine.transition(RecoveryState.NEW, RecoveryState.EXECUTING)


def test_recovered_case_cannot_be_re_executed():
    """Mirrors the 'successful recovery terminates workflow' acceptance
    criterion from Phase 2 Section AH."""
    with pytest.raises(IllegalStateTransition):
        StateMachine.transition(RecoveryState.RECOVERED, RecoveryState.EXECUTING)
