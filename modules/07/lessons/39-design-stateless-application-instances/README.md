# 39. Design Stateless Application Instances

[Course index](../../../../README.md)

## Learning objective

Specify where durable state and session information live when instances are replaced.

## Materials

- [compose.yaml](resources/01-compose.yaml) — Runs two replaceable application instances with a shared PostgreSQL database and Redis session store.
- [Dockerfile](resources/02-Dockerfile.txt) — Builds the local Flask lab application.
- [requirements.txt](resources/03-requirements.txt) — Pins the Python dependencies used by the lab.
- [init.sql](resources/04-init.sql) — Creates one authoritative, pre-existing example booking in PostgreSQL.
- [app.py](resources/05-app.py) — Provides signed-cookie and Redis-backed session examples plus a read-only PostgreSQL booking route.
- [lab-commands](resources/06-lab-commands.txt) — Reproduces the instance-replacement and session-revocation comparisons.

## Check your understanding

An instance can disappear without taking durable state.

## Next lesson

Next, remove or replace instances safely.

## Machine-readable practice copies

Original downloads above retain their teaching wrappers. Use the practice copies for parsing,
and see the [offline setup and expected checks](../../../../practice/machine_assets/README.md)
for prerequisites, lesson-specific inputs and integration limitations.

- [compose.yaml](practice/compose.yaml)
- [Dockerfile](practice/Dockerfile)
- [requirements.txt](practice/requirements.txt)
- [init.sql](practice/init.sql)
- [app.py](practice/app.py)
