# Worked solutions

1. Peak `(API requests/s, jobs/s, origin operations/s)` is `(52, 2, 46)`.
   Browse peak is 40/s; misses rise from 10 to 20/s. Holds, confirmations and
   background origin work total 26/s in both cases. Customer requests do not
   disappear when the cache hits.
2. Average API remains 11.5/s. Browse peak becomes 60/s, total peak API 72/s,
   peak origin 41 operations/s and growth origin 410 operations/s. This assumes
   the growth multiplier applies to all workloads with the same hit fraction.
3. Safe search work is 500 − 80 − 70 = 350 units/s. At two units per miss,
   admit 175 searches/s and shed 1,025/s. With protected work 600, admission is
   zero and `reserved_over_capacity` is true: protected work alone is unsafe.
   Shedding all searches does not repair an already excessive protected budget.
4. `(8 + 3) × 8 = 88`, above the API budget of 80 connections. Investigate a
   smaller tested pool (for example 7 gives 77) or a smaller rollout surge with
   readiness/draining validation. Both can reduce throughput or deployment
   availability; neither is automatically a safe production change.
5. At 299, matching ownership and `now < deadline` permit confirmation and the
   atomic event insertion. At 300, expiry removes the old claim; the payment is
   SUCCEEDED but booking EXPIRED and refund REQUIRED. If Ben holds it, ownership
   lookup no longer matches Ada's hold. No confirmation event is inserted.
6. `(consumer,event)` deduplicates deliveries of one event. A unique booking
   notification key deduplicates the logical in-app effect across different
   event IDs. An external email is outside the database transaction: a crash
   after send can leave acceptance unknown. Reconcile the original provider
   reference or use the provider's documented idempotency mechanism; do not
   promise exactly-once email based on this local row constraint.

The passing suite supports only the tested model. Explain what evidence would
falsify your real design: two active owners, a second payment intention for one
hold, a confirmed outcome after deadline, a lost event obligation after commit,
or a second in-app notification after redelivery. Actual load and dependency
measurements remain required before assigning production capacity limits.
