# Offline practice assets: lessons 39, 44, 57 and 58

The original downloads are preserved. These practice copies separate the code
or data from the teaching header and footer. The [extraction manifest](extraction-manifest.json)
records the source paths and hashes. The lesson 58 copy additionally requires
an explicit loopback target, disables redirects and validates fixture IDs.

## Offline setup and expected checks

Use Python 3.10+ with PyYAML already installed and Node.js 18+ for the JavaScript
checks. From the repository root:

```sh
python3 practice/machine_assets/check_assets.py -v
node --input-type=module --check < modules/10/lessons/58-design-load-and-failure-tests/practice/booking-load.js
node practice/machine_assets/check_k6.mjs
```

Expect **eight Python tests to pass**, no output from Node's syntax check, and a
`PASS: k6-shaped offline mock` line and `PASS: 4 mocked response-contract cases`
from the Node mock. The checks load local files
only; the SQL seed runs in memory with SQLite and the JavaScript sends no HTTP
requests. Do not start any service to complete these checks.

## Lesson 39 — What survives instance replacement?

The five files in the [lesson's practice directory](../../modules/07/lessons/39-design-stateless-application-instances/README.md)
are siblings: `compose.yaml`, `Dockerfile`, `requirements.txt`, `init.sql` and
`app.py`. Use the paired Compose inputs when reading the diagram: `api_a` and
`api_b` share the same signing key, Redis service and PostgreSQL connection.
Only the APIs have host port mappings, bound to IPv4 loopback. The SQL seed is
`BK-204`, `customer-17`, `confirmed`; running the seed twice in the offline test
leaves one row.

| Predicted result in a separate isolated integration lab | Why |
|---|---|
| Both session modes return `customer-17` through the other instance and after API replacement | Shared signing key or shared Redis state, not instance memory |
| Reading `BK-204` returns the seeded row after API replacement | Booking lives in PostgreSQL; replacing one API does not remove the data volume |
| Logout clears the browser's signed cookie; a previously saved valid copy can still be accepted | Clearing a client copy does not revoke a stateless signature |
| Logout of the Redis-backed session makes the saved token return 401 | Server-side state is deleted; its TTL also bounds duration |

These are predictions, not observed HTTP outcomes. The fixture has simulated
identity, a read-only demo route without real authorization, synthetic secrets,
HTTP cookies and a development server. Never deploy it or use real credentials.
Compose schema/build, dependency availability, PostgreSQL initialization,
Redis TTL, Flask runtime and browser behavior were not verified. Compose start
order is not readiness; existing data volumes may not rerun initialization.

## Lesson 44 — A task queue is not fanout

The JSON fixture is `booking.confirmed.v1`, event `evt-1042`, correlation
`req-784`, booking `b-420`, with a UTC timestamp. Compare it with `message-contract.txt`
and trace the two paths in `routing.txt`:

- A `send-confirmation.v1` task is handled by **one** competing notification
  worker per delivery; redelivery is still possible.
- One `booking.confirmed.v1` publication to the `booking-events` fanout exchange
  reaches both bound queues: `notification-events` and `reporting-events`.
  Workers within a queue compete; the two queues do not.

The check verifies the JSON fixture, not broker setup, bindings, acknowledgements,
or delivery. This is the lesson 44 envelope, not the envelope in another lesson.

## Lesson 57 — Pending versus firing

`alerts.yml` and `alerts.test.yml` must remain siblings. The rule combines the
same-service five-minute failure ratio **greater than** 5% and **at least** 100
eligible attempts, sustained for five minutes. In the fixture, the ratio rises
from 2% to 8% at minute 4 while attempts stay at 120. At minute 8 the alert has
not fired; at minute 9 it fires with team `booking`, severity `page` and the
first action in the rule. The five-minute sample window and five-minute hold
are different concepts. Ask what changes if attempts fall to 99 during the hold.

The local checker evaluates this fixture's timeline as arithmetic after parsing
the YAML; it is not a PromQL engine. For independent offline rule validation in
an environment with `promtool` installed, the intended command from the lesson
practice directory is `promtool test rules alerts.test.yml`. This was **not run**
in this batch. Metric production, missing/stale samples, notification routing
and on-call delivery remain unverified.

## Lesson 58 — Workload, IDs and contract

`booking-load.js` is a k6 module. Its offline mock uses generated synthetic IDs
that are **not** seed data for an application. An independent isolated lab would
need sibling JSON arrays `listing-ids.json` and `slot-ids.json` with at least 100
and 5,000 **distinct, nonempty string IDs** respectively, from that lab's own
fixtures, plus a synthetic bearer token. Restore available slot state before
repeating a lab run. The teaching copy requires explicit local opt-in, accepts
only `http://127.0.0.1:<port>` with optional `/v1`, and does not follow redirects.
This does not replace checking that the target is disposable and yours.

The original contract shape is preserved: listing and slot reads expect 200;
`POST /holds` sends `slot_id`, expects 201 and a top-level `id`; every fourth
scheduled hold iteration, starting with index 0, attempts `POST /bookings` with
`hold_id` only if that hold succeeded. It expects 201 for booking. Failures are
skipped, not compensated by selecting a later hold. If the lab uses a `data`
envelope, different names, idempotency keys or a `202` pending response, explicitly
adapt the script and test plan before comparing results. Do not conflate 202
acceptance with confirmation.

| Stream | Baseline → peak arrivals/s | Planned iterations, ideal pacing |
|---|---:|---:|
| Listing reads | 60 → 120 | 28,800 |
| Slot reads | 30 → 60 | 14,400 |
| Hold attempts | 8 → 16 | 3,840 |
| Conditional confirmations | about 2 → 4 | 960 if all eligible holds succeed |

The five-minute plan uses 1 min baseline, 1 min ramp up, 2 min peak and 1 min
ramp down. Expected example pass conditions are the original lesson thresholds:
listing p95 < 400 ms and p99 < 900 ms, slots p95 < 500 ms and p99 < 1,000 ms,
hold-scenario p99 < 1,200 ms, checks at 100%, no dropped iterations. The hold
scenario includes both hold and booking requests. These are **all-run** tagged
thresholds, not evidence of peak-window compliance. Measure achieved arrivals,
phase-specific percentiles, correctness and authoritative records separately.
The script is ordinary traffic only; contention, timeout, cache-loss and worker
crash are separate test cases in the original plan. No k6 runtime, target,
latency, dependency or failure injection was exercised here.

## Boundary practice

[Exercises and worked answers](EXERCISES.md) use [machine-readable edge cases](edge-cases.json)
for lesson39 source-state assertions, nine lesson44 input variants, four lesson57
threshold timelines and four lesson58 mocked response contracts. These are new
offline fixtures, not additional recovered source or live integration evidence.

## Source-to-objective review

[Source review and limitations](SOURCE-REVIEW.md) and its
[machine-readable map](source-review.json) pin all four saved objectives and
inputs to original resource hashes. Run
`python3 practice/machine_assets/check_source_review.py -v` from the repository
root for **3 additional standard-library-only source checks**. They inspect
lesson39 cookie scope and booking-query limitations without importing the app.

## Evidence worksheet and frozen local handoff

[Delivery/setup distinctions](DELIVERY.md) describe the private exact-byte map and
[unrun lesson58 evidence worksheet](evidence-template.json). Validate the worksheet
with `python3 practice/machine_assets/check_evidence_template.py -v` (**1 test**).
All measured fields remain empty; this does not execute any failure scenario.

## New runnable standard-library lab

[Local models for lessons 39/44/57/58](local_lab/README.md) reuse the pinned seed
and event and transcribe the saved alert/workload inputs. They provide exact
expected JSON and worked exercises without running any original networked lab.
