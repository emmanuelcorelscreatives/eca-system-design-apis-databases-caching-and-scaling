# Estimates — capstone-example-v1

Never join the three source workload tables as though they describe one measured
run. The capstone chooses L67 worksheet planning case; L70 stress review and L71
speaking illustration are retained contextual alternatives, not revised targets.

| Source/case | Browse/search per s | Holds/s | Confirmations/s | Background/s | Meaning |
|---|---:|---:|---:|---:|---|
| L67 average | 30 | 3 | 1 | 2 | assumed demand |
| L67 peak | 150 | 25 | 10 | 12 | assumed demand |
| L67 tenfold peak | 1500 | 250 | 100 | 120 | assumed growth |
| L67 peak + hot-slot | 150 | 105 | 10 | 12 | 80 extra hold/s for 30s |
| L67 growth + same burst | 1500 | 330 | 100 | 120 | burst not multiplied again |
| L70 failure-review peak | 400 | 40 | 8 | unspecified | independent stress illustration |
| L71 defense peak | 120 | 12 | unspecified | unspecified | separate 95% within 500ms proposed example |

L70 arithmetic only: at 90% cache hits, 400*(1-.9)=40 origin reads/s. Cache
outage demands 400/s against assumed 100/s safe reads: 4x, admit 100 and refuse
300 with guidance. Writer demand 40+8=48/s against assumed 30; reserve 8 for
confirmations, admit 22 holds, refuse/backpressure 18. These simplified work
units are NOT measured DB writes or guaranteed safe capacity.

Do not apply that 100/30 budget to L67's 150/25/10 without selecting and checking
a new case. Two API instances in the deployment are a placement illustration,
not proof of service capacity. Growth trigger: measure bottleneck/queue waits,
then tune query/hot allocation path or application instances as evidence warrants.

Cost comparison at the **same selected case**: modular monolith versus services.
Inputs required: application, DB, provider usage fees, transfer, operating hours.
Low/high price and quantity inputs: unknown. Total: unknown for both options.
No dollar range, savings, tenant count or staffing measurement was supplied or
invented. Separate releases/scaling can justify extra operating cost later.
