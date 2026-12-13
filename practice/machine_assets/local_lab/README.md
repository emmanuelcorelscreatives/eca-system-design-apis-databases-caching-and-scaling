# Four saved lessons, one local-only practice lab

Use Python 3.10+ with its standard `sqlite3` module. No installs, Node, PyYAML,
services, tokens, seeded network application, or external requests are needed.
From the repository root:

```sh
python3 practice/machine_assets/local_lab/run_lab.py
python3 practice/machine_assets/local_lab/test_lab.py -v
```

The output is JSON matching [expected.json](expected.json); **three tests**
should pass. [inputs.json](inputs.json) is all the supplied input, including
repository-relative paths to two existing extracts. Copy the lab with the
original directory structure, or use the full staged repository. Run only these
Python commands for this exercise; no historical service command is necessary.

| Lesson | Reused source and distinction | Expected outcome |
|---|---|---|
| 39 | Existing SQL extract; new abstract signed-session and server-store trace based on source identity and 900-second TTL | Both session modes retain identity across the modeled replacement; server lookup works at 899 and is empty at 900, and is empty after logout; one `BK-204` booking |
| 44 | Existing versioned JSON event; queue labels from pinned routing worksheet | One competing worker takes the task; one copy of `evt-1042` is made for each subscriber queue |
| 57 | Transcribed saved one-minute samples and rule parameters; separate new missing-sample example | Saved case pending at 8, firing at 9. Missing demo resets at 4, pending at 9, firing at 10 |
| 58 | Transcribed stages and index-based selection from the saved script; 409 response is a new toy input | Scheduled counts `28800/14400/3840`; 960 confirmation opportunities if all holds succeed; sample indices 0 and 8 selected |

See the [source review](../SOURCE-REVIEW.md) for exact saved objectives, the
[extraction manifest](../extraction-manifest.json) for original relationships,
and [exercises and solutions](SOLUTIONS.md) after predicting the results. These
runnable models are **new supplements**, not unchanged extracts of Flask, Redis,
RabbitMQ, PromQL or k6. The original wrappers and prior extracts are unchanged.

## Model boundaries

- L39 uses a Boolean standing in for an already verified session, one in-memory
  dictionary, an integer logical clock and fresh SQLite memory. No signing,
  authentication, cookies, crossed process boundaries, TTL clock skew, or Redis or
  PostgreSQL semantics are verified. The logout trace checks deletion at a time
  before expiry, independently of the expiry observation; it does not run a
  wall-clock timeline backwards or model stale copies of signed cookies.
- L44 deque scheduling is sequential. It does not establish distributed ordering,
  retry, durability, acknowledgement, exactly-once delivery, or atomic consumer
  idempotency. A repeated event ID alone does not make side effects idempotent.
- L57 one-minute arithmetic uses an explicit teaching rule that a `null` input
  resets continuity. Real Prometheus missing/stale metrics or vector matching
  may behave differently. No live rule engine or alert delivery is tested.
- L58 integrates an ideal rate curve; no VUs, generator scheduling, concurrent
  writers, distributed clocks, request replay, payment reconciliation, HTTP,
  measured latency or authoritative booking effects. The actual model selects
  every fourth *scheduled index* if the hold succeeded; it does not count every
  fourth success. This preserves the distinction from the prose approximation.
- Any real distributed concurrency, clock/deadline source, idempotency scope,
  retention and uncertain-outcome reconciliation must be specified and verified
  independently. No component here provides a production booking contract.
