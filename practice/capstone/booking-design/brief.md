# Brief — capstone-example-v1

Purpose: customers browse fixed slots, hold one, and confirm after approved
payment. Operators create non-overlapping one-unit slots. At most one active
claim per slot; browsing is not allocation. One write region, authoritative
Booking DB clock. Exclude renewal, variable capacity, overlapping/user-created
slots, waitlists, rescheduling and simultaneous multi-region writes.

## Explicit policy selection

L67 script leaves unagreed hold duration open; its companion worksheet specifies
five minutes, nonrenewable. This worked package **selects the worksheet's five
minutes as a proposed example policy**, not a newly agreed requirement. Pending
payment does not extend it. At expiry, unresolved payment cannot preserve or
reacquire another customer's slot; late approval needs refund/manual resolution.
Neither source nor this example proves such a refund completed.

## Proposed acceptance, not results

Worksheet targets remain proposed: 150 browse/s for 30 minutes with >=95% within
400ms; 25 hold attempts/s for 30 minutes with >=95% within 600ms, plus 80/s hot-slot
attempts for 30 seconds, conflicts reported separately. No two active owners.
Eligible confirmations (valid hold when approval arrives) >=99.9% visible within
30 seconds over seven days. External browse/hold checks >=99.9% success over
30 days, valid conflicts not server failures. Agreement and all measurements:
**pending**. Existence of these targets does not prove deployment meets them.

Workload assumptions and separate contextual variants: [estimates.md](estimates.md).
Open choices: hosting products, measured limits, pricing, provider interface,
authentication integration, retention, refunds and permitted cancellation window.
None is silently resolved by a polished diagram.
