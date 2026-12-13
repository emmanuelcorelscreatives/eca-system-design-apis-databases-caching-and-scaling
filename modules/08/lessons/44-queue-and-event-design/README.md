# 44. Queue and Event Design

[Course index](../../../../README.md)

## Learning objective

Define a versioned message contract with producer, consumer, correlation ID and owner.

## Materials

- [routing.txt](resources/01-routing.txt) — Compare a competing-worker task queue with two event subscribers.
- [booking.confirmed.v1.json](resources/02-booking.confirmed.v1.json) — Copyable example of the completed versioned booking event.
- [message-contract.txt](resources/03-message-contract.txt) — Copyable ownership, routing, field, and version agreement for the example event.

## Check your understanding

Background messages have identifiable contracts and owners.

## Next lesson

Next, make consumers safe when messages repeat.

## Machine-readable practice copies

Original downloads above retain their teaching wrappers. Use the practice copies for parsing,
and see the [offline setup and expected checks](../../../../practice/machine_assets/README.md)
for prerequisites, lesson-specific inputs and integration limitations.

- [booking.confirmed.v1.json](practice/booking.confirmed.v1.json)
