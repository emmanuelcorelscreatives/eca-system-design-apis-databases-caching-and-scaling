# Validation plan — capstone-example-v1

Local static checks validate document inventory, authored case consistency,
arithmetic and evidence hygiene only. Service evidence for every row remains
**pending**, not passed. No loads, provider calls or controlled faults executed.

| ID | Scenario/conditions | Expected evidence/pass condition | Execution |
|---|---|---|---|
| V1 | L67 browse 150/s, 30 min | >=95% <=400ms, achieved rate and window retained | pending |
| V2 | L67 hold 25/s,30 min plus separate 80/s hot-slot burst,30s | >=95% <=600ms on agreed mix; conflicts separate; one owner at all times | pending |
| V3 | last-slot two clients and reverse winner | one allocation/one conflict; authoritative count never >1 | pending |
| V4 | lost confirmation response: same key, concurrent same key, different key | one booking/payment intention; changed payload conflict; recorded outcome reused | pending |
| V5 | timeout and late approved outcome beyond expiry | retain UNKNOWN until verified; no second charge or ownership displacement; explicit unresolved refund path | pending |
| V6 | stale view, then separate complete cache outage, L70 case | conflict on occupied slot; 100/s assumed origin cap and 22/s assumed hold admission challenged with actual resource measurements | pending |
| V7 | worker accepted email, receipt/ack uncertainty | no second booking; original external outcome reconciled, no unsupported exactly-once claim | pending |
| V8 | writer loss during confirmation | stop writes; recover and inspect committed records; no second owner/charge | pending |
| V9 | L67 eligible confirmations over 7d; checks over 30d | >=99.9% within30s for eligible; >=99.9% endpoint success, agreed exclusions | pending |

Before execution: agreed targets, isolated fixture, authoritative clock and
contract, source version, safe stop limits, resource budgets, payment-test mode,
reset procedure, run ID, observation windows and artifact paths must be supplied.
None is substituted by a hypothetical document score. Compare costs with the
same demand case as capacity; leave unpriced terms unknown. L71's separate
120/12/500ms illustration must have its own conditions if ever tested.
