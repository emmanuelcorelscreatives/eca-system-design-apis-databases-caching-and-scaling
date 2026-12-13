# Data and ownership — capstone-example-v1

L69 model: listings(id,city); slots(id,listing_id,resource_id,starts_at);
holds(id,slot_id,customer_id,state,expires_at);
bookings(id,hold_id,slot_id,customer_id,state);
payment_attempts(id,booking_id,provider_ref,state);
slot_claims(slot_id PRIMARY KEY,customer_id,hold_id,booking_id,state,expires_at).
A released slot has no current claim; historical holds/bookings remain.

## Guarded transaction obligations, not executable DDL

At the authoritative writer, a single unique slot claim serializes allocation.
Hold creation and claim creation commit together or neither does. Recheck the
DB clock and owner while holding the relevant guard. Before confirmation or
reconciliation the current claim must still match customer/hold/booking and be
unexpired; expiry boundary cannot be overridden by a slow provider result.
Consumed hold is not released inventory: PENDING_PAYMENT claim still protects S42.
Confirmation and its outbox event must be atomic; cancellation releases the claim
with historical booking update. One successful confirmation/payment intention
per hold and durable request outcomes are additional obligations, not supplied
by a primary key on slot alone. Expired pending attempts remain for reconciliation.

## State trail (designed snapshots)

| Step | Claim S42 | H9 | B12 | P5 |
|---|---|---|---|---|
| search | absent | absent | absent | absent |
| hold | C8/H9 HELD, deadline 09:05 | HELD | absent | absent |
| confirmation | C8/H9/B12 PENDING_PAYMENT, same deadline | CONSUMED | PENDING_PAYMENT | UNKNOWN, PAY4 |
| eligible verified approval | C8/H9/B12 CONFIRMED | CONSUMED | CONFIRMED | SUCCEEDED, PAY4 |
| cancellation | absent | CONSUMED history | CANCELLED history | SUCCEEDED history, refund unspecified |

Indexes: city -> listings(city,id); listing+range -> slots(listing_id,starts_at,id);
active claim -> PK(slot_id); ID lookup -> entity PK; attempts for booking ->
payment_attempts(booking_id); provider reference -> unique(provider_ref).
Actual query plans, locking/isolation, clock freshness, uniqueness constraints
for request/payment intentions and outbox/receipt durability still require an
implementation and isolated validation. A static diagram does not enforce them.
