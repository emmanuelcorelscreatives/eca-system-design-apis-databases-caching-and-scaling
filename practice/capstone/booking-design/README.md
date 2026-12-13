# Booking design portfolio — capstone-example-v1

NEW worked design, not a running service, measured case or accepted submission.

## Reading order and file purposes

- [brief.md](brief.md) — scope and proposed policy/targets
- [architecture.md](architecture.md) — ownership and source diagram definitions
- [api.md](api.md) — five caller/response/record traces
- [data.md](data.md) — claims, state snapshots, keys and transaction obligations
- [estimates.md](estimates.md) — separate planning/stress/defense workloads and unknown costs
- [reliability.md](reliability.md) — seven incident/failure responses, no observed incidents
- [validation.md](validation.md) — pending test plan and evidence requirements
- [defense.md](defense.md) — ten-minute speaking outline, not a delivered presentation
- [review.md](review.md) — three worked challenges and unscored handover

## Four decisions

- [ADR-001](decisions/adr-001.md)
- [ADR-002](decisions/adr-002.md)
- [ADR-003](decisions/adr-003.md)
- [ADR-004](decisions/adr-004.md)

## One coherent journey

Brief fixed-slot rule -> architecture Booking Module -> API public search L7/S42 ->
C8 hold H9 and one claim -> B12/P5 pending, no premature confirmation -> verified
eligible PAY4 success and atomic confirmation/outbox -> cancellation releases S42
while preserving history. See data.md and validation.md V3–V5. A success diagram
is an alternate fast outcome, not evidence that asynchronous202 is confirmed.

All service evidence is pending. Read [exercise/setup](../README.md) and machine
fixtures [case.json](case.json); static checks validate only authored consistency.
