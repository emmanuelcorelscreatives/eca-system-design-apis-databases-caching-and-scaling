System Design: APIs, Databases, Caching and Scaling — Lesson 50: Timeouts and Retry Budgets
Resource: retry_budget.py
Purpose: Run two repeatable, local timelines for bounded payment attempts. This simulation makes no network or database calls.

import random
import sys

# Simulated milliseconds; no real clock, provider, or database is used.
rng = random.Random(7)
deadline_ms = 2400
payment_cutoff_ms = 1800
clock_ms = 300
key = 'booking-42-payment'
outcomes = ['timeout', 'timeout', 'timeout' if '--no-success' in sys.argv else 'success']

for attempt, outcome in enumerate(outcomes, 1):
    remaining = payment_cutoff_ms - clock_ms
    per_call_ms = min(350, remaining)
    if per_call_ms <= 0:
        print('Pending: payment cutoff reached; reconcile')
        break

    spent_ms = per_call_ms if outcome == 'timeout' else 200
    clock_ms += spent_ms
    print(f'attempt {attempt} key={key} limit={per_call_ms}ms result={outcome} elapsed={clock_ms}ms')

    if outcome == 'success':
        print('Payment response received; persist verified booking state before replying')
        break

    if attempt == len(outcomes):
        print('Pending: reconcile; do not start another charge')
        break

    ceiling = min(200, 100 * 2 ** (attempt - 1))
    wait_ms = round(rng.uniform(ceiling / 2, ceiling))
    if clock_ms + wait_ms + 350 > payment_cutoff_ms:
        print('Pending: no room for next try; reconcile')
        break
    clock_ms += wait_ms
    print(f'backoff={wait_ms}ms; elapsed={clock_ms}ms')

print(f'remaining to overall deadline={deadline_ms - clock_ms}ms')

Run on macOS or Linux: python3 retry_budget.py
Run on Windows with the Python launcher: py retry_budget.py
For the all-timeouts alternative, append --no-success to either command. Each run is a separate simulated trace, not a live retry against a provider.

Design checks: A call deadline limits waiting; it does not prove a state-changing operation failed. ([grpc.io](https://grpc.io/docs/guides/status-codes/?utm_source=openai)) Set an overall deadline and bound each downstream call by the time remaining. ([grpc.io](https://grpc.io/docs/guides/deadlines/?utm_source=openai)) Bound retry count and use backoff with jitter only for operations that are safe to repeat. ([docs.aws.amazon.com](https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/rel_mitigate_interaction_failure_limit_retries.html?utm_source=openai)) For a provider such as Stripe, follow its documented idempotency-key and request-matching rules rather than assuming all providers behave alike. ([docs.stripe.com](https://docs.stripe.com/api/errors/handling?event_types-payment_intent.payment_failed=&utm_source=openai))

Verified course plan date: 2026-10-27