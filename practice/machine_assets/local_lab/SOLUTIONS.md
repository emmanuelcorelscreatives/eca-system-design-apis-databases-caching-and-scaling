# Exercises and worked solutions

Make predictions before changing a copy of a fixture. Keep the supplied
`expected.json` as the baseline. The lab can be explored in a Python REPL by
changing to this directory and importing a function from `run_lab`; all inputs
are local and changes need not be saved. Do not replace a prediction with a claim
of measured service behavior.

1. **L39:** With a 60-second TTL, what is returned at 59 and 60? What survives
   replacement? **Solution:** `session_trace(60, ...)` retains the identity at
   logical second 59 and returns `None` at 60. Replacement preserves state only
   because the Boolean and shared dictionary are retained by this model. The
   seed row remains `BK-204`; this is not cross-process persistence evidence.
2. **L44:** What if another fanout subscriber is represented by `audit-demo`?
   Does this create a second task? **Solution:** another dictionary entry with
   `evt-1042` is created; it does not affect `notification-tasks`. The first
   worker takes the only task in the model. Adding queues is not deduplication.
3. **L57:** At 100 attempts, compare a flat six-minute-index input (minutes 0–5)
   with ratio `.05` versus `.06`. **Solution:** `.05` is always inactive because
   the comparison is strict; `.06` fires at minute 5. At 99 attempts neither
   fires. In the supplied missing-sample example, the absent minute 4 resets the
   timer; minute 5 is the new start and minute 10 is the first firing minute.
4. **L58:** Explain `3840` and `960`. What if selected index 4 returns conflict?
   **Solution:** holds integrate to `480 + 720 + 1920 + 720 = 3840`; the index
   sequence `0,4,...,3836` has 960 opportunities if all holds succeed. Index 4
   is skipped, not reassigned. The short toy trace therefore selects `[0,8]`.
   If a different plan integrates to a fractional count, keep it as a fraction;
   do not report a confirmation count as though a scheduler executed it.

For assessment, submit your predicted changes and actual local JSON, together
with one missing real-system validation per lesson. No old service commands are
part of the assessment.
