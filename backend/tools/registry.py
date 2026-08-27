"""
Maps the closed InterventionAction enum to concrete tools. This is a total
function over the enum (every action has exactly one tool) -- there is no
"default" branch, so adding a new InterventionAction value without adding a
corresponding tool here is a KeyError at call time, not a silent no-op.
This registry, not the LLM, is what decides which code path runs.
"""
from __future__ import annotations

from backend.models.intervention import InterventionAction
from backend.tools.alt_method_prompt import AltMethodPromptTool
from backend.tools.base import Tool
from backend.tools.escalate import EscalateToSupportTool
from backend.tools.no_action import NoActionTool
from backend.tools.notify_customer import NotifyCustomerTool
from backend.tools.retry_payment import RetryPaymentTool

TOOL_REGISTRY: dict[InterventionAction, Tool] = {
    InterventionAction.IMMEDIATE_RETRY: RetryPaymentTool(),
    InterventionAction.DELAYED_RETRY: RetryPaymentTool(),
    InterventionAction.ALT_METHOD_PROMPT: AltMethodPromptTool(),
    InterventionAction.CUSTOMER_NOTIFICATION: NotifyCustomerTool(),
    InterventionAction.SUPPORT_ESCALATION: EscalateToSupportTool(),
    InterventionAction.NO_ACTION: NoActionTool(),
}


def get_tool(action: InterventionAction) -> Tool:
    return TOOL_REGISTRY[action]
