"""
Recovery state machine (Phase 2 Section Q). The transition table below is
the single source of truth for legal moves; nothing else in the codebase
should mutate RecoveryCase.state directly -- everything goes through
StateMachine.transition(), which raises on any move not in ALLOWED_TRANSITIONS.
"""
from __future__ import annotations

from backend.models.recovery_case import TERMINAL_STATES, RecoveryState

ALLOWED_TRANSITIONS: dict[RecoveryState, frozenset[RecoveryState]] = {
    RecoveryState.NEW: frozenset({RecoveryState.RISK_DETECTED}),
    RecoveryState.RISK_DETECTED: frozenset({RecoveryState.DIAGNOSING}),
    RecoveryState.DIAGNOSING: frozenset({RecoveryState.INTERVENTION_PROPOSED}),
    RecoveryState.INTERVENTION_PROPOSED: frozenset({RecoveryState.POLICY_CHECK}),
    RecoveryState.POLICY_CHECK: frozenset(
        {RecoveryState.EXECUTING, RecoveryState.ESCALATED, RecoveryState.STOPPED}
    ),
    RecoveryState.EXECUTING: frozenset({RecoveryState.OUTCOME_RECEIVED}),
    RecoveryState.OUTCOME_RECEIVED: frozenset(
        {
            RecoveryState.RECOVERED,
            RecoveryState.DIAGNOSING,  # RETRYABLE -> loop back, attempt_number+1
            RecoveryState.STOPPED,     # LIMIT_REACHED
            RecoveryState.ESCALATED,   # HUMAN_REQUIRED
        }
    ),
    RecoveryState.ESCALATED: frozenset(
        {RecoveryState.RECOVERED, RecoveryState.WRITTEN_OFF}  # human resolution only
    ),
    # Terminal states have no outgoing transitions.
    RecoveryState.RECOVERED: frozenset(),
    RecoveryState.STOPPED: frozenset(),
    RecoveryState.WRITTEN_OFF: frozenset(),
}


class IllegalStateTransition(Exception):
    pass


class StateMachine:
    @staticmethod
    def transition(current: RecoveryState, target: RecoveryState) -> RecoveryState:
        if current in TERMINAL_STATES:
            raise IllegalStateTransition(
                f"Cannot transition out of terminal state {current.value}"
            )
        allowed = ALLOWED_TRANSITIONS.get(current, frozenset())
        if target not in allowed:
            raise IllegalStateTransition(
                f"{current.value} -> {target.value} is not an allowed transition. "
                f"Allowed: {[s.value for s in allowed]}"
            )
        return target

    @staticmethod
    def is_terminal(state: RecoveryState) -> bool:
        return state in TERMINAL_STATES
