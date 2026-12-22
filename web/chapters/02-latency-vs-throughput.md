---
title: "Latency vs throughput"
description: "A server below its limit can still make customers wait. Predict, size and measure waiting time, then test it in a lab you run yourself."
chapter: 2
part: 1
needs: [1]
read_minutes: 120
lab_minutes: 120
updated: 2026-12-23
---

*Needs: [Chapter 1](ch:1) (the idea of a bottleneck: the weakest tier sets throughput). You will meet: latency, throughput, capacity, utilisation, percentile, Little's Law, tail amplification, coordinated omission, load shedding. Time: about 2 hours to read, 1 to 2 hours for the lab.*

![Inside a fuel-station shop a cashier serves calmly at one till on the left. A line of nine customers holding phones stretches back from it. The last, a man in an orange shirt nearest to us, looks along the line. Fuel pumps stand outside the window.](../images/ch02-opening.svg)

**Opening picture.** Nothing is broken and the till never stops, yet the last customer waits behind everyone else. Requests at a busy server wait the same way.

## 2.1 The problem: A server below its limit can still make customers wait

Your team runs the service that confirms mobile-money payments to merchants. Each request takes about 10 ms of CPU, so one server can handle 100 requests a second. On salary day, traffic grows from 50 to 90 requests a second. The server is still below its limit, yet merchants complain that customers are left waiting at the till for confirmation. The dashboard shows average latency up from 20 ms to 100 ms, and the slowest 1% of requests now take almost half a second.

Nothing is broken. The server is doing exactly what queueing theory predicts. How busy, then, may a server be before its slowest requests become too slow?

## 2.2 Learning goals: Predict, size and measure waiting time

By the end of this chapter you will be able to:

- define latency, throughput, utilisation and percentiles, and explain why averages hide the problem;
- use Little's Law to connect throughput, latency and the number of requests in flight;
- predict how mean and p99 latency grow with utilisation for a single server;
- choose a safe utilisation target from a latency service level objective (SLO);
- explain why tail latency gets worse when one request fans out to many servers;
- build and run a queue simulation that confirms all of the above.

## 2.3 Core ideas: Latency is service time plus a waiting time that explodes near full load

**Latency** is the time one request takes, from when it arrives until its response leaves. It has two parts: *service time* (the work itself) and *waiting time* (time spent queued behind other requests).

**Throughput** is how many requests the system completes per second.

**Capacity** is the highest throughput the system can sustain.

**Utilisation** (ρ, rho) is the fraction of time the server is busy: throughput divided by capacity. At 90 requests a second on a 100-a-second server, ρ = 0.9.

As load rises, only one of latency's two parts grows. In Figure 2.1 the service time is 10 ms at both loads, while the waiting time goes from 10 ms to 90 ms.

![A client sends a request, which joins a queue of waiting requests and then reaches the server; the reply goes back to the client. A bracket over the queue reads waiting time and a bracket over the server reads service time. Below, two bars split the mean latency: at 50% busy, 10 ms of waiting and 10 ms of service make 20 ms; at 90% busy, 90 ms of waiting and the same 10 ms of service make 100 ms.](../images/ch02-figure-2-1.svg)

**Figure 2.1.** Latency is waiting time plus service time in a single-server queue. The bars show the mean for the 10 ms server. Source: sections 2.3 and 2.4.

**Percentile.** The p50 (median) latency is the value that half of requests do not exceed; p99 is the value that 99% of requests do not exceed. Users notice the slow ones, and a page that makes 20 requests meets the p99 of at least one of them on 18% of page loads (1 − 0.99^20). That is why SLOs are written in percentiles and not in averages.

**Little's Law.** In any stable system, the average number of requests inside it (L) equals the arrival rate (λ, lambda) times the average time each spends inside (W):

$$
L = \lambda W
$$

It holds for any arrival pattern and any service-time distribution, which makes it the most useful sanity check in capacity planning. A service handling 2,000 requests a second at 50 ms average latency has 2,000 × 0.05 = 100 requests in flight, so it needs at least 100 concurrent workers or connections.

*Why waiting time explodes.* Requests arrive at random, not on a schedule. Sometimes several arrive together and queue. The busier the server, the less idle time it has to drain a queue before the next burst. For the simplest model (random arrivals, random service times, one server, called M/M/1), with average service time S:

$$
W = \frac{S}{1 - \rho} \qquad p_{99} = \frac{\ln(100) \, S}{1 - \rho} \approx \frac{4.6 \, S}{1 - \rho}
$$

The 1 − ρ in the denominator explains the climb. Going from 50% to 90% busy shrinks idle time from 0.5 to 0.1, a factor of five, so latency grows five times.

*Variability matters too.* If every request took exactly S, queues would be shorter. The Pollaczek–Khinchine formula gives the mean wait for any service-time distribution, where C\_s is the coefficient of variation of service time (standard deviation divided by mean):

$$
W_q = \frac{\rho \, S}{1 - \rho} \cdot \frac{1 + C_s^2}{2}
$$

Fixed service times (C\_s = 0) halve the waiting compared with exponential ones (C\_s = 1). Cutting variability, for example by moving slow reports off the request path, is often cheaper than adding servers.

**Tail amplification.** When one user request fans out to N servers and must wait for all of them, it is as slow as the slowest. If each server is slow 1% of the time, the chance that at least one of 100 is slow is 1 − 0.99^100 = 63%. At large fan-out, every server's p99 becomes the user's median.

Latency also adds hop by hop along a chain of calls; a phone that makes five separate calls over 3G pays the round trip five times ([Chapter 30](ch:30)).

*Takeaway.* Waiting time, not service time, ruins latency near full load, so plan capacity from the latency target at a load well below the limit.

## 2.4 Worked example: A 10 ms server may carry at most 54 requests a second

The confirmation server has S = 10 ms. Work in order:

1. *Formulas.* Mean latency is S / (1 − ρ) and p99 is 4.6 S / (1 − ρ).
2. *Table.* Apply them at each utilisation (Table 2.1).
3. *Target.* Solve the p99 formula for the SLO.
4. *Servers.* Divide the peak load by what one server may carry.

In Table 2.1 the mean is 20 ms at half load and fifty times that at 99%. Source: M/M/1 formulas in 2.3.

**Table 2.1.** Utilisation against throughput and latency for a 10 ms server

| Utilisation ρ | Throughput (req/s) | Mean latency (ms) | p50 (ms) | p99 (ms) |
| --- | --- | --- | --- | --- |
| 0.50 | 50 | 20 | 14 | 92 |
| 0.70 | 70 | 33 | 23 | 154 |
| 0.80 | 80 | 50 | 35 | 230 |
| 0.90 | 90 | 100 | 69 | 461 |
| 0.95 | 95 | 200 | 139 | 921 |
| 0.99 | 99 | 1,000 | 693 | 4,605 |

*Choosing a utilisation target from an SLO.* Suppose the SLO is p99 ≤ 100 ms. Solve 4.6 × 10 / (1 − ρ) ≤ 100: then 1 − ρ ≥ 0.46, so ρ ≤ 0.54. Each server should carry at most 54 requests a second, not 100. At a peak of 900 requests a second you need 900 / 54 = 16.7, so 17 servers, plus headroom for losing one.

*Checking with Little's Law.* At ρ = 0.9, λ = 90 per second and W = 0.1 s, so on average L = 9 requests are in the system. If your monitoring shows 30 in flight at that throughput, mean latency is really 30 / 90 = 333 ms, and something outside this model, such as a lock or a slow dependency, is adding the rest.

*Try it with.* The SLO is p99 ≤ 200 ms. What is the largest ρ, and how many servers carry 900 requests a second?

## 2.5 Trade-offs: Running hot is cheap per request and slow at the tail

- *Latency against cost.* Running hot (ρ near 0.9) is cheap per request and slow at the tail. Run low when users wait on each answer: the 10 ms server meets its 100 ms target only up to 54%. A batch system can run near 100%, because nobody waits on a single job.
- *Batching.* Grouping requests raises throughput (less overhead per item) and raises latency (items wait for the batch to fill). Use a maximum batch size *and* a maximum wait time. [Chapter 76](ch:76) applies this to model serving.
- *More servers against faster servers.* One server twice as fast halves S and so halves every latency. Two servers sharing one queue keep S the same but absorb bursts better. [Chapter 13](ch:13) compares the costs.
- **Load shedding.** Past a certain queue length, extra requests will miss their deadline anyway. Rejecting them early, with the Hypertext Transfer Protocol (HTTP) status 503 and a `Retry-After` header, protects the requests that can still succeed. Shed when a late answer is worth nothing; queue when every request must be served. Chapters [5](ch:5) and [11](ch:11) build on this.

## 2.6 Common mistakes: Five ways to misread latency

- *Reporting averages.* A 40 ms mean can hide a 2-second p99. Always report p50, p95 and p99.
- *Averaging percentiles.* The mean of ten servers' p99 values is not the fleet's p99. Merge the raw data or the histograms, then compute the percentile.
- *Planning to 100% capacity.* "The server handles 100 req/s, so we can send it 95" ignores queueing. Plan from the SLO, as in 2.4.
- **Coordinated omission.** A load tester that waits for each response before sending the next one sends fewer requests exactly when the server is slow, and so under-reports latency. Use an open-loop generator that sends on a fixed schedule, as the lab does.
- *Measuring too briefly.* Near saturation, queues swing for minutes. Short tests produce very noisy tails.

## 2.7 The lab: Watch p99 explode and check Little's Law

*Goal.* Simulate one server under rising load, measure p50 and p99 at each utilisation, compare them with the formulas from 2.3, and confirm Little's Law with an independent measurement.

*Setup.* Python 3.11 or later, standard library only. This lab is short, so the whole file is printed below; it is also `labs/ch02_latency_vs_throughput/queue_lab.py` in the companion repository. If you type it yourself, save it as `queue_lab.py`.

```python
"""Chapter 2 lab: latency vs throughput on a mobile-money payment-confirmation server."""
import argparse
import bisect
import math
import random

def simulate(arrival_rate, service_rate, n=200_000, seed=1, deterministic=False):
    """One FIFO server. Returns arrival times, departure times, busy time."""
    rng = random.Random(seed)
    t = 0.0               # clock: time of the current arrival
    free_at = 0.0         # when the server finishes its current request
    busy = 0.0
    arrivals, departures = [], []
    for _ in range(n):
        t += rng.expovariate(arrival_rate)            # next request arrives
        start = max(t, free_at)                       # wait if the server is busy
        service = 1 / service_rate if deterministic else rng.expovariate(service_rate)
        free_at = start + service
        busy += service
        arrivals.append(t)
        departures.append(free_at)
    return arrivals, departures, busy

def percentile(sorted_values, p):
    k = min(len(sorted_values) - 1, int(p / 100 * len(sorted_values)))
    return sorted_values[k]

def report(arrival_rate, service_rate, deterministic=False):
    arr, dep, busy = simulate(arrival_rate, service_rate, deterministic=deterministic)
    lat = sorted(d - a for a, d in zip(arr, dep))
    duration = dep[-1]
    throughput = len(arr) / duration                  # completed requests per second
    utilisation = busy / duration
    w = sum(lat) / len(lat)                           # mean time in system (s)

    # Little's Law check: count requests in the system at 10,000 random instants
    rng = random.Random(99)
    samples = [rng.uniform(0, duration) for _ in range(10_000)]
    l_measured = sum(bisect.bisect_right(arr, s) - bisect.bisect_right(dep, s)
                     for s in samples) / len(samples)

    return {
        "rho": utilisation, "throughput": throughput,
        "p50_ms": percentile(lat, 50) * 1000, "p99_ms": percentile(lat, 99) * 1000,
        "mean_ms": w * 1000, "L_measured": l_measured, "lambda_W": throughput * w,
    }

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 2 lab")
    ap.add_argument("--service-rate", type=float, default=100.0,
                    help="requests per second one server can handle (100 = 10 ms each)")
    ap.add_argument("--deterministic", action="store_true",
                    help="also compare fixed and random service times at 90%% load")
    args = ap.parse_args()
    mu = args.service_rate

    print(f"{'target':>6} {'rho':>5} {'req/s':>6} {'p50 ms':>7} {'p99 ms':>8} {'L':>6} {'λW':>6}")
    for target in [0.5, 0.7, 0.8, 0.9, 0.95, 0.99]:
        r = report(target * mu, mu)
        print(f"{target:>6} {r['rho']:>5.2f} {r['throughput']:>6.1f} {r['p50_ms']:>7.1f} "
              f"{r['p99_ms']:>8.1f} {r['L_measured']:>6.2f} {r['lambda_W']:>6.2f}")
    print(f"\nTheory p99 at rho = 0.9: {math.log(100) * 1000 / mu / (1 - 0.9):.1f} ms")
    if args.deterministic:
        fixed = report(0.9 * mu, mu, deterministic=True)["mean_ms"]
        rand = report(0.9 * mu, mu)["mean_ms"]
        print(f"Mean latency at rho = 0.9: fixed service {fixed:.1f} ms, "
              f"random service {rand:.1f} ms")
```

*How the simulation works.* Arrivals come at random intervals (`expovariate`), so the load generator is open-loop: it never waits for the server, which avoids coordinated omission (2.6). Each request starts at its arrival time or when the server becomes free, whichever is later; the gap is its waiting time. Little's Law is checked independently: at 10,000 random instants, the script counts arrivals so far minus departures so far, which is the number of requests in the system at that instant.

*Steps.*

1. Run `python -m labs.ch02_latency_vs_throughput.queue_lab` (or `python queue_lab.py` if you typed the file yourself). It takes about a second.
2. Copy the table it prints next to the worked-example table in 2.4. Compare p50 and p99 at each utilisation.
3. Compare the L column (counted) with the λW column (computed). They should agree within a few percent at every row.
4. Plot p99 against utilisation (`pip install matplotlib`, or use a spreadsheet). Mark the knee where the curve turns upward.
5. Make the server twice as fast (5 ms per request): add `--service-rate 200`. Predict the new p99 at ρ = 0.9 before you look.
6. Compare fixed and random service times: add `--deterministic`, and check both means against the Pollaczek–Khinchine formula.
7. Use your numbers to answer the capacity question in 2.4: what utilisation meets p99 ≤ 100 ms?

*Results to expect.* With the given seeds, the script prints Table 2.2:

**Table 2.2.** Lab results: measured utilisation, percentiles and Little's Law (from the lab, seed 1)

| Target ρ | Measured ρ | Throughput (req/s) | p50 (ms) | p99 (ms) | L counted | λW |
| --- | --- | --- | --- | --- | --- | --- |
| 0.50 | 0.50 | 49.9 | 13.9 | 91.8 | 0.99 | 1.00 |
| 0.70 | 0.70 | 69.9 | 23.0 | 151.7 | 2.30 | 2.32 |
| 0.80 | 0.80 | 79.8 | 34.1 | 236.0 | 3.93 | 3.97 |
| 0.90 | 0.90 | 89.8 | 67.8 | 485.8 | 8.79 | 8.86 |
| 0.95 | 0.95 | 94.8 | 135.7 | 1,194.3 | 21.10 | 20.89 |
| 0.99 | 0.99 | 98.8 | 657.6 | 3,737.3 | 106.28 | 104.63 |

Up to ρ = 0.9, the simulated p99 is within about 6% of theory (485.8 ms against 460.5 ms). At 0.95 and 0.99 it drifts further from theory, because near saturation the queue swings so widely that 200,000 requests are not enough for the tail to settle. That is the "measuring too briefly" mistake, visible in your own data. Figure 2.2 plots the mean and the p99, with the share of time the server is busy (%) across and latency (ms) up.

![A chart of latency against how busy the server is. The mean and the p99 both stay low up to about 70% busy and then climb. At 90% busy the mean is 99 ms and the p99 is 486 ms; at 99% busy the mean is 1,059 ms and the p99 is 3,737 ms. The p99 is several times the mean at every load.](../images/ch02-figure-2-2.svg)

**Figure 2.2.** Mean and p99 latency against utilisation for the 10 ms server. Both lines stay low until about 70% busy and then climb, the p99 far more steeply than the mean. Source: lab ch02_latency_vs_throughput, `python -m labs.ch02_latency_vs_throughput.queue_lab` (the same runs as Table 2.2, with extra loads at 10% and 30%).

Figure 2.3 shows how the latencies spread at two loads: latency (ms) across, and the share of requests (%) up. In step 6, fixed service times give a mean of 55.0 ms against 98.6 ms for exponential ones; the formula predicts 55 and 100.

*When your result differs.* The arrivals are seeded, so a rerun must give the same table. Compare with the sample within the stated bands and not to the last digit. A p99 outside 400 to 550 ms at ρ = 0.9 means the run was too short or the seed was changed.

![Two bar charts, one above the other, of the share of requests by latency in 25 ms steps up to 500 ms. At 50% busy, 71% finish within 25 ms, 92% within 50 ms, and the p99 is 92 ms. At 90% busy the bars are low and spread wide: 22% finish within 25 ms, the p99 is 486 ms, and 0.9% take longer than 500 ms.](../images/ch02-figure-2-3.svg)

**Figure 2.3.** Latency distribution at 50% and 90% utilisation, in 25 ms bins. The same server gives most callers a quick answer at 50% and spreads them over a long tail at 90%. Source: lab ch02_latency_vs_throughput, 200,000 requests, seed 1; 0.9% of requests at 90% busy are slower than 500 ms.

*Limits of the lab.* It simulates one queue with random arrivals and random service times whose average never changes. Real services have bursts, several stages and varying work, so their tails are usually worse than this model's.

*Check your work.* You have completed the lab when you can answer yes to each:

- [ ] My table's p99 at ρ = 0.9 is between 400 and 550 ms.
- [ ] L and λW agree within 5% at every utilisation up to 0.95.
- [ ] My plot shows latency roughly flat below ρ ≈ 0.6 and climbing steeply above 0.8.
- [ ] I predicted the p99 for step 5 correctly before running it (it halves).
- [ ] I can explain, without notes, why the server is not "overloaded" at ρ = 0.9 yet the users are unhappy.

## 2.8 Exercises: Recall the ideas, apply the formulas, extend the lab

*Recall*

1. A service handles 400 requests a second with a mean latency of 250 ms. How many requests are in flight on average?
2. Why is a p99 more useful in an SLO than a mean?
3. What happens to M/M/1 mean latency when utilisation goes from 0.8 to 0.9? From 0.9 to 0.95?

*Apply*

4. A server takes 20 ms per request (S = 20 ms) and the SLO is p99 of 200 ms or less. Use 4.6 for ln(100). What is the highest utilisation, and how many requests a second can one server carry?

*Extend*

5. Add a second server that takes requests from the same queue (one queue, two servers). At the same total utilisation, how much lower is p99 than for one server?
6. Add load shedding: reject any request that arrives when 50 are already queued. Plot the rejection rate and the p99 of accepted requests against utilisation.
7. Simulate fan-out: each user request goes to 20 servers at ρ = 0.7 and waits for the slowest. Compare the user-level p50 with a single server's p99.

*Diagnose*

8. A review says: "Each request takes S = 10 ms, so a server carries 100 requests a second. We run at 90 a second, which leaves 10% spare, so mean latency is about 11 ms." Find the error and give the mean latency from the M/M/1 formula.

*Interview question*

9. "Our API's p99 jumped from 80 ms to 900 ms on salary day, but CPU is only at 85%. Explain what happened, and how you would size the fleet for the end-of-year holidays, which will double traffic."

*Write your own*

10. Watch one queue, such as a dispensary or canteen till, and estimate its service time and arrivals in the busiest hour. Work out ρ, the mean time and the p99 with the M/M/1 formulas. Then set a limit on the mean and find the arrivals an hour that meet it.

The answers are under Chapter 2 in the free answers book, *Systems Design by Doing: Answers to the Questions*. Each states the answer, then the common wrong answer and why it is wrong.

## 2.9 Design record: A capacity estimate you can defend

The team must justify 18 servers to someone who sees that 9 could carry 900 requests a second. The **capacity estimate** in Table 2.3 (template in Appendix A) does it by starting from the latency target; the lab's p99 of 91.8 ms at half load supports the formula behind it.

**Table 2.3.** Capacity estimate for the payment-confirmation service

| Item | Value | Basis |
| --- | --- | --- |
| Service time S | 10 ms | assumption (measure it at low load) |
| Latency target | p99 of 100 ms or less | assumption (set by the product) |
| Highest utilisation | 0.54 | 4.6 × 10 / (1 − ρ) ≤ 100 |
| Rate per server | 54 requests a second | 0.54 × 100 |
| Peak traffic | 900 requests a second | assumption |
| Servers needed | 17, plus 1 spare | 900 / 54 = 16.7, then one more for a failure |
| Requests in flight per server | 1.2 | Little's Law: 54 × 21.7 ms |
| Check against the lab | p99 of 91.8 ms at ρ = 0.5 | from the lab, seed 1 |

The two rows to replace first are the service time, measured on your own server at low load, and the latency target, agreed with whoever owns the product. The rest is arithmetic.

## 2.10 Notes for practitioners: Percentiles, load tests and fan-out in production

Skippable on a first reading.

*Production realities.* Latency dashboards must keep histograms as well as averages, so that percentiles can be merged across servers. Load tests need a run long enough for the queue to settle: at 95% busy, even the lab's 200,000 requests gave a p99 of 1,194 ms where the formula says 921.

*Review checklist.*

- Does every latency target name a percentile?
- Is the utilisation target derived from that percentile, not from the throughput limit?
- Are percentiles merged from histograms, never averaged?
- Does the load generator send on a fixed schedule?
- Does Little's Law agree with the in-flight count on the dashboard?
- Is there a rule for shedding load before the queue outgrows the deadline?
- Does the fleet survive losing one server at the planned peak?

*Failure stories.*

- Dean and Barroso describe a service whose typical latency is 10 ms and whose p99 is 1 second. If a user request must collect answers from 100 such servers, 63% of user requests take more than a second. Source: "The Tail at Scale", *Communications of the ACM*, vol. 56, no. 2, 2013; read in December 2026. It is the same arithmetic as the 63% in 2.3.
- Gil Tene's talk "How NOT to Measure Latency" shows that load testers which wait for each reply before sending the next under-report latency exactly when the server is slow. Source: conference talk, public recording; read in December 2026.

*Further reading.* The two sources above, and Harchol-Balter on M/M/1 and M/G/1 queues (see 2.11).

## 2.11 Summary: Plan capacity from the latency target, not the throughput limit

- Latency is service time plus waiting time; waiting time grows with 1 / (1 − ρ).
- Plan capacity from the latency SLO, not from the throughput limit.
- Little's Law, L = λW, holds for any stable system; use it to check dashboards and size worker pools.
- Reducing variability in service time cuts waiting without adding servers.
- Fan-out turns rare slow responses into common slow pages.

Further reading: Jeffrey Dean and Luiz André Barroso, "The Tail at Scale", *Communications of the ACM*, 2013. Mor Harchol-Balter's queueing textbook (Cambridge University Press, 2013), the chapters on M/M/1 and M/G/1 queues. Gil Tene's talk "How NOT to Measure Latency" on coordinated omission.
