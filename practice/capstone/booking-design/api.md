# API trace — capstone-example-v1

Choose the L69 route/field variant below; all examples are designed, not captured
HTTP responses. Customer identity derives from trusted authentication, not body
customer_id. Permission denial/other validation formats remain implementation
choices to freeze, not invented tested behavior. Do not mix L14's camelCase
POST /bookings, L58's top-level hold id, and these snake_case examples.

| Journey | Request and caller | Example response | Lookup | Atomic changes and invariant |
|---|---|---|---|---|
| search | GET /v1/listings?city=Portland&from=2026-11-14T10:00:00Z&to=2026-11-14T11:00:00Z; public | 200 L7/S42 available | listings(city,id), slots(listing_id,starts_at,id), claims PK(slot_id) | Read only; display is not a claim |
| hold | POST /v1/holds, {slot_id:S42}; authenticated C8 | 201 H9, expires_at 2026-10-27T09:05:00Z; occupied gives 409 SLOT_UNAVAILABLE | slots PK(id), claims PK(slot_id) | Create H9 HELD and exclusive S42 claim together; C8 from identity; matching deadline |
| confirmation | POST /v1/holds/H9/confirm; C8 owns H9 | 202 B12 PENDING_PAYMENT; Location /v1/bookings/B12 | holds PK(id); attempts by booking | H9 CONSUMED, B12/P5 created, S42 claim PENDING_PAYMENT; payment UNKNOWN |
| reconciliation | POST /internal/payment-reconciliations/B12; payment service, recorded PAY4 | 200 B12 CONFIRMED only on established eligible success | bookings PK(id), attempts unique(provider_ref) | Verify P5/PAY4 association, caller, amount/currency and provider result; confirm B12 and claim together with outbox; unknown stays pending |
| cancellation | POST /v1/bookings/B12/cancel; C8 or authorized operator | 200 B12 CANCELLED | bookings PK(id) | From CONFIRMED, cancel and remove S42 claim together; retain history; refund status separate |

The October hold deadline and November search interval are *source example times*,
not a recorded wall-clock execution or a promise that a hold lasts to appointment
start. This example assumes an October allocation for a future November slot;
actual source request clock is unspecified. No clock measurement or normalized
replacement timestamp has been invented. Response, hold and claim expiry agree.

Idempotency requirement (L70/L72): persist scoped operation identity, fingerprint
and outcome; same-intention repeat recovers outcome, changed payload conflicts;
one confirmation per hold protects even a new key. Preserve UNKNOWN provider
outcomes and original payment reference/key; reconcile before a new charge.
Exact header, scope, retention and in-progress recovery policy need final design
agreement. This is not implemented by an HTTP server in this portfolio.
