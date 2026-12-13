# 57. Build Actionable Alerts

[Course index](../../../../README.md)

## Learning objective

Define alerts with thresholds, an owner and a first diagnostic action.

## Materials

- [alerts.yml](resources/01-alerts.yml) — Example Prometheus rule for a sustained, sufficiently sampled booking-confirmation failure signal.
- [alerts.test.yml](resources/02-alerts.test.yml) — Simulated Prometheus samples that specify when the example alert must remain pending and when it may fire.
- [alert-policy-worksheet](resources/03-alert-policy-worksheet.txt) — A fillable action-oriented alert policy with the lesson’s proposed booking examples.

## Check your understanding

An alert points to someone’s next action.

## Next lesson

Next, test the workload and failure claims.

## Machine-readable practice copies

Original downloads above retain their teaching wrappers. Use the practice copies for parsing,
and see the [offline setup and expected checks](../../../../practice/machine_assets/README.md)
for prerequisites, lesson-specific inputs and integration limitations.

- [alerts.yml](practice/alerts.yml)
- [alerts.test.yml](practice/alerts.test.yml)
