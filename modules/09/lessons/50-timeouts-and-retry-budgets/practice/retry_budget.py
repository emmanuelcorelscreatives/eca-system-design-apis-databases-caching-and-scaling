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

