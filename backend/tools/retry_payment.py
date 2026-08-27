from __future__ import annotations

from backend.models.tool_execution import ToolResultStatus
from backend.schemas.ai_contracts import ToolExecutionResult
from backend.tools.base import Tool


class RetryPaymentTool(Tool):
    """
    Covers both immediate_retry and delayed_retry (Phase 2 Section P) -- the
    distinction between the two is *when* the policy engine allows this tool
    to be invoked (cooldown elapsed or not), not a difference in the tool
    itself.

    In this sandbox (no live Razorpay/payment rail access -- see
    docs/environment-audit.md), the outcome is read from
    parameters["simulated_success"], which is supplied by the synthetic
    batch generator's hidden ground truth (Milestone M1), never invented
    by this tool itself. Real integration would replace this single line
    with an actual Razorpay API call.
    """

    name = "retry_payment"

    def execute(self, recovery_case_id: int, parameters: dict) -> ToolExecutionResult:
        simulated_success = bool(parameters.get("simulated_success", False))
        return ToolExecutionResult(
            tool_name=self.name,
            parameters=parameters,
            result_status=ToolResultStatus.SUCCESS
            if simulated_success
            else ToolResultStatus.FAILURE,
        )
