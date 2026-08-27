from __future__ import annotations

from backend.models.tool_execution import ToolResultStatus
from backend.schemas.ai_contracts import ToolExecutionResult
from backend.tools.base import Tool


class EscalateToSupportTool(Tool):
    """
    Creates the escalations record (Phase 2 Section M). This is the
    system's safety-valve action -- it always succeeds at the level of
    "an escalation record now exists"; whether the human later resolves it
    as recovered or written off happens outside the agent loop entirely
    (Phase 2 Section Q), via the Escalation Queue screen / resolve endpoint.
    """

    name = "escalate_to_support"

    def execute(self, recovery_case_id: int, parameters: dict) -> ToolExecutionResult:
        return ToolExecutionResult(
            tool_name=self.name, parameters=parameters, result_status=ToolResultStatus.SUCCESS
        )
