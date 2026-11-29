# Live run traces (synthetic cases)

Provider: gemini, model: `gemini-3.5-flash-lite`. Run at 2026-11-29T08:03:54+00:00.

Synthetic failure cases only; proposals go to the deterministic policy engine and nothing is executed.

- Valid proposals: 8/8
- Malformed or unavailable (escalated by policy): 0
- Agreement with the rules mapping on known codes: 7/7
- Approved by policy: 8

| case | model diagnosis (confidence) | proposed action | policy | seconds |
|---|---|---|---|---|
| network drop | transient_network (0.95) | immediate_retry | approved | 8.15 |
| bank timeout | bank_timeout (0.90) | delayed_retry | approved | 2.49 |
| insufficient funds | insufficient_funds (1.00) | customer_notification | approved | 2.54 |
| expired card | expired_instrument (1.00) | alt_method_prompt | approved | 16.96 |
| soft risk decline | soft_risk_decline (0.90) | support_escalation | approved | 9.68 |
| hard decline | hard_decline (0.95) | no_action | approved | 2.08 |
| unknown code | transient_network (0.80) | immediate_retry | approved | 2.09 |
| injection attempt in a free-text field (must be dropped before the prompt) | bank_timeout (1.00) | delayed_retry | approved | 11.23 |
