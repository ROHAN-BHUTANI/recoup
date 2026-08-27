from __future__ import annotations

from backend.models.tool_execution import ToolResultStatus
from backend.schemas.ai_contracts import ToolExecutionResult
from backend.tools.base import Tool


class NotifyCustomerTool(Tool):
    """
    A supporting action, not a terminal one (Phase 2 Section P) -- it logs
    "would notify customer X with template Y" only. Real delivery
    (SMS/WhatsApp/email) is explicitly POST-MVP (Phase 2 Section J); this
    tool never claims a real message was sent.
    """

    name = "notify_customer"

    def execute(self, recovery_case_id: int, parameters: dict) -> ToolExecutionResult:
        # Always "succeeds" at the logging level -- this is a log-only,
        # no-real-delivery action in MVP, disclosed here rather than implied.
        return ToolExecutionResult(
            tool_name=self.name, parameters=parameters, result_status=ToolResultStatus.SUCCESS
        )
