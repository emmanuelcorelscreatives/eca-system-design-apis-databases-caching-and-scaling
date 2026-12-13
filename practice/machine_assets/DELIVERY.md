# Local handoff and exact-byte freeze

This package is a staged student-material successor, **not a publication or
integration result**. Parent alone reviews and adopts it. Original wrappers,
commands and source distinctions remain intact; no old service commands were run.

## Offline setup and expected results

From the repository root:

```sh
python3 practice/machine_assets/check_source_review.py -v
python3 practice/machine_assets/check_assets.py -v
python3 practice/machine_assets/check_evidence_template.py -v
node --input-type=module --check < modules/10/lessons/58-design-load-and-failure-tests/practice/booking-load.js
node practice/machine_assets/check_k6.mjs
```

Expected: **3**, **8**, and **1** Python checks pass respectively; JavaScript
syntax emits no output; Node mocks report PASS including four response-contract
cases. Python 3.10+ is required; the asset suite needs preinstalled PyYAML and
JavaScript checks need Node 18+. No package installation or network dependency
is part of this workflow. Optional `timeout` bounds in private receipts are
Linux conveniences, not additional student dependencies.

## Expected is not actual

[evidence-template.json](evidence-template.json) extracts an **unrun worksheet**
from the saved lesson58 test plan. `expected` values are design assumptions;
`actual` fields are null or empty until a separately authorized measured run.
Zero expected duplicate charges is not a receipt proving zero charges occurred.
The offline template check validates worksheet consistency, not the application.

The template separates ordinary load from contention, duplicate requests,
provider timeout, cache loss and worker crash. Baseline and peak fault cases
need independent evidence; all-run percentiles are insufficient for peak-window
acceptance. The original worker example says restart after 120 seconds and
clear backlog within 300 seconds after restart. Neither event occurred here.
Do not execute faults, old commands, container starts or localhost calls to
complete this worksheet. Do not mark an outcome PASS from these parsing checks.

## Freeze and parent delivery map

The course-private `delivery-freeze-20261212.json` enumerates repository-relative
paths, byte sizes, SHA256 and roles for all four lesson pages, their source
wrappers, extracted practice copies and shared offline material. It also records
the exact Git commit, private source-receipt hashes and extraction relationships.
It lives **outside** the student repository to avoid a self-referential hash.
The freeze is an audit inventory, not permission to upload any listed file.

Roles distinguish original documentary wrappers from extracted content and the
loopback-guarded k6 adaptation. Parents should retain wrappers and package the
practice copies with their setup and warnings; do not silently replace originals
or relabel the adaptation as byte-identical source. Whole-repository packaging
also needs its existing course navigation and other course materials; this map
covers only the four-lesson scope, not the entire course.

Original wrappers include historical commands. Retain them as documentary
sources, not executable setup scripts. The lesson39 HTTP development stack is
not a production template. Runtime Flask/Redis/PostgreSQL, Docker, RabbitMQ,
promtool, k6, provider correctness and measured performance remain unverified.
No public delivery, media work, service change, cloud resource or paid operation
is included in this handoff.
