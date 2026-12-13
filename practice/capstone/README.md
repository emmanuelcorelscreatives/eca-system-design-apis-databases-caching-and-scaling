# Capstone 67–72: assemble, challenge and hand over

The original lesson worksheets are retained and sufficient as references. This
**new supplement** assembles them into a usable portfolio; it does not replace
source scripts or report service acceptance. Read all original materials from
[lesson 67](../../modules/12/lessons/67-review-the-final-design-brief/README.md)
through lesson 72, then use [the starter](starter.json). Save your own copy and
fill its nulls, keeping actual measurements null until independently observed.
Compare with the [worked portfolio](booking-design/README.md) after attempting it.

## Setup and bounded offline checks

Python 3.10+ standard library only, no install. From the repository root:

```sh
python3 practice/capstone/check_portfolio.py
python3 practice/capstone/test_portfolio.py -v
```

Expected: the checker prints `STATIC_OK_UNRUN` and modeled arithmetic only;
the tests report **4 PASS**. No HTTP, workload, faults, payment or provider calls,
services, external diagrams, recordings or publications occur. The checker does
not render Mermaid, run SQL, exercise concurrency or grade prose quality.

## Deliverable and exercise order

1. L67: classify promises, proposed targets and unknowns in the starter. Explain
   the source duration variant before freezing a single policy.
2. L68: reuse the seven existing diagram definitions; trace the same components
   across them. The original purpose says eight definitions but supplies seven
   plus a cross-view checklist. Do not invent an eighth diagram or claim rendered
   images exist. Local text copies are in the solution's `diagrams/` directory.
3. L69: complete all five request/caller/lookup/change/invariant rows, preserving
   L7/S42/C8/H9/B12/P5/PAY4. Reconcile the synchronous success narrative with the
   pending-payment API variant without claiming acceptance is confirmation.
4. L70: answer each failure scenario and separately calculate its illustrative
   cache-loss/writer budget. Do not merge it with L67's planning table.
5. L71: defend a modular monolith fairly against services, with unknown cost
   inputs and explicit revisit triggers. Its 120/12/500ms illustration is not
   the capstone's agreed demand or an observed result.
6. L72: supply four ADRs, a ten-minute defense outline, three written challenges,
   and a peer-review/handover form. A high score cannot waive a safety blocker.

The [worked review](booking-design/review.md) is a **sample answer**, not evidence
of a peer's approval. A local `STATIC_OK_UNRUN` result is not readiness or a
suggested score. Keep revision `capstone-example-v1` on all worked artifacts.

## Source and evidence boundaries

[source-map.json](source-map.json) records six saved objectives, scripts' hashes,
scene counts and seven original resource hashes. Private inspection receipts
also bind every saved scene. [diagram-extracts.json](diagram-extracts.json) maps
exact source sections to seven `.mmd` copies. Other worked files are authored
examples synthesizing the saved case, not original downloads or recovered runs.

The existing [booking model](../booking_design/README.md) illustrates only a
bounded subset; it lacks cancellation, real provider reconciliation, retained
external-call claims and distributed-clock validation. Its local SQLite tests
are not capstone acceptance evidence. No new tenant, load, payment, cost or
availability measurement is invented here.
