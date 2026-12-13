# System Design: APIs, Databases, Caching and Scaling

Emmanuel Corels Academy

This intermediate, vendor-neutral course takes you from a booking-system brief to a defensible production design. Across 12 stages and 72 lectures—12 hours of planned video instruction—you will work through requirements, estimates, APIs, databases, concurrency, caching, scaling, events, reliability and operational readiness. Each stage produces a practical artifact for your final portfolio. Allow approximately 11–12 additional hours for independent exercises and the capstone. You need basic HTTP, API, relational-table and SQL knowledge; a diagramming tool, spreadsheet and text editor are enough to participate. Cloud deployment is not required.

## Using these materials

Work through the modules in order. Each lesson page identifies its objective and supplied resources. Read setup instructions in each resource before running commands; examples can be lesson-specific rather than parts of one runnable application. Use an isolated practice environment and synthetic data, not production credentials or systems. Cloud and hosted-service exercises may incur charges; review prerequisites and cleanup instructions first.

Expected results in exercises are expectations, not a claim that a test was executed on your machine. Retain your observations and compare them with the stated checks.

## Offline executable booking design pack

[Practice pack, setup, expected results and exercises](practice/booking_design/README.md)
connects capacity arithmetic, inventory invariants, idempotency and event recovery.
It runs with Python standard library only; no services or cloud account are needed.
Its local SQLite checks are not PostgreSQL, broker, provider or load-test evidence.

[Offline machine-readable practice assets](practice/machine_assets/README.md) for lessons 39, 44, 57 and 58 include extracted fixtures, setup and dependency gaps.

## Curriculum

### 1. Welcome, Requirements and Design Thinking

- [1. Course Introduction and Landing-Page Video](modules/01/lessons/01-course-introduction-and-landing-page-video/README.md)
- [2. Meet the Online Booking System](modules/01/lessons/02-meet-the-online-booking-system/README.md)
- [3. Ask Better Requirements Questions](modules/01/lessons/03-ask-better-requirements-questions/README.md)
- [4. Define Performance and Reliability Targets](modules/01/lessons/04-define-performance-and-reliability-targets/README.md)
- [5. Start Simple and Record Decisions](modules/01/lessons/05-start-simple-and-record-decisions/README.md)
- [6. Workshop: Agree the Design Contract](modules/01/lessons/06-workshop-agree-the-design-contract/README.md)

### 2. Capacity Estimates, Latency and Cost

- [7. Estimate Average and Peak Traffic](modules/02/lessons/07-estimate-average-and-peak-traffic/README.md)
- [8. Model Concurrency and Burst Demand](modules/02/lessons/08-model-concurrency-and-burst-demand/README.md)
- [9. Estimate Storage and Network Transfer](modules/02/lessons/09-estimate-storage-and-network-transfer/README.md)
- [10. Build a Latency Budget](modules/02/lessons/10-build-a-latency-budget/README.md)
- [11. Estimate Cost Without False Precision](modules/02/lessons/11-estimate-cost-without-false-precision/README.md)
- [12. Workshop: Test the Capacity Model](modules/02/lessons/12-workshop-test-the-capacity-model/README.md)

### 3. API Contracts and Trust Boundaries

- [13. Choose Resource Boundaries](modules/03/lessons/13-choose-resource-boundaries/README.md)
- [14. Design Requests and Responses](modules/03/lessons/14-design-requests-and-responses/README.md)
- [15. Separate Identity from Authorization](modules/03/lessons/15-separate-identity-from-authorization/README.md)
- [16. Design Idempotent Booking Requests](modules/03/lessons/16-design-idempotent-booking-requests/README.md)
- [17. Rate Limits and Abuse Controls](modules/03/lessons/17-rate-limits-and-abuse-controls/README.md)
- [18. Workshop: Review the API Contract](modules/03/lessons/18-workshop-review-the-api-contract/README.md)

### 4. Data Modeling, Indexes and Database Choices

- [19. Model the Booking Domain](modules/04/lessons/19-model-the-booking-domain/README.md)
- [20. Normalization and Read Models](modules/04/lessons/20-normalization-and-read-models/README.md)
- [21. Choose Relational and Non-Relational Stores](modules/04/lessons/21-choose-relational-and-non-relational-stores/README.md)
- [22. Design Useful Indexes](modules/04/lessons/22-design-useful-indexes/README.md)
- [23. Read Query Plans and Avoid Hidden Work](modules/04/lessons/23-read-query-plans-and-avoid-hidden-work/README.md)
- [24. Workshop: Defend the Data Model](modules/04/lessons/24-workshop-defend-the-data-model/README.md)

### 5. Transactions, Consistency and Double-Booking Prevention

- [25. Define the Inventory Invariant](modules/05/lessons/25-define-the-inventory-invariant/README.md)
- [26. Expose the Check-Then-Write Race](modules/05/lessons/26-expose-the-check-then-write-race/README.md)
- [27. Compare Concurrency Controls](modules/05/lessons/27-compare-concurrency-controls/README.md)
- [28. Design Holds and Expiry](modules/05/lessons/28-design-holds-and-expiry/README.md)
- [29. Coordinate Payment and Booking State](modules/05/lessons/29-coordinate-payment-and-booking-state/README.md)
- [30. Workshop: Race Two Customers](modules/05/lessons/30-workshop-race-two-customers/README.md)

### 6. Caching and Read Performance

- [31. Choose What to Cache](modules/06/lessons/31-choose-what-to-cache/README.md)
- [32. Compare Cache Strategies](modules/06/lessons/32-compare-cache-strategies/README.md)
- [33. Design Keys, TTLs and Invalidation](modules/06/lessons/33-design-keys-ttls-and-invalidation/README.md)
- [34. Handle Stampedes and Hot Keys](modules/06/lessons/34-handle-stampedes-and-hot-keys/README.md)
- [35. Survive Cache Failure](modules/06/lessons/35-survive-cache-failure/README.md)
- [36. Workshop: Review Stale Availability](modules/06/lessons/36-workshop-review-stale-availability/README.md)

### 7. Load Balancing and Scaling the Application

- [37. Trace the End-to-End Request Path](modules/07/lessons/37-trace-the-end-to-end-request-path/README.md)
- [38. Compare Vertical and Horizontal Scaling](modules/07/lessons/38-compare-vertical-and-horizontal-scaling/README.md)
- [39. Design Stateless Application Instances](modules/07/lessons/39-design-stateless-application-instances/README.md)
- [40. Health Checks and Connection Draining](modules/07/lessons/40-health-checks-and-connection-draining/README.md)
- [41. Autoscaling and Backpressure](modules/07/lessons/41-autoscaling-and-backpressure/README.md)
- [42. Workshop: Survive a Traffic Spike](modules/07/lessons/42-workshop-survive-a-traffic-spike/README.md)

### 8. Queues, Events and Asynchronous Work

- [43. Choose Synchronous Versus Asynchronous Work](modules/08/lessons/43-choose-synchronous-versus-asynchronous-work/README.md)
- [44. Queue and Event Design](modules/08/lessons/44-queue-and-event-design/README.md)
- [45. Delivery Semantics and Idempotent Consumers](modules/08/lessons/45-delivery-semantics-and-idempotent-consumers/README.md)
- [46. The Database-and-Queue Dual-Write Problem](modules/08/lessons/46-the-database-and-queue-dual-write-problem/README.md)
- [47. Ordering, Backlogs and Poison Messages](modules/08/lessons/47-ordering-backlogs-and-poison-messages/README.md)
- [48. Workshop: Recover a Notification Failure](modules/08/lessons/48-workshop-recover-a-notification-failure/README.md)

### 9. Reliability, Retries and Recovery

- [49. Build a Failure Matrix](modules/09/lessons/49-build-a-failure-matrix/README.md)
- [50. Timeouts and Retry Budgets](modules/09/lessons/50-timeouts-and-retry-budgets/README.md)
- [51. Circuit Breakers and Bulkheads](modules/09/lessons/51-circuit-breakers-and-bulkheads/README.md)
- [52. Replication and Failover](modules/09/lessons/52-replication-and-failover/README.md)
- [53. Backups and Disaster Recovery](modules/09/lessons/53-backups-and-disaster-recovery/README.md)
- [54. Workshop: Handle Payment Uncertainty](modules/09/lessons/54-workshop-handle-payment-uncertainty/README.md)

### 10. Observability, Testing and Operational Readiness

- [55. Define User-Centered Service Indicators](modules/10/lessons/55-define-user-centered-service-indicators/README.md)
- [56. Metrics, Logs and Traces](modules/10/lessons/56-metrics-logs-and-traces/README.md)
- [57. Build Actionable Alerts](modules/10/lessons/57-build-actionable-alerts/README.md)
- [58. Design Load and Failure Tests](modules/10/lessons/58-design-load-and-failure-tests/README.md)
- [59. Safe Releases and Schema Changes](modules/10/lessons/59-safe-releases-and-schema-changes/README.md)
- [60. Workshop: Write the Validation Plan](modules/10/lessons/60-workshop-write-the-validation-plan/README.md)

### 11. Architectural Alternatives, Growth and Cost

- [61. Monolith Versus Services Revisited](modules/11/lessons/61-monolith-versus-services-revisited/README.md)
- [62. Read Replicas, Partitioning and Sharding](modules/11/lessons/62-read-replicas-partitioning-and-sharding/README.md)
- [63. Single Region Versus Multiple Regions](modules/11/lessons/63-single-region-versus-multiple-regions/README.md)
- [64. Managed Services Versus Self-Hosting](modules/11/lessons/64-managed-services-versus-self-hosting/README.md)
- [65. Build a Weighted Decision Matrix](modules/11/lessons/65-build-a-weighted-decision-matrix/README.md)
- [66. Workshop: Write the Evolution Plan](modules/11/lessons/66-workshop-write-the-evolution-plan/README.md)

### 12. Capstone: Defend the Online Booking Design

- [67. Review the Final Design Brief](modules/12/lessons/67-review-the-final-design-brief/README.md)
- [68. Assemble the Architecture Package](modules/12/lessons/68-assemble-the-architecture-package/README.md)
- [69. Validate the API and Data Design](modules/12/lessons/69-validate-the-api-and-data-design/README.md)
- [70. Run a Failure and Capacity Review](modules/12/lessons/70-run-a-failure-and-capacity-review/README.md)
- [71. Present the Tradeoffs](modules/12/lessons/71-present-the-tradeoffs/README.md)
- [72. Final Project: Review, Revise and Hand Over](modules/12/lessons/72-final-project-review-revise-and-hand-over/README.md)

## Final-case portfolio

[Capstone 67–72 assembled learner submission](practice/capstone/README.md) provides a
starter, worked portfolio, four decisions, written review and static-only checks.
