# Worked review/handover — capstone-example-v1

Reviewer/date: **not supplied**. This is a written teaching example, not an
independent peer review. Proposed owner for follow-up: learner/reviewer to assign.

## Three challenges, worked answers

1. **Two customers request one slot.** Affected: data.md, api.md, architecture.md,
   validation.md V3, adr-003. Guarded authoritative allocation and PK(slot_id)
   permit one current claim; return one hold and one conflict. Risk: separate
   read/write or instance-local ownership would double allocate. Required change
   if guard absent: repair data transaction and matching diagrams/contracts first.
   Evidence pending; no blocker closure merely from this explanation.
2. **Payment timed out; customer repeats.** Affected: api.md, data.md,
   reliability.md, V4/V5. Persist original request identity/fingerprint/outcome,
   one payment intention per hold, UNKNOWN provider reference/key. Recover outcome
   or return pending; reconcile before a new charge. Risk: timeout-as-failure
   creates duplicate money effects. Missing repeat/recovery protection is a safety
   blocker regardless of score. Implementation/retention and evidence pending.
3. **Cache lost at peak.** Affected: estimates.md, reliability.md, V6, adr-004.
   On L70's separate assumed 400-search case cap origin at100/s, refuse300;
   reserve8 confirmations out of30 writer units, admit22/refuse18 holds.
   Customer gets bounded busy guidance, not false success. Risk: unrestricted
   fallback overloads DB. Actual limits/test/owner assignment pending; revise
   budget if safe capacity is not supported. Do not apply to another case silently.

## Rubric and blockers

Requirements/estimates __/15; API/data __/20; correctness/failure __/25;
performance/scaling/cost __/20; communication __/20. Total **unscored**; source
suggested70/100 is subject to safety blockers. A hypothetical80 with duplicate
allocation is NOT acceptance. Actual reviewer score, references and disposition:
pending. No payment or concurrency evidence attached.

## Handover checklist / revision order

Follow L72 ninety minutes: organize10, consistency20, safety15, score10,
rehearse15, written challenges15, package5. Fix source documents first, then
ADRs/diagrams/README/defense/responses. Four ADRs and all linked source definitions
are present; rendered images not produced or validated. Independent peer comments,
measured validation, timed ten-minute defense and final acceptance remain pending.
Archive listing/integrity/delivery not performed here; the checker creates and CRC-checks a separate in-memory
archive without writing a ZIP to disk. Parent alone controls any public packaging/adoption. Keep prior
revision comments; never convert this model's static checks into reviewed signoff.
