# 50. Timeouts and Retry Budgets

[Course index](../../../../README.md)

## Learning objective

Allocate call deadlines and bounded retries only where repetition is safe.

## Materials

- [retry_budget.py](resources/01-retry_budget.py) — Run two repeatable, local timelines for bounded payment attempts. This simulation makes no network or database calls.

## Check your understanding

A retry is a deliberate, bounded decision.

## Next lesson

Next, contain unhealthy dependencies.

- [Extracted retry_budget.py](practice/retry_budget.py) — source-only copy; read the original resource for setup and checks.

### Check both simulated outcomes

Run `python retry_budget.py`, then `python retry_budget.py --no-success`. Both runs simulate three attempts within the payment cutoff using the same sample idempotency key. The first ends with a successful simulated response. The second ends with a pending decision that needs reconciliation, not a new charge. These exercises do not call a payment provider; the elapsed values are simulated, and a real provider’s idempotency rules must be verified separately.
