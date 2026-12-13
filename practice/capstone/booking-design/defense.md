# Defense — capstone-example-v1

Recommendation: modular monolith at launch; single Booking DB inventory writer.
Strong alternative: independent services allow separate releases and scaling;
chosen launch consequence: modules cannot release independently. This recommendation
is not universal and has no measured cost/latency advantage here.

| Minute | Content and pointer |
|---|---|
| 1 | scope, fixed slots and proposed targets: brief.md |
| 2 | ownership/failure domains: architecture.md; adr-001 |
| 3–4 | unique claim, pending payment, expiry: data.md; reliability.md; adr-003 |
| 5 | L7/S42/C8/H9/B12/P5/PAY4 API trail: api.md |
| 6–7 | separate demand cases, unknown prices: estimates.md |
| 8 | unrun reliability validation: validation.md |
| 9 | strongest rejected alternative and accepted costs: decisions |
| 10 | revisit on measured bottleneck or release needs; conclude |

“The availability screen helps a customer choose; only the authoritative write
allocates. One customer can acquire the slot; the other conflicts.” Point to V3,
not a fictitious successful test. A repeated confirmation follows durable request
identity and provider reconciliation, not a new charge on timeout.

Performance evidence: modeled workloads, assumed safe limits, proposed targets;
representative peak test NOT TESTED. Reliability: design rules and pending tests,
not a recovery result. Scaling: inspect application saturation, DB waits and
hot allocation contention before adding instances. Cost: unpriced unknowns.
Revisit if representative peak misses its agreed target, writer contention
persists after focused fixes, or separate releases justify added coordination.
No defense was timed, recorded or delivered in this worked example.
