"""
Tool interface (Phase 2 Section M). Every tool:
  1. is only ever invoked by the orchestrator AFTER a PolicyDecisionResult
     with approved=True exists for the corresponding Intervention -- a tool
     has no way to check its own preconditions against the policy engine
     itself, by design, so it cannot be tricked into self-authorizing.
  2. returns a ToolExecutionResult, never raises for an expected business
     outcome (failure is a normal result, not an exception) -- exceptions
     are reserved for genuine system faults (timeout, connection error).
"""
from __future__ import annotations

from abc import ABC, abstractmethod

from backend.models.tool_execution import ToolResultStatus
from backend.schemas.ai_contracts import ToolExecutionResult


class Tool(ABC):
    name: str

    @abstractmethod
    def execute(self, recovery_case_id: int, parameters: dict) -> ToolExecutionResult: ...


class ToolTimeoutError(Exception):
    """Raised for a genuine simulated system fault, handled per Phase 2 AB."""
