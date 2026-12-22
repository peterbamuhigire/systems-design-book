# Chapter 2 answer key: Latency vs throughput

Try every exercise before reading this. The code answers are in
`extensions.py`; run `python -m solutions.ch02_latency_vs_throughput.extensions`.

## Recall

**1.** Little's Law: L = λW = 400 × 0.25 = **100 requests in flight** on average.

**2.** A mean mixes many fast requests with a few slow ones, so a mean of 40 ms
can hide a p99 of 2 seconds. Users experience individual requests, and pages
that make many requests almost always meet the slow ones (1 − 0.99²⁰ ≈ 18% of
20-request pages hit a p99). A percentile SLO states the experience directly.

**3.** M/M/1 mean latency is S / (1 − ρ). From 0.8 to 0.9 it goes from 5S to
10S: it **doubles**. From 0.9 to 0.95 it goes from 10S to 20S: it **doubles
again**, for only five more points of utilisation.

## Apply

**4.** Solve 4.6 × S / (1 − ρ) ≤ 200 with S = 20 ms: 1 − ρ ≥ 92 / 200 = 0.46,
so **ρ ≤ 0.54**. The server handles 1 / 0.020 = 50 requests a second at full
load, so it should carry at most 0.54 × 50 = **27 requests a second**.

The common wrong answer is 50, the full capacity. It treats the throughput
limit as the safe load, but at ρ = 1 the queue grows without bound and p99 is
far above 200 ms. Another wrong answer is to keep the 10 ms example's 54
requests a second: that server was twice as fast, so its rate does not carry over.

## Extend the lab

**5. One queue, several servers.** At total utilisation 0.9 (seed 1):

| Servers | p99 (ms) |
| --- | --- |
| 1 | 485.8 |
| 2 | 245.0 |
| 4 | 127.0 |

Pooling servers behind one queue halves p99 with each doubling. A request
waits only when *every* server is busy, which is far rarer than one server
being busy. This is why one shared queue beats one queue per server.

**6. Load shedding at 50 waiting requests.**

| Offered load ρ | Rejected | p99 of accepted (ms) |
| --- | --- | --- |
| 0.8 | 0.00% | 235.9 |
| 0.9 | 0.07% | 424.5 |
| 0.95 | 0.42% | 529.6 |
| 1.0 | 1.93% | 590.1 |
| 1.1 | 8.99% | 640.1 |
| 1.2 | 16.62% | 657.4 |

Without shedding, a load above 1.0 grows the queue without limit and every
request eventually times out. With shedding, the queue can never hold more
than 50 waiting requests, so waiting is capped near 50 × 10 ms = 500 ms. The
system keeps serving about 100 requests a second and rejects only the excess.

**7. Fan-out to 20 servers at ρ = 0.7.**

| | p50 (ms) | p99 (ms) |
| --- | --- | --- |
| One server | 23.1 | 150.2 |
| User request (slowest of 20) | 88.8 | 243.5 |

The user's median is almost four times one server's median and close to one
server's p95 (about 100 ms in theory). Fixes: hedged requests (Chapter 44), lower utilisation on
leaf servers, and returning partial results after a deadline.

## Diagnose

8. The error is treating latency as service time plus a fixed share. In M/M/1 the mean latency is S / (1 − ρ). At 90 requests a second ρ = 0.9, so the mean is 10 ms / 0.1 = 100 ms, ten times the service time, not 11 ms. The common wrong answer, 11 ms, adds 10% to S; the waiting time grows without bound as ρ nears 1.

## Interview question (exercise 9)

**9.** A strong answer covers four points:

1. **Diagnosis.** 85% CPU is near the knee of the curve. If the salary-day rush took
   utilisation from about 0.5 to 0.85, M/M/1 predicts p99 rising by
   (1 − 0.5) / (1 − 0.85) ≈ 3.3 times from queueing alone. The rest of the
   jump to 900 ms suggests a second queue (a database connection pool, a lock)
   or fan-out amplification. Confirm with Little's Law: compare in-flight
   requests against throughput × latency, and look at traces (Chapter 8).
2. **Sizing.** Measure S at low load. From the p99 SLO, solve for the
   maximum safe ρ as in section 2.4, then divide peak throughput by
   (ρ_max × per-server capacity). Doubled traffic needs double that, plus
   one server of headroom (N + 1).
3. **Cheaper levers.** Reduce service-time variance (move slow endpoints to
   their own pool), cache hot reads (Chapter 14), and shed load early.
4. **Verify.** Load-test with an open-loop generator, not a closed loop, to
   avoid coordinated omission.

## Write your own

**10.** A good answer contains: S and the arrivals in the same unit of time; ρ,
the mean and the p99 worked from the M/M/1 formulas; and a new arrival rate
solved from the limit, with ρ below 1.

Sample: a clinic dispensary serves one patient in S = 3 minutes, and 15 patients
an hour arrive at the busiest time. ρ = 15 × 3 / 60 = 0.75. The mean time is
3 / (1 − 0.75) = 12 minutes and the p99 is 4.6 × 3 / 0.25 = 55 minutes. For a mean
of 9 minutes or less, 1 − ρ must be at least 3 / 9, so ρ ≤ 0.67 and the dispensary
can take 0.67 × 20 = 13 patients an hour. Little's Law checks the first case:
0.25 patients a minute × 12 minutes = 3 patients present on average.

The common mistake is to mix hours and minutes. Another is to answer 20 patients
an hour, the full capacity, at which the queue grows without bound.
