System Design: APIs, Databases, Caching and Scaling — Lesson 58: Design Load and Failure Tests
Resource: booking-test-plan.md
Purpose: A reusable workload, fault, pass-condition, and evidence record.

# Booking load and failure test plan

Environment to fill before each run
- Isolated staging deployment and application version: ______
- Application instance count and configuration: ______
- Database size, configuration, and seeded-record counts: ______
- Cache configuration and tested origin read capacity: ______
- Payment test dependency and application call deadline: ______
- Notification worker count and durable-work location: ______
- Test start time, run ID, and fixture reset procedure: ______
- Contract-specific endpoint paths, request fields, success statuses, and conflict status: ______
- Actual listing IDs: `listing-ids.json`; at least 100 varied, valid listings.
- Actual available slot IDs: `slot-ids.json`; at least 5,000 distinct, disposable slots for the example run. Confirm fixture sufficiency before starting. Restore fixture state before every repeat.

Ordinary workload
| Phase | Duration | Listing reads/s | Slot reads/s | Hold attempts/s | Expected confirmations/s* |
|---|---:|---:|---:|---:|---:|
| Baseline | 1 min | 60 | 30 | 8 | about 2 |
| Ramp | 1 min | 60→120 | 30→60 | 8→16 | about 2→4 |
| Peak | 2 min | 120 | 60 | 16 | about 4 |
| Recovery ramp | 1 min | 120→60 | 60→30 | 16→8 | about 4→2 |

*Confirm one in four successful holds. Failed holds reduce confirmations; record the achieved rate. Ordinary holds use distinct available slots. Vary valid listing IDs and representative search filters. Track generated background-work rate, queue depth, and worker throughput separately.

Example pass conditions, to replace with the design contract's targets
- Listing reads: p95 < 400 ms; p99 < 900 ms.
- Slot reads: p95 < 500 ms; p99 < 1,000 ms.
- Hold and confirmation requests combined: p99 < 1,200 ms; separate them for a contract with different targets.
- Successful checks for ordinary requests: 100%; dropped iterations: 0. Investigate fixture or generator problems before attributing a failure to the application.
- Record achieved arrival rate and request count for each journey and each phase. Apply peak latency conditions to the peak window separately; an all-run percentile does not establish a peak-window pass.

Controlled contention, separate from the ordinary workload
- Prepare one newly available slot. Release requests from two different customers at the same instant; repeat with fresh slots.
- Pass: exactly one successful owner, one contract-defined conflict, and exactly one active owner in authoritative records per trial. Preserve request IDs, responses, and the database verification.

Duplicate-request case
- Repeat a booking request with the same customer, idempotency key, and payload; also send a concurrent pair. Then reuse the key with a different payload.
- Pass: matching requests resolve to the same stored booking outcome, with one booking and one payment effect. A different payload returns the contract-defined conflict. Verify effects in authoritative records, not solely in responses.

Provider timeout; run at baseline and peak separately
- Configure the test payment dependency to exceed the application's call deadline. Record injection and removal timestamps.
- Pass: uncertain payment remains pending until reconciled; zero duplicate charges; zero confirmations lacking the required payment result. Record affected-request count, reconciliation delay, and unaffected browsing latency.

Cache loss; run at baseline and peak separately
- Disable the isolated test cache; record injection and restoration timestamps and the tested safe origin capacity.
- Pass: zero incorrect confirmed allocations; origin traffic at or below that capacity; overload receives the contract's bounded degraded response. Record read latency during loss and time to return to the normal target after restoration.

Worker crash; run at baseline and peak separately
- Stop the notification worker after a booking event is durably ready. Restart it two minutes later.
- Pass: zero lost events, zero duplicate notification side effects, and backlog cleared within five minutes after restart. Check booking-response targets during the outage. Record queue depth, event IDs, and actual notification outcomes.

Evidence for each run
- Intended versus achieved arrivals and dropped iterations, by phase: ______
- p95 and p99 by journey and peak window: ______
- HTTP outcomes and authoritative allocation/booking checks: ______
- Fault trigger, removal, and recovery timestamps: ______
- Origin rate, queue depth, provider outcomes, and trace locations: ______
- Pass, fail, or invalid run, with reason: ______

Verified course plan date: 2026-10-27