# Source-aligned boundary exercises

Use [edge-cases.json](edge-cases.json) as machine-readable input and expected
output. These are **new teaching cases**, not recovered original outputs. The
original extracts and hashes in the manifest are unchanged. Run the existing
Python asset checker and Node mock; no service, socket or cloud account is used.
Try predicting the result before inspecting the `expectedValid`,
`firingMinutes`, `checks`, and `error` fields.

## 39 — Session location and durable state

1. List each route and verb from `l39.routes` and compare against `practice/app.py`
   in lesson 39. Which route demonstrates an authenticated production API?
2. Locate Redis TTL and logout operations. What is the expected TTL on a new
   server-side session? Does logout of a signed cookie invalidate every copy?
3. Run the SQL seed twice with the existing checker. State the expected tuple
   and why the primary key prevents a second row. Does that validate PostgreSQL?

**Worked answers:** None of the routes demonstrates real authentication. The
lesson explicitly simulates `customer-17`; do not use its booking read as an
authorization design. Redis TTL is 900 seconds, but its actual countdown has not
been tested. Server logout calls Redis delete; signed logout clears the client
session and does not remove a shared revocation record. Saved stateless cookies
can remain valid, as the original lesson explains. The sole seed tuple is
`["BK-204", "customer-17", "confirmed"]`. The checker reads the Python AST without
importing Flask, Redis or psycopg; it executes the compatible seed in SQLite
memory. Neither check validates live cookies, Redis or PostgreSQL semantics.

## 44 — Envelope compatibility

For each of the nine `l44` cases, decide whether a consumer expecting the exact
lesson 44 event can use it. Which change is additive, and which breaks the
contract? Is the occurrence ID interchangeable with the booking ID?

**Worked answers:** The pinned event and added optional `traceHint` are accepted.
The seven malformed/incompatible variants are rejected: unknown v2 event type,
missing correlation, blank occurrence ID, numeric booking ID, moving booking ID
out of `data`, missing UTC suffix, or an impossible date. Occurrence and booking
identifiers serve different purposes; do not generate a new event ID for a relay
retry. The checker uses a deliberately narrow lesson timestamp profile
`YYYY-MM-DDTHH:MM:SSZ`, not a full RFC 3339 schema or broker validator. Nonempty
string checks are explicit teaching input rules; do not mistake them for proof
of authenticity or referential integrity. The optional field remains accepted
because lesson 44 permits consumers to ignore additive optional fields.

## 57 — Boundary and reset

Predict the firing-minute list in each `l57` case. All samples are consecutive
one-minute observations starting at minute 0. `value+increment×repeat` contributes
`repeat + 1` samples, as in the pinned Prometheus fixture. A count below the
minimum resets the hold even while the failure ratio stays high.

| Input | Expected firing minutes |
|---|---|
| Ratio exactly .05, attempts 100, minutes 0–6 | none: ratio test is strict |
| Ratio .08, attempts exactly 100, minutes 0–6 | 5, 6: attempt test is inclusive |
| Ratio .08, attempts 99, minutes 0–6 | none: sample count insufficient |
| Ratio .08 throughout; count 100 at 0–3, 99 at 4, then 100 at 5–11 | 10, 11: five-minute hold restarts at 5 |

These are arithmetic predictions checked offline, **not** executions of PromQL
or notification delivery. They model consecutive samples only; stale/missing
series and label matching need separate independent `promtool` cases. No rule
threshold or original fixture was changed to make the cases pass.

## 58 — A passing HTTP status is not a matching contract

The four `l58` response fixtures are fed to the original-shaped script with
mocked HTTP at scheduled hold index 0. No request leaves the process.

| Mocked response | Expected outbound request suffixes | Check results |
|---|---|---|
| Hold 201 with top-level `id`, booking 201 | `/holds`, `/bookings` | true, true |
| Hold 201 with only `data.id` | `/holds`, then throws `Hold response has no id` | true before the error |
| Hold 201 with top-level `id`, booking 202 | `/holds`, `/bookings` | true, false |
| Hold 409 | `/holds` only | false |

Explain why the nested envelope case first passes a status check and then fails.
Explain why changing the expected booking status to 202 without changing the
assertion's meaning would be misleading.

**Worked answers:** The script checks only hold status before extracting the
required top-level identifier; it does not understand another lesson's `data`
envelope. An asynchronous 202 means accepted/pending, not confirmed. Freeze one
API contract, then adapt identifiers, request names, response fields and state
checks together. Do not paper over a mismatch by weakening thresholds. These
mock fixtures prove what this teaching script expects, not that any server
implements it. The script does not add idempotency headers automatically; a lab
contract requiring them needs a separately reviewed client adaptation.

## Evidence to hand in

Record your predictions, checker output and one real integration check still
required per lesson. Never fill in measured latency, provider outcome, delivered
message count or successful session continuity based on these local exercises.
