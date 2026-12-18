# Chapter 77 answer key

| Question | Answer |
|---|---|
| Requirement problems in the clinic table | none (two functional rows, two quality rows) |
| "The screen must be fast" | fails at least four checks: no measure, percentile, unit or values |
| p95 of the good system (4 workers, 60 ms service) | 494 ms, planned 800 ms: PASS |
| p95 of the planted bad system (1 worker, 400 ms service) | far above 800 ms (the queue grows without limit): FAIL |
| Why a percentile, not an average | a few very slow bookings hide inside a good average |
