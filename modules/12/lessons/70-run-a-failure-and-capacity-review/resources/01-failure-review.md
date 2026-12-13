System Design: APIs, Databases, Caching and Scaling — Lesson 70: Run a Failure and Capacity Review
Resource: failure-review.md
Purpose: A reusable failure-and-capacity review record for the booking architecture.

# Failure and capacity review

Use each scenario to record a design decision and the evidence a test must produce. Expected outcomes below are review expectations, not test results.

## Last available slot
Starting condition: One slot is free; customers A and B have both seen it as free.
Failure event: Both request a hold concurrently.
Required outcome: Atomic allocation at the PostgreSQL writer leaves at most one active owner. The other request conflicts.
Decision: ____________________
Evidence to collect: Both request timelines; committed ownership records; active-owner count throughout the test.

## Duplicate confirmation
Starting condition: A valid hold is being confirmed.
Failure event: The response is lost; retry with the same idempotency key, then test a different key against the same hold.
Required outcome: The same-key retry recovers the recorded operation outcome. The hold permits only one successful confirmation, with no duplicate payment attempt.
Decision: ____________________
Evidence to collect: Persisted request record; booking count; hold state; payment reference and attempt count.

## Payment timeout and late success
Starting condition: Confirmation has initiated a Stripe payment operation.
Failure event: The application call times out; provider success is learned after hold expiry.
Required outcome: Preserve the payment reference and pending or unknown state while reconciling. Never allocate a slot owned by someone else. Resolve payment without a booking through the chosen refund or manual-resolution path.
Decision: ____________________
Evidence to collect: Payment intent and idempotency key; provider status; expiry and ownership timeline; final resolution record.

## Stale availability
Starting condition: Redis still displays a slot as free after a successful allocation.
Failure event: Another customer requests a hold from the stale view.
Required outcome: PostgreSQL rejects the conflicting allocation; refresh the displayed availability.
Decision: ____________________
Evidence to collect: Cached value; writer decision; conflict response; subsequent display.

## Cache unavailable
Starting condition: Search traffic normally benefits from Redis.
Failure event: Redis becomes unavailable at peak demand.
Required outcome: Bound origin-backed search; refuse excess searches with client guidance rather than overrun the origin. Inventory writes remain subject to their own admission limit.
Decision: ____________________
Evidence to collect: Search arrivals and admissions per second; origin read rate; response outcomes and latency.

## Worker redelivery
Starting condition: A worker has a booking-notification event.
Failure event: Notification is sent, but the RabbitMQ acknowledgement is lost; the event is redelivered.
Required outcome: No second booking. Check the recorded action and resolve any uncertain external notification outcome; do not assume exactly-once delivery.
Decision: ____________________
Evidence to collect: Event identifier; notification action record; acknowledgement timing; outbound provider reference; number of notifications observed.

## Peak-demand capacity: illustrative assumptions
Peak arrivals per second: 400 searches + 40 holds + 8 confirmations.
Assumed search-cache hit rate: 90%. Normal origin search reads: 400 × (1 − 0.90) = 40/s.
Cache-loss origin demand: 400/s. Assumed safe origin limit: 100 reads/s. Unrestricted demand/limit: 4×. Decision to examine: cap fallback at 100/s; refuse excess search demand.
Assumed safe writer limit: 30 booking-related writes/s. Demand: 40 + 8 = 48/s. Decision to examine: reserve capacity for 8 confirmations/s; admit up to 22 holds/s; bound or reject the remaining 18 hold attempts/s.
These are assumptions, not measured limits. Load test to replace them: ____________________
Evidence to collect: Arrival rates, admitted rates, writer and origin utilization, latency, errors, and correctness of slot ownership.

## Database-writer loss
Starting condition: A confirmation is in flight against the PostgreSQL writer.
Failure event: The writer becomes unavailable before the application knows whether the transaction committed.
Required outcome: Stop new inventory-changing writes. Preserve the uncertain operation; reconnect after safe writer recovery and inspect authoritative booking and request records before resolution. Do not report an unverified success.
Decision: ____________________
Evidence to collect: Failure and recovery timeline; pending and rejected requests; reconnection; final booking owner; payment attempt count.

## Review completion
For every scenario, identify the decision owner: ____________________
Record which expected outcomes have been tested and where their evidence is stored: ____________________
Record unmeasured capacity assumptions and the load test that will replace them: ____________________

Verified course plan date: 2026-10-27