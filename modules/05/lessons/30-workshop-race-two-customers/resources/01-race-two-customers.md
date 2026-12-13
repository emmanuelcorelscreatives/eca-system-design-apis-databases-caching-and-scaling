System Design: APIs, Databases, Caching and Scaling — Lesson 30: Workshop: Race Two Customers
Resource: race-two-customers.md
Purpose: Record the state rules, transaction sketch, four predicted timelines, and recovery checks from the workshop.

# Slot and payment rules
Slot: S-17
Customers: Ada, Ben
Slot states: FREE, HELD, PAYMENT_PENDING, CONFIRMED
Valid owner: at most one customer while HELD, PAYMENT_PENDING, or CONFIRMED; none while FREE.
HELD and PAYMENT_PENDING carry owner, hold_id, and deadline. Payment attempts remain recorded after release.
Example policy: PAYMENT_PENDING has a ten-minute deadline. Use the database clock for every deadline decision.

# Transaction sketch to revise
Hold: BEGIN; lock slot; read database clock; if FREE, write HELD, owner, hold_id, deadline; otherwise conflict; COMMIT.
Start confirmation: find hold and existing attempt; lock slot, then attempt where present; require matching unexpired HELD; persist one attempt, write PAYMENT_PENDING and deadline; COMMIT; call provider outside the slot transaction using the stored attempt identity. A repeat uses the existing attempt.
Verified payment success: lock slot, then attempt; if matching PAYMENT_PENDING and before deadline, write CONFIRMED; otherwise persist success and refund_required without assigning the slot; COMMIT.
Expiry: lock slot; read database clock; if HELD or PAYMENT_PENDING and overdue, write FREE while retaining the attempt for reconciliation; COMMIT. If verified success arrives after release, refund it. Keep refund_required until refund status is verified; distinguish refund_requested from refund_confirmed.

# Trace 1 — competing holds
Initial state: S-17 FREE.
Ada: reads free display -> begins -> locks S-17 -> writes HELD -> commits.
Ben: reads free display -> begins -> waits -> locks S-17 -> sees HELD -> conflict.
Swap the lock winner and repeat. Expected invariant: exactly one valid owner. Payment action: none.

# Trace 2 — duplicate confirmation
Initial state: S-17 HELD by Ada, unexpired.
Request 1: locks S-17 -> records P-9 -> writes PAYMENT_PENDING -> commits.
Request 2: waits -> reads existing P-9 -> returns its current outcome; does not create P-10.
Verified P-9 success: confirm once if still matching and unexpired. Repeated notification: no second transition.

# Trace 3 — late payment
Initial state: Ada PAYMENT_PENDING with P-9; outcome unknown.
Expiry: after deadline, locks S-17 -> writes FREE -> retains P-9 for reconciliation.
Ben: may acquire S-17 after release.
Late verified P-9 success: does not confirm Ada or displace Ben; records refund_required. Track refund until confirmed.

# Trace 4 — expiry races payment success
Order A: verified success locks before deadline -> confirms Ada -> commits; expiry sees CONFIRMED and does nothing.
Order B: expiry locks after deadline -> writes FREE -> commits; verified success records refund_required, not confirmation.
Boundary: success locks after deadline but before expiry runs -> releases the expired pending slot and records refund_required.

# Review every committed step
Who owns S-17? Can a second transaction still claim FREE? Which durable attempt or refund record handles money without a booking? Revise the transaction sketch wherever an answer is missing, then rerun all four traces.

Verified course plan date: 2026-10-27