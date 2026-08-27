from __future__ import annotations

from backend.models.tool_execution import ToolResultStatus
from backend.schemas.ai_contracts import ToolExecutionResult
from backend.tools.base import Tool


class NoActionTool(Tool):
    """
    Explicit terminal write-off (Phase 2 Section P/M). This tool doing
    "nothing" is itself the recorded, auditable action -- distinguishing a
    case the system deliberately gave up on from one it silently forgot.
    """

    name = "no_action"

    def execute(self, recovery_case_id: int, parameters: dict) -> ToolExecutionResult:
        return ToolExecutionResult(
            tool_name=self.name, parameters=parameters, result_status=ToolResultStatus.SUCCESS
        )
