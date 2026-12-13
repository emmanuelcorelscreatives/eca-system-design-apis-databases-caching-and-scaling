# 40. Health Checks and Connection Draining

[Course index](../../../../README.md)

## Learning objective

Define distinct readiness, liveness and in-flight request draining behavior.

## Materials

- [app.js](resources/01-app.js.txt) — Runnable, dependency-free example of separate health responses and graceful handling of an accepted request.
- [booking-health.yaml](resources/02-booking-health.yaml) — Two-instance Kubernetes Deployment, health probes, termination hook, and Service for the demonstration.
- [Demonstration commands and checks](resources/03-Demonstration-commands-and-checks.txt) — Run the two health-check tests and the in-flight replacement test against a disposable Kubernetes cluster.

## Check your understanding

Traffic can move away from unhealthy instances safely.

## Next lesson

Next, decide when to scale and when to push back.
