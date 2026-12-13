# Source-to-check review, not deployment acceptance

[source-review.json](source-review.json) records the exact saved objectives for
lessons 39, 44, 57 and 58, source wrapper hashes, representative fixed inputs,
expected offline evidence and integration gaps. It is a **new review artifact**,
not a recovered execution receipt. Its source hashes supplement (and do not
replace) the extraction manifest. All original wrappers remain intact.

From the repository root, with Python 3.10+:

```sh
python3 practice/machine_assets/check_source_review.py -v
```

Expect **3 tests to pass**. These new checks use Python's standard library only.
They read source and parse ASTs; they do not import `app.py`, open sockets or
require Flask, Redis, psycopg, Docker or an application environment. The existing
asset suite additionally needs preinstalled PyYAML; the k6-shaped mock needs Node.
No dependency installation or service start is required for this review.

## 39: distinguish state location from trust

Saved objective: **Specify where durable state and session information live when
instances are replaced.** The source illustrates shared state and cookie
mechanisms, not authentication or production session security.

| Source evidence checked | Expected conclusion | What it does not establish |
|---|---|---|
| `SESSION_COOKIE_NAME='signed_session'`, HttpOnly, SameSite Lax | Signed-session teaching configuration is explicit | That cookies are encrypted, securely deployed or universally revoked on logout |
| `demo_sid` set and deleted with `path='/'` | Cookie scope is aligned for this demo logout | Redis TTL behavior or live browser deletion |
| Neither demo cookie configuration explicitly enables Secure | It is an HTTP teaching fixture, not a production cookie configuration | That omitting Secure is acceptable on an Internet service |
| SQL uses `%s` with `(booking_id,)` separately bound | The teaching lookup passes an identifier as data | That the caller owns the booking or is authorized to read it |
| No caller/session/owner check in `read_booking` or registered `before_request` hook | The route must remain a disposable fixture, not a reusable private booking endpoint | Full authentication or authorization review of a future service |

Answer these before reusing any pattern:

1. **Would signing prevent a user from reading cookie content?** No. Integrity
   protection and confidentiality are separate properties. This batch does not
   decode or forge cookies and does not test any real session.
2. **Does a bound SQL parameter make a booking private?** No. A real authenticated
   service needs an explicit permission decision bound to its trusted caller,
   independent of safe query parameter handling. Do not add real customer data
   to this read-only demo.
3. **Which results are observed here?** Only source/configuration assertions,
   source hashes and offline fixture checks. Session continuity and revocation
   outcomes in the original lesson are still predictions for an isolated lab.

The test asserting the *absence* of authorization records a current limitation,
not a requirement to preserve insecure behavior in a future application. If the
teaching source gains real guards later, update this review and its evidence
rather than weakening a production guard to satisfy the old assertion.

## 44: keep occurrence identity and booking identity separate

The objective is a versioned contract with producer, consumer, correlation ID and
owner. The original message-contract worksheet supplies the ownership/routing
agreement; the JSON validator checks only fixture shape. `evt-1042` is the event
occurrence, `req-784` correlates activity, `b-420` is the booking. Valid JSON alone
does not prove a genuine event or a real confirmed booking. Fanout, acceptance,
redelivery and consumer side effects still require independent isolated checks.

## 57: a page has an owner and an action

The saved rule's `team=booking`, `severity=page`, summary and first-action text
must agree with the expected alert fixture. The existing checker compares them
and models the sample window and sustained hold separately. Timeline arithmetic
is not PromQL evaluation, missing-data handling, or on-call delivery. Keep the
unrun independent `promtool` check and notification destination review visible.

## 58: the plan is larger than the ordinary-load script

The source includes contention, duplicate requests, uncertain provider outcomes,
cache loss and worker crash as **separate** cases. The ordinary k6 example does
not execute these faults or verify database/payment effects. Fixture sizes and
ideal scheduled counts do not establish achieved load or successful bookings.
A 201 status check by itself does not verify inventory or payment correctness.

The source-review map retains the original 100 listing IDs, 5,000 slot IDs and
ideal listing/slot/hold iteration counts 28,800/14,400/3,840. Generated mock IDs
are never delivered as seeded real fixtures. No actual k6 execution, targets,
metrics, fault injection, payment calls or networked service checks occurred.

## What to hand in

For each saved objective, cite the source path and distinguish (a) an observed
offline assertion, (b) an expected isolated integration outcome and (c) an
unmeasured service target. Use the JSON map as a starting point, not a claim
that all dependencies or all course objectives are ready for delivery.
