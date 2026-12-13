# 58. Design Load and Failure Tests

[Course index](../../../../README.md)

## Learning objective

Specify realistic workload and fault scenarios with measurable pass conditions.

## Materials

- [booking-test-plan.md](resources/01-booking-test-plan.md) — A reusable workload, fault, pass-condition, and evidence record.
- [booking-load.js](resources/02-booking-load.js.txt) — A k6 starting point with independent arrival-rate scenarios, correlated hold-to-confirm requests, and explicit thresholds. k6 documents arrival-rate pacing ([grafana.com](https://grafana.com/docs/k6/latest/using-k6/scenarios/executors/ramping-arrival-rate/?utm_source=openai)), tagged thresholds ([grafana.com](https://grafana.com/docs/k6/latest/using-k6/thresholds/?utm_source=openai)), unique scenario iteration IDs ([grafana.com](https://grafana.com/docs/k6/latest/javascript-api/k6-execution/?utm_source=openai)), dropped-iteration measurement ([grafana.com](https://grafana.com/docs/k6/latest/using-k6/scenarios/concepts/dropped-iterations/?utm_source=openai)), and environment input through `-e` ([grafana.com](https://grafana.com/docs/k6/latest/using-k6/environment-variables/?utm_source=openai)).

## Check your understanding

Your claims can be challenged under realistic conditions.

## Next lesson

Next, plan changes that are safe to release.

## Machine-readable practice copies

Original downloads above retain their teaching wrappers. Use the practice copies for parsing,
and see the [offline setup and expected checks](../../../../practice/machine_assets/README.md)
for prerequisites, lesson-specific inputs and integration limitations.

- [booking-load.js](practice/booking-load.js)
