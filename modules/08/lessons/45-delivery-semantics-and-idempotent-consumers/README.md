# 45. Delivery Semantics and Idempotent Consumers

[Course index](../../../../README.md)

## Learning objective

Specify acknowledgement timing and deduplication for at-least-once delivery.

## Materials

- [demo.py](resources/01-demo.py) — Run a RabbitMQ redelivery and durable consumer-deduplication exercise.
- [Run the redelivery exercise](resources/02-Run-the-redelivery-exercise.txt) — Provide the commands and the evidence to check at each step.

## Check your understanding

Redelivery need not repeat a business effect.

## Next lesson

Next, close the gap between a database commit and publishing.

## Python source files

These copies remove the download wrapper from the supplied Python source. Syntax is checked; dependencies, fixtures and runtime behavior still require the lesson-specific checks. Read the resource instructions before running anything.

- [demo.py](practice/demo.py)
