from __future__ import annotations

from backend.models.tool_execution import ToolResultStatus
from backend.schemas.ai_contracts import ToolExecutionResult
from backend.tools.base import Tool


class AltMethodPromptTool(Tool):
    """
    Simulates prompting the customer to use an alternate payment method
    (Phase 2 Section P). MVP does not send a real notification (POST-MVP,
    see Phase 2 Section J) -- it logs the simulated prompt event and reads
    whether the customer "responded" from synthetic ground truth, same
    disclosed mechanism as RetryPaymentTool.
    """

    name = "alt_method_prompt"

    def execute(self, recovery_case_id: int, parameters: dict) -> ToolExecutionResult:
        simulated_response = bool(parameters.get("simulated_customer_responded", False))
        return ToolExecutionResult(
            tool_name=self.name,
            parameters=parameters,
            result_status=ToolResultStatus.SUCCESS
            if simulated_response
            else ToolResultStatus.FAILURE,
        )
