# Incident/failure review — capstone-example-v1

These are design responses and required evidence, not incidents that happened.
Decision responsibility below is a proposed role, not a real assigned responder.
All execution evidence is **pending**; see [validation.md](validation.md).

| Scenario | Proposed design response | Required evidence | Proposed owner |
|---|---|---|---|
| Last slot, two attempts | DB guarded unique claim, one winner and one conflict, no cache allocation | both timelines, committed claims, active-owner count throughout | booking correctness reviewer |
| Duplicate confirmation | recover same key outcome; new key cannot reconfirm consumed hold | request identity, booking/hold count, payment reference/attempt count | booking correctness reviewer |
| Payment timeout/late success | keep UNKNOWN/PENDING_PAYMENT; original key/reference; reconcile before another charge; no expired/reassigned-slot confirmation, refund/manual resolution stays open | provider status, expiry/ownership trail, resolution record | payment integration reviewer |
| Stale availability | writer rejects occupied S42; refresh display | stale entry, conflict, writer record, refreshed view | API reviewer |
| Cache unavailable | shared origin admission independent of cache; bounded busy response, protected writes separate | arrivals/admissions, origin rate, latency, responses | capacity reviewer |
| Worker redelivery | no second booking; recorded action dedup; unknown external email reconciled or repeated delivery policy explicitly accepted | event ID, receipt, ack timing, outbound reference | notification reviewer |
| Writer loss with uncertain commit | stop new writes, retain uncertainty, reconnect after safe recovery, inspect authoritative request/booking state before any retry | failure/recovery timeline, final owner, payment count | database reviewer |

No exactly-once external email promise: acceptance before receipt commit remains
ambiguous. Managed standby is a recovery option, not a deployed guarantee in the
single-writer drawing. No fault injection, provider call, refund, promotion or
retry was performed. No inferred outcome from unavailable/cached state.
