# Claims Desk: 2am runbook

| Alert / log signal | What it means | Do this |
|---|---|---|
| `[breaker] primary: closed -> open` | Primary model failed 3 times (timeouts, connection, 5xx) | Check status.openai.com. Traffic is already on the fallback; payouts are paused. Nothing to force. |
| fallback rate > 5% for 10 min | Breaker keeps opening | Same as above; if OpenAI is healthy, check our network / proxy / DNS. |
| `error_code: misalignment_policy_violation` | OpenAI stopped this conversation | Do NOT retry or fail over. Open the conversation, a human decides. |
| `error_code: insufficient_quota` or `*_spend_limit_exceeded` | Billing or the hard spend limit | Not an outage: no failover. Billing owner raises the limit or adds credit. |
| `401` / `invalid_api_key` | Key revoked or rotated | Rotate the secret in the secret store, restart. Never paste keys in chat. |
| p95 latency > 2x normal | Slow, not down | Watch; the breaker only acts on errors. |
| `BLOCKED` / `HELD` count jumps | Abuse wave or a bad prompt change | Check the Safety view by `safety_identifier`; roll back the last prompt change. |

Close the breaker by hand: restart the service (state is in memory). Force the fallback: set `PRIMARY_MODEL` to the fallback model and restart.
