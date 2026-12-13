# Booking design: a coherent offline practice pack

Python 3.10+ and its standard library are sufficient. No installation, credentials,
ports, network, Docker, cloud resources or running database services are needed.
Run from the repository root (Windows users may substitute `py -3` for `python3`):

```sh
python3 practice/booking_design/calculations.py
python3 -m unittest discover -s practice/booking_design -v
```

Expected: calculations match [expected-results.json](expected-results.json) and
**22 tests pass**. Linux users may prefix the second command with `timeout 30s`.
The two-connection race uses two threads, a three-second barrier and a two-second
SQLite lock timeout. Temporary database files are created in an isolated temporary
directory and removed on completion. Other tests use in-memory databases.
No permanent database or service cleanup is necessary.

These checks execute real local SQL transactions, but they are **not evidence of
PostgreSQL row-lock behavior, broker delivery, provider correctness, load capacity,
HTTP conformance or production readiness**. The test fixtures are deliberately
small. Do not run original networked examples against an existing local service
just because this pack passed.

## One internally consistent model

Use the fixed slot `S42` and customer `Ada` throughout these checks. `Ben` is a
competitor. The model clock starts at logical second 0; expiry is second 300.
A real implementation must obtain deadline time from its authoritative database,
not a client. Each test begins with fresh state.

1. `acquire('Ada', 'S42', 0)` returns `(201, 1)`. The unique claim on the slot
   points to hold 1, owned by Ada, expiring at 300. Ben receives
   `(409, 'SLOT_UNAVAILABLE')` even if his cached display still says free.
2. `confirm('Ada', 1, 'key-1', 1)` returns `(202, 1)`: booking 1 is PENDING,
   payment UNKNOWN. One booking row stands in for one durable payment intention.
   This is **not** a charge or confirmation. The original five-minute hold
   deadline is retained, not extended.
3. Matching same-key retries return the stored acceptance. Another customer's
   request is rejected **before** replay. A changed hold with the same scoped
   key conflicts. A new key for the same hold still cannot create another booking.
4. `payment_success(1, 299)` is a fixture representing a *previously verified*
   provider success. The transaction changes booking and hold to CONFIRMED and
   inserts `confirmed:1` into the outbox. Duplicate callbacks do not insert again.
5. Success at or after 300 instead yields `REFUND_REQUIRED`. If Ben has since
   acquired the expired slot, Ada's late payment never displaces Ben. The
   successful payment stays recorded and the refund remains REQUIRED, not paid.
6. The relay reads the persisted event identity. Unknown acceptance or a crash
   before marking publication leaves the same identity pending. Consumer marker
   and in-app notification commit together. Lost acknowledgement after commit
   permits redelivery without a second notification row.

`Model.transaction()` serializes isolated SQLite writers using BEGIN IMMEDIATE;
`claims.slot` is a primary key, `bookings.hold` is unique, and foreign keys are on.
The race test opens **two distinct connections** to one temporary file and checks
one 201, one 409, one hold and one claim. Either customer can win. Do not rely on
which thread wins. SQLite serialization is not a substitute for validating the
PostgreSQL guarded-update/locking design taught in lessons 25–30.

The producer rollback test installs a rejecting trigger after creating the
pending booking. Failure inserting the outbox row must roll back the preceding
confirmation changes. The consumer rollback test injects a failure before COMMIT;
neither marker nor notification survives. Reopening a file-backed database checks
that a stored request outcome is recovered without creating another intention.

## Lesson alignment and numerical interpretation

| Lessons | Executable evidence | Meaning |
|---|---|---|
| 7–8 | Traffic rates and 46.3 in-flight example | Rate × matched mean duration; not hot-slot concurrency |
| 9–10 | 7.3 decimal GB/year; changed write budget 1,100 ms, headroom −200 | Raw payload and design allocation, not measured p95 |
| 12 | Average API/jobs/origin = 11.5/1/6.5; peak = 52/2/36; growth = 520/20/360 | Cache applies only to browse origin work |
| 15–16, 28–30 | Authorization before replay, unique intention, exact deadline and late payment | Local state transitions, not full HTTP or provider integration |
| 35–36 | Cache-loss budget and stale-view conflicting write | Cached reads do not allocate inventory |
| 41–42 | Pool budget (8+2)×8 = 80; pods 5/13/20 | Include rollout surge; capped pods do not imply all demand is served |
| 46–48 | Atomic outbox and consumer, crash injection, redelivery | One logical in-app row, not exactly-once external delivery |
| 67–70 | Five-minute holds, unknown payment, capacity/failure evidence | Capstone must still collect service-level evidence |

The capacity scenario in lesson 12 is **different** from lessons 7, 42, 67 and 70;
do not silently combine their input tables. Lesson 70's 400 search/s, 100 read/s
fallback limit implies 300 refused searches/s. Its writer limit of 30/s reserves
8/s for confirmations, admitting 22 holds/s and refusing 18/s. These arithmetic
budgets need an actual shared admission mechanism and measured safe limits.

## Exercises (attempt before opening the solution)

1. Change lesson 12's hit fraction from .75 to .50. Predict peak API, jobs and
   origin rates. Then use `capacity('.50')` to check. Why does API demand not fall?
2. Keep hits at .75 and change browse peak factor to 6. Predict average API,
   peak API and growth origin rate. Keep this scenario separate from exercise 1.
3. Double database work per search miss in `cache_loss(cost=2)`. How many searches
   can be admitted at zero hits? Then raise protected work to 600: why must a zero
   browse budget still produce a warning instead of a claim of safe operation?
4. Increase rollout surge to 3 in `pool_budget(surge=3)`. Is the connection budget
   still respected? Name two changes you could investigate without raising the
   database connection ceiling blindly.
5. Trace payment success at seconds 299 and 300. Locate the SQL effects proving
   that the second case cannot grant ownership. Repeat after Ben acquires at 301.
6. Explain why two different event IDs for one booking can create two processed
   markers but still only one notification. Would this protect an external email
   send? Describe the extra uncertainty handling it would need.

Submit a scenario table, arithmetic with units, the test output, and one remaining
real-system validation requirement for each changed assumption. Do not replace
expected values with actual values until you run the corresponding experiment.

See [worked solutions](SOLUTIONS.md) after your attempt.

## Deliberate boundaries and remaining validation

This supplemental model chooses a consistent five-minute, non-renewable deadline
from lesson 67. Lesson 30's ten-minute PAYMENT_PENDING variant is a separate
policy example, not a second deadline to mix into this model. Lesson-specific
routes and envelopes in original downloads differ: this pack does not implement
an HTTP API, and method return tuples are fixture outcomes, not wire responses.
Before implementing a capstone service, freeze one route/envelope/field contract
and reconcile lessons 14, 16, 18 and 69 into it.

Not implemented: HTTP parsing/authentication, cancellation, real provider
verification, money/currency validation, provider attempt identity, refund
execution, idempotency retention/expiry, persistent IN_PROGRESS claims across an
external call, multiple outbox relays, message validation/dead-lettering, broker
acknowledgements, real cache TTLs, database failover or distributed clocks.
Requests and events are retained indefinitely in this tiny lab. An unknown
payment is never automatically retried as a new charge. `broker_accepted` must
not be used to manufacture a delivery receipt; it only models a known outcome.
`consume` accepts trusted fixture events, not arbitrary customer messages.

Next real-system checks must use an isolated PostgreSQL practice database,
synthetic data and bounded competing clients, followed separately by real
broker and HTTP contract checks. No such integration tests are claimed here.
Keep load tests and externally visible targets separate from this offline suite.
