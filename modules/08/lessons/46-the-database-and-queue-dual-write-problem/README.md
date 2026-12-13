# 46. The Database-and-Queue Dual-Write Problem

[Course index](../../../../README.md)

## Learning objective

Compare direct publishing with a transactional outbox across failure points.

## Materials

- [Booking outbox practice SQL](resources/01-Booking-outbox-practice-SQL.txt) — Reproduce the two database commits and inspect the persisted event obligation in a PostgreSQL practice database.
- [Dual-write failure-point check](resources/02-Dual-write-failure-point-check.txt) — Compare direct publishing and an outbox when reviewing a booking design.

## Check your understanding

A committed booking can retain a recoverable event obligation.

## Next lesson

Next, manage ordering, backlogs and messages that fail repeatedly.
