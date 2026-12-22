# Part 1: Core concepts

Chapters 1 to 11 build the vocabulary of performance, consistency and failure that every later part uses.

![Two views of one roadside food stall with a striped awning. On the left one cook serves three customers from an orange pot. On the right the stall is longer, four cooks work behind it and a line of ten people bends back into the distance.](../figures/illustrations/out/part1.svg)

**Opening picture.** A system grows like this stall: one cook and one pot serve three customers, but a long line needs more hands and more pots.

*The problem.* A system that works for ten users can fail for ten thousand, and you cannot say how or why without agreed words and a way to measure.

*The ordering principle.* The chapters move from how a system grows (1 to 2), to what it must give up when it is spread across machines (3 to 4 and 7), to how it protects itself (5, 6, 9 and 11), to how you see it working (8 and 10). Read them in order.

*The map.*

| Chapters | What they cover |
| --- | --- |
| 1 to 2 | Growth and speed: scalability, latency and throughput |
| 3, 4, 7 | Agreement: CAP, transactions, strong and eventual consistency |
| 5, 6, 9, 11 | Protection: rate limits, API design, asynchronous calls, fault tolerance |
| 8, 10 | Seeing: tracing, batch and stream processing |

*At the end of this part* you can name what limits a system, say which guarantee you are giving up, and measure the result. Each chapter ends with a lab; the full code and tests are in the companion repository, and the answers are in the free answers book.

## Chapter 1: Scalability

*Needs: nothing (Part 0 helps if a word below is new). You will meet: performance, scalability, contention, coherence, the Universal Scalability Law, bottleneck. Time: about 2 hours to read, 1 hour for the lab.*

![Nine cooks are squeezed shoulder to shoulder behind an orange kitchen hatch, their arms crossing in front of one another. Full plates of food wait on the shelf. A waiter stands outside with an empty tray.](../figures/illustrations/out/1.svg)

**Opening picture.** Each extra cook should help, but all need the same small space, so less food comes out. Threads in a server can jam this way.

### 1.1 The problem: Adding workers made a busy system slower

A national exam-results portal runs on one machine with 8 worker threads and serves 5,600 requests a second (its throughput; Chapter 2 defines the word). On results day, traffic will triple, so the team asks for 32 threads. With 32 threads, throughput rises to about 9,000, not 22,000. A colleague suggests 64 threads. Throughput falls to 8,000.

Adding resources made the system slower. At how many workers does throughput peak, and what limits it? A formula in this chapter predicts the turning point from a handful of measurements.

### 1.2 Learning goals: Fit the law, find the peak and find the bottleneck

By the end of this chapter you will be able to:

- define scalability and tell it apart from performance;
- explain the two costs that stop linear scaling: contention and coherence;
- fit the Universal Scalability Law (USL) to load-test data and read off the peak;
- find the bottleneck in a multi-tier system and predict where it moves next;
- recognise the tier that cannot be scaled out, and name the patterns that fix it.

### 1.3 Core ideas: Contention and coherence cap scaling, and the weakest tier sets the pace

**Performance** is how fast the system serves one unit of load.

**Scalability** is how throughput changes as you add resources: threads, cores, servers. A system scales *linearly* if twice the resources give twice the throughput. Almost nothing does, for two reasons.

**Contention (σ, sigma).** Some work must happen one request at a time: taking a lock, appending to a log, updating a shared counter. While one worker holds the resource, the others wait. Contention caps throughput. This is Amdahl's Law: if 5% of the work is serial, no number of workers can go faster than 20 times one worker.

**Coherence (κ, kappa).** Workers must agree with each other: cache lines bounce between cores, nodes exchange state, replicas confirm writes. Every pair of workers may need to talk, and the number of pairs grows as N(N − 1). Coherence does more than cap throughput: it makes throughput *fall* once N is large enough.

**Universal Scalability Law.** Neil Gunther combined both effects. With N workers and λ (lambda) the throughput of one worker:

```latex
X(N) = \frac{\lambda N}{1 + \sigma (N - 1) + \kappa N (N - 1)}
```

With σ = κ = 0 the system scales linearly. With κ = 0 it is Amdahl's Law. With κ > 0, throughput peaks at:

```latex
N^{*} = \sqrt{\frac{1 - \sigma}{\kappa}}
```

*Fitting the law.* You do not guess σ and κ; you measure them. Run a load test at several values of N and record throughput. Divide each result by the one-worker throughput to get the relative capacity C(N). Rearranged, the law becomes a straight-line problem with two unknowns:

```latex
\frac{N}{C(N)} - 1 = \sigma (N - 1) + \kappa N (N - 1)
```

Ordinary least squares finds σ and κ from as few as five points.

**Bottleneck.** The tier that limits the whole system's throughput. A real system is a chain: balancer (Chapter 16), web servers, application servers, database. Its throughput is the throughput of its weakest tier. Scaling any other tier does nothing. When you scale the bottleneck, the bottleneck moves to the next weakest tier. Eventually it lands on a tier that cannot be scaled out simply, usually the primary database, which accepts every write.

In the results portal that tier is the database: Figure 1.1 shows why its 2,500 requests a second hold the whole chain down.

![Requests pass from the clients through the web tier, drawn as 4 servers, and the app tier, drawn as 9 servers, to one primary database. A column under each tier shows what it can carry: web 3,200 requests a second, app 2,700 and database 2,500. A dashed line marks the target of 3,000. The database column is the shortest and is marked as the bottleneck.](../figures/part1/figure_1_1.svg)

**Figure 1.1.** The three tiers of the results portal, with the database as the bottleneck. The database column is the shortest, so adding web or app servers would not reach the target. Source: section 1.3 and Part B of the lab, target 3,000 req/s.

The bars show the lab's last step, with 4 web servers and 9 app servers. Web and app tiers scale out; the primary database does not.

*Takeaway.* Scaling stops paying when workers wait on each other or on one shared tier. Measure σ and κ, cap the workers below the peak and expect the bottleneck to move to the next tier.

### 1.4 Worked example: Throughput peaks near 31 workers and then falls

Take λ = 1,000 req/s, σ = 0.05 and κ = 0.001. Table 1.1 gives the throughput at four worker counts and shows the fall after the peak.

**Table 1.1.** Throughput of one machine at four worker counts (σ = 0.05, κ = 0.001)

| Workers N | Denominator 1 + σ(N−1) + κN(N−1) | Throughput (req/s) |
| --- | --- | --- |
| 1 | 1.000 | 1,000 |
| 8 | 1.406 | 5,690 |
| 32 | 3.542 | 9,034 |
| 64 | 8.182 | 7,822 |

1. *Denominator.* For each N compute 1 + σ(N−1) + κN(N−1). At N = 32 it is 1 + 0.05 × 31 + 0.001 × 32 × 31 = 3.542.
2. *Throughput.* Divide: X(N) = λN / denominator, which is 1,000 × 32 / 3.542 = 9,034.
3. *Peak.* The peak is at N\* = √((1 − σ) / κ).
4. *Compare.* Set κ to 0 and the fall disappears.

The peak is at N\* = √(0.95 / 0.001) = 30.8 workers. Going from 32 to 64 workers costs 1,200 req/s. Under Amdahl's Law alone (κ = 0), throughput would approach 1,000 / 0.05 = 20,000 req/s and never fall.

*What σ and κ tell you to fix.* A large σ says "remove serial work": split a global lock, shard a counter, batch log writes. A large κ says "stop workers from talking": partition data so each worker owns its own keys, cut cross-node consensus. The fix is different for each, which is why measuring both matters.

*Try it with.* Let σ = 0.02 and κ = 0.0005. Where is the peak, and is it higher or lower than before?

### 1.5 Trade-offs: Scaling up is simple until it hits a ceiling, and scaling out needs partitions

- *Scale up or scale out.* A bigger machine (scale up) avoids coherence between machines but hits a price and size ceiling. More machines (scale out) need the work to be partitionable. Scale up while the work cannot be split and one machine still has room; scale out once it splits by key. Chapter 13 models the cost of each.
- *Partitioning removes coherence.* If each worker owns a disjoint slice of the data, workers rarely need to agree, and κ falls towards zero. This is why sharding (Chapter 21) and stable key placement (Chapter 15) matter.
- *Stateless tiers are easy.* Web and application servers that keep no state between requests scale out almost linearly behind a balancer (Chapter 16). State (the database) is where scaling gets hard.
- *Measure before you buy.* A load test at 5 to 10 levels of N tells you whether the next server will help or hurt. It is worth running when the purchase costs more than the test. For a small change, an estimate from the σ and κ you already have will do.

### 1.6 Common mistakes: Four ways to misread a scaling curve

- *Extrapolating from two points.* Throughput doubling from 1 to 2 workers says nothing about 32. Fit the curve.
- *Scaling the wrong tier.* Adding web servers when the application tier is saturated wastes money. Find the bottleneck first.
- *Ignoring the stateful tier.* Plans that say "add servers as traffic grows" forget that every write still lands on one primary database.
- *Confusing latency with throughput.* A system can scale in throughput while latency rises (Chapter 2). Check both.

### 1.7 The lab: Fit the law, then move the bottleneck

*Goal.* Fit the USL to the results portal's load-test measurements, find the peak, then scale the portal's three tiers one instance at a time and watch the bottleneck move.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch01_scalability/usl_lab.py` in the companion repository. Part A uses a stand-in for a load test: throughput from a known USL plus 2% random noise, so you can check whether your fit recovers the true σ = 0.05 and κ = 0.001.

The heart of the fit:

```python
def fit_usl(ns, xs):
    """Fit sigma and kappa by least squares on the linearised USL.

    With C(n) = X(n) / X(1):  n/C(n) - 1 = sigma*(n-1) + kappa*n*(n-1).
    That is y = sigma*a + kappa*b, a two-variable regression with no intercept.
    """
    x1 = xs[ns.index(1)]
    rows = [(n - 1, n * (n - 1), n / (x / x1) - 1) for n, x in zip(ns, xs) if n > 1]
    saa = sum(a * a for a, _, _ in rows)
    sbb = sum(b * b for _, b, _ in rows)
    sab = sum(a * b for a, b, _ in rows)
    say = sum(a * y for a, _, y in rows)
    sby = sum(b * y for _, b, y in rows)
    det = saa * sbb - sab * sab
    sigma = (say * sbb - sby * sab) / det
    kappa = (sby * saa - say * sab) / det
    return x1, sigma, kappa
```

Part B models three tiers. Each has a capacity per instance; the database is a single primary that cannot scale out:

```python
TIERS = {
    "web": {"per_instance": 800, "instances": 1, "max_instances": 50},
    "app": {"per_instance": 300, "instances": 1, "max_instances": 50},
    "db":  {"per_instance": 2500, "instances": 1, "max_instances": 1},
}

def scale_out(tiers, target_rps):
    history = []
    while True:
        caps = {name: t["per_instance"] * t["instances"] for name, t in tiers.items()}
        bottleneck = min(caps, key=caps.get)
        history.append((dict(caps), bottleneck))
        if caps[bottleneck] >= target_rps:
            return history, "target met"
        t = tiers[bottleneck]
        if t["instances"] >= t["max_instances"]:
            return history, f"stuck: {bottleneck} cannot scale out"
        t["instances"] += 1
```

*Steps.*

1. Run `python -m labs.ch01_scalability.usl_lab`.
2. Compare the fitted σ and κ with the true values. Compare the measured and fitted columns.
3. Read off the peak N\* and check it against the formula in 1.3.
4. In Part B, follow the bottleneck column. Count how many app and web instances it took to reach the database's limit.
5. Allow three database instances, as if all traffic were reads served by replicas: add `--db-instances 3`. Where does the bottleneck go now?
6. Fit using only the first four load-test points: add `--fit-points 1,2,4,8`. How far off is the predicted peak? This is why you test past the load you plan to run at.

*Results to expect.* Table 1.2 is what the lab prints. Figure 1.2 plots it, with workers across and requests a second up. Figure 1.3 shows the same fit as speed-up: workers across, and up the side how many times the throughput of one worker they give.

**Table 1.2.** Lab results: measured and fitted throughput (from the lab, default seed)

| Workers | Measured (req/s) | Fitted (req/s) |
| --- | --- | --- |
| 1 | 995 | 995 |
| 2 | 1,921 | 1,890 |
| 4 | 3,427 | 3,420 |
| 8 | 5,654 | 5,654 |
| 16 | 7,891 | 8,014 |
| 24 | 8,844 | 8,893 |
| 32 | 9,235 | 9,086 |
| 48 | 8,635 | 8,680 |
| 64 | 7,984 | 7,978 |

The fit gives σ = 0.0507 and κ = 0.00094, close to the true 0.05 and 0.001, and a peak at 31.8 workers and 9,086 req/s. In Part B the bottleneck alternates between app and web as each is scaled: app reaches 2,700 req/s with 9 instances and web 3,200 with 4. Then the database, at 2,500 req/s, becomes the bottleneck and the run stops: "stuck: db cannot scale out". The 3,000 req/s target is out of reach without changing the database tier.

![A chart of throughput against workers from 1 to 64. The nine measured points rise steeply from 995 requests per second at 1 worker to 5,654 at 8, flatten, then fall to 7,984 at 64. The fitted curve passes close to every point and peaks at 31.8 workers and 9,086 requests per second.](../figures/part1/figure_1_2.svg)

**Figure 1.2.** Throughput of one machine against workers, measured and fitted. Past about 32 workers the curve turns down, so more workers finish fewer requests. Source: lab ch01_scalability, `python -m labs.ch01_scalability.usl_lab`, default seed 7.

![A chart of speed-up over one worker. The ideal is a straight dashed line that reaches 64 times at 64 workers. The fitted curve leaves it early, is about 9 times at 32 workers, where the ideal is 32, and then sinks to about 8 times at 64. The measured points, drawn as squares, lie on the fitted curve.](../figures/part1/figure_1_3.svg)

**Figure 1.3.** Speed-up against workers compared with ideal linear speed-up. The space between the straight line and the curve is the work lost to waiting and coordination. Source: lab ch01_scalability, `python -m labs.ch01_scalability.usl_lab`, default seed 7.

*When your result differs.* Part A adds seeded noise, so your fitted σ and κ should sit near 0.05 and 0.001 and match a second run exactly. A fit far off means a changed input file or a typing slip in the fit; restore the file and run again. Part B's bottleneck should be the database; if another tier shows, check the instance counts you set.

*Check your work.*

- [ ] My fitted σ is within 0.01 of 0.05 and κ within 0.0002 of 0.001.
- [ ] I can explain why throughput at 64 workers is lower than at 32.
- [ ] Part B ends with the database as the bottleneck.
- [ ] I can name two ways to raise the database tier's capacity (see Chapter 18).

### 1.8 Exercises: Recall the ideas, apply the law, extend the lab

*Recall*

1. A system has σ = 0.1 and κ = 0. What is the most throughput it can reach, as a multiple of one worker?
2. What does a large κ tell you about how the workers interact?
3. Why does scaling a non-bottleneck tier give no extra throughput?

*Apply*

4. A load test gives λ = 500 requests a second, σ = 0.04 and κ = 0.0004. At how many workers does throughput peak, and what is the peak?

*Extend*

5. Set κ = 0 in `load_test`, refit, and plot both curves. At what N does the difference exceed 20%?
6. Add a cache tier in front of the database that absorbs 80% of reads. Model it by multiplying the database's effective capacity by 5. How many app instances can you now add?
7. Add cost: web $50, app $120, database $900 a month per instance. What is the cheapest way to reach 2,400 req/s?
8. A shop's web and app tiers scale out well, but all writes go to one primary database. Which tier do you recognise as the one that cannot be scaled out, and which patterns would you name to fix it?

*Diagnose*

9. A colleague reads a fit of λ = 100 requests a second, σ = 0.04 and κ = 0.0004 and writes: "This scales until it reaches 1 / σ = 25 times one worker, so 100 workers will give us 2,500 requests a second." Find the error and give the real figures for 100 workers and for the peak.

*Interview question*

10. "Our results portal handled 10,000 req/s on 20 servers. We added 20 more and now handle 11,000. What would you investigate, and what would you change?"

*Write your own*

11. Pick a job that several people can share, such as serving lunch or packing orders. Estimate λ for one person, then σ and κ, giving reasons. Use the Universal Scalability Law to find output at three team sizes and the size at which to stop adding people.

The answers are under Chapter 1 in the free answers book, *Systems Design by Doing: Answers to the Questions*. Each states the answer, then the common wrong answer and why it is wrong.

### 1.9 Design record: A capacity estimate for one machine

How many machines does the portal need on results day, and how many workers on each? The **capacity estimate** in Table 1.3 (template in Appendix A) answers both from one number, the fitted peak of 9,086 requests a second.

**Table 1.3.** Capacity estimate for the results portal's web machine

| Item | Value | Basis |
| --- | --- | --- |
| Fitted σ and κ | 0.0507 and 0.00094 | from the lab, default seed |
| Throughput of one worker | 995 requests a second | from the lab |
| Peak | 9,086 requests a second at 31.8 workers | N* = √((1 − σ) / κ) |
| Results-day traffic | 16,800 requests a second | assumption: three times 5,600 |
| Machines needed | 2 at the least | 16,800 / 9,086 = 1.85, if the work can be split between machines |
| Worker limit per machine | 24 | below the peak, 8,893 requests a second in the fit |
| Limit outside this model | the database | Part B of the lab: 2,500 requests a second, one primary |

For a system of your own, replace σ and κ with a fit to your own load test before you change any other row, because every machine count depends on them.

### 1.10 Notes for practitioners: Load tests, thread pools and the one primary database

Skippable on a first reading.

*Production realities.* Each extra thread holds memory and adds switching. Every server opens its own pool of database connections, so adding app servers also adds connections to the one primary. A load test must run past the planned load, or the fit cannot see the peak: step 6 of the lab shows how far off it lands.

*Review checklist.*

- Was the load test run at five or more worker counts, including some past the expected peak?
- Were σ and κ fitted, not guessed?
- Is the weakest tier named, with its measured limit?
- Is the next bottleneck after that one named too?
- Does the plan say how the stateful tier grows?
- Is the worker count capped below the fitted peak?

*Failure stories.* This chapter cites no real incident. The team in exercise 10, which doubled its servers and gained 10%, is a teaching case.

*Further reading.* Gunther and Amdahl, as in 1.11, and Chapter 13 on scaling policies.

### 1.11 Summary: Fit the curve, cap the workers below the peak and watch the next bottleneck

- Scalability is how throughput grows with resources; linear scaling is rare.
- Contention (σ) caps throughput; coherence (κ) makes it fall past N\* = √((1 − σ)/κ).
- Fit the USL to load-test data; do not extrapolate from a few points.
- Throughput is set by the weakest tier; scaling it moves the bottleneck to the next one.
- The tier that holds state is the hardest to scale; Part 2 of this book is largely about that tier.

Further reading: Neil J. Gunther, *Guerrilla Capacity Planning*, Springer, 2007. Gene Amdahl, "Validity of the single processor approach to achieving large scale computing capabilities", AFIPS Conference Proceedings, 1967.

## Chapter 2: Latency vs throughput

*Needs: Chapter 1 (the idea of a bottleneck: the weakest tier sets throughput). You will meet: latency, throughput, capacity, utilisation, percentile, Little's Law, tail amplification, coordinated omission, load shedding. Time: about 2 hours to read, 1 to 2 hours for the lab.*

![Inside a fuel-station shop a cashier serves calmly at one till on the left. A line of nine customers holding phones stretches back from it. The last, a man in an orange shirt nearest to us, looks along the line. Fuel pumps stand outside the window.](../figures/illustrations/out/2.svg)

**Opening picture.** Nothing is broken and the till never stops, yet the last customer waits behind everyone else. Requests at a busy server wait the same way.

### 2.1 The problem: A server below its limit can still make customers wait

Your team runs the service that confirms mobile-money payments to merchants. Each request takes about 10 ms of CPU, so one server can handle 100 requests a second. On salary day, traffic grows from 50 to 90 requests a second. The server is still below its limit, yet merchants complain that customers are left waiting at the till for confirmation. The dashboard shows average latency up from 20 ms to 100 ms, and the slowest 1% of requests now take almost half a second.

Nothing is broken. The server is doing exactly what queueing theory predicts. How busy, then, may a server be before its slowest requests become too slow?

### 2.2 Learning goals: Predict, size and measure waiting time

By the end of this chapter you will be able to:

- define latency, throughput, utilisation and percentiles, and explain why averages hide the problem;
- use Little's Law to connect throughput, latency and the number of requests in flight;
- predict how mean and p99 latency grow with utilisation for a single server;
- choose a safe utilisation target from a latency service level objective (SLO);
- explain why tail latency gets worse when one request fans out to many servers;
- build and run a queue simulation that confirms all of the above.

### 2.3 Core ideas: Latency is service time plus a waiting time that explodes near full load

**Latency** is the time one request takes, from when it arrives until its response leaves. It has two parts: *service time* (the work itself) and *waiting time* (time spent queued behind other requests).

**Throughput** is how many requests the system completes per second.

**Capacity** is the highest throughput the system can sustain.

**Utilisation** (ρ, rho) is the fraction of time the server is busy: throughput divided by capacity. At 90 requests a second on a 100-a-second server, ρ = 0.9.

As load rises, only one of latency's two parts grows. In Figure 2.1 the service time is 10 ms at both loads, while the waiting time goes from 10 ms to 90 ms.

![A client sends a request, which joins a queue of waiting requests and then reaches the server; the reply goes back to the client. A bracket over the queue reads waiting time and a bracket over the server reads service time. Below, two bars split the mean latency: at 50% busy, 10 ms of waiting and 10 ms of service make 20 ms; at 90% busy, 90 ms of waiting and the same 10 ms of service make 100 ms.](../figures/part1/figure_2_1.svg)

**Figure 2.1.** Latency is waiting time plus service time in a single-server queue. The bars show the mean for the 10 ms server. Source: sections 2.3 and 2.4.

**Percentile.** The p50 (median) latency is the value that half of requests do not exceed; p99 is the value that 99% of requests do not exceed. Users notice the slow ones, and a page that makes 20 requests meets the p99 of at least one of them on 18% of page loads (1 − 0.99^20). That is why SLOs are written in percentiles and not in averages.

**Little's Law.** In any stable system, the average number of requests inside it (L) equals the arrival rate (λ, lambda) times the average time each spends inside (W):

```latex
L = \lambda W
```

It holds for any arrival pattern and any service-time distribution, which makes it the most useful sanity check in capacity planning. A service handling 2,000 requests a second at 50 ms average latency has 2,000 × 0.05 = 100 requests in flight, so it needs at least 100 concurrent workers or connections.

*Why waiting time explodes.* Requests arrive at random, not on a schedule. Sometimes several arrive together and queue. The busier the server, the less idle time it has to drain a queue before the next burst. For the simplest model (random arrivals, random service times, one server, called M/M/1), with average service time S:

```latex
W = \frac{S}{1 - \rho} \qquad p_{99} = \frac{\ln(100) \, S}{1 - \rho} \approx \frac{4.6 \, S}{1 - \rho}
```

The 1 − ρ in the denominator explains the climb. Going from 50% to 90% busy shrinks idle time from 0.5 to 0.1, a factor of five, so latency grows five times.

*Variability matters too.* If every request took exactly S, queues would be shorter. The Pollaczek–Khinchine formula gives the mean wait for any service-time distribution, where C\_s is the coefficient of variation of service time (standard deviation divided by mean):

```latex
W_q = \frac{\rho \, S}{1 - \rho} \cdot \frac{1 + C_s^2}{2}
```

Fixed service times (C\_s = 0) halve the waiting compared with exponential ones (C\_s = 1). Cutting variability, for example by moving slow reports off the request path, is often cheaper than adding servers.

**Tail amplification.** When one user request fans out to N servers and must wait for all of them, it is as slow as the slowest. If each server is slow 1% of the time, the chance that at least one of 100 is slow is 1 − 0.99^100 = 63%. At large fan-out, every server's p99 becomes the user's median.

Latency also adds hop by hop along a chain of calls; a phone that makes five separate calls over 3G pays the round trip five times (Chapter 30).

*Takeaway.* Waiting time, not service time, ruins latency near full load, so plan capacity from the latency target at a load well below the limit.

### 2.4 Worked example: A 10 ms server may carry at most 54 requests a second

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

### 2.5 Trade-offs: Running hot is cheap per request and slow at the tail

- *Latency against cost.* Running hot (ρ near 0.9) is cheap per request and slow at the tail. Run low when users wait on each answer: the 10 ms server meets its 100 ms target only up to 54%. A batch system can run near 100%, because nobody waits on a single job.
- *Batching.* Grouping requests raises throughput (less overhead per item) and raises latency (items wait for the batch to fill). Use a maximum batch size *and* a maximum wait time. Chapter 76 applies this to model serving.
- *More servers against faster servers.* One server twice as fast halves S and so halves every latency. Two servers sharing one queue keep S the same but absorb bursts better. Chapter 13 compares the costs.
- **Load shedding.** Past a certain queue length, extra requests will miss their deadline anyway. Rejecting them early, with the Hypertext Transfer Protocol (HTTP) status 503 and a `Retry-After` header, protects the requests that can still succeed. Shed when a late answer is worth nothing; queue when every request must be served. Chapters 5 and 11 build on this.

### 2.6 Common mistakes: Five ways to misread latency

- *Reporting averages.* A 40 ms mean can hide a 2-second p99. Always report p50, p95 and p99.
- *Averaging percentiles.* The mean of ten servers' p99 values is not the fleet's p99. Merge the raw data or the histograms, then compute the percentile.
- *Planning to 100% capacity.* "The server handles 100 req/s, so we can send it 95" ignores queueing. Plan from the SLO, as in 2.4.
- **Coordinated omission.** A load tester that waits for each response before sending the next one sends fewer requests exactly when the server is slow, and so under-reports latency. Use an open-loop generator that sends on a fixed schedule, as the lab does.
- *Measuring too briefly.* Near saturation, queues swing for minutes. Short tests produce very noisy tails.

### 2.7 The lab: Watch p99 explode and check Little's Law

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

![A chart of latency against how busy the server is. The mean and the p99 both stay low up to about 70% busy and then climb. At 90% busy the mean is 99 ms and the p99 is 486 ms; at 99% busy the mean is 1,059 ms and the p99 is 3,737 ms. The p99 is several times the mean at every load.](../figures/part1/figure_2_2.svg)

**Figure 2.2.** Mean and p99 latency against utilisation for the 10 ms server. Both lines stay low until about 70% busy and then climb, the p99 far more steeply than the mean. Source: lab ch02_latency_vs_throughput, `python -m labs.ch02_latency_vs_throughput.queue_lab` (the same runs as Table 2.2, with extra loads at 10% and 30%).

Figure 2.3 shows how the latencies spread at two loads: latency (ms) across, and the share of requests (%) up. In step 6, fixed service times give a mean of 55.0 ms against 98.6 ms for exponential ones; the formula predicts 55 and 100.

*When your result differs.* The arrivals are seeded, so a rerun must give the same table. Compare with the sample within the stated bands and not to the last digit. A p99 outside 400 to 550 ms at ρ = 0.9 means the run was too short or the seed was changed.

![Two bar charts, one above the other, of the share of requests by latency in 25 ms steps up to 500 ms. At 50% busy, 71% finish within 25 ms, 92% within 50 ms, and the p99 is 92 ms. At 90% busy the bars are low and spread wide: 22% finish within 25 ms, the p99 is 486 ms, and 0.9% take longer than 500 ms.](../figures/part1/figure_2_3.svg)

**Figure 2.3.** Latency distribution at 50% and 90% utilisation, in 25 ms bins. The same server gives most callers a quick answer at 50% and spreads them over a long tail at 90%. Source: lab ch02_latency_vs_throughput, 200,000 requests, seed 1; 0.9% of requests at 90% busy are slower than 500 ms.

*Limits of the lab.* It simulates one queue with random arrivals and random service times whose average never changes. Real services have bursts, several stages and varying work, so their tails are usually worse than this model's.

*Check your work.* You have completed the lab when you can answer yes to each:

- [ ] My table's p99 at ρ = 0.9 is between 400 and 550 ms.
- [ ] L and λW agree within 5% at every utilisation up to 0.95.
- [ ] My plot shows latency roughly flat below ρ ≈ 0.6 and climbing steeply above 0.8.
- [ ] I predicted the p99 for step 5 correctly before running it (it halves).
- [ ] I can explain, without notes, why the server is not "overloaded" at ρ = 0.9 yet the users are unhappy.

### 2.8 Exercises: Recall the ideas, apply the formulas, extend the lab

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

### 2.9 Design record: A capacity estimate you can defend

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

### 2.10 Notes for practitioners: Percentiles, load tests and fan-out in production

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

### 2.11 Summary: Plan capacity from the latency target, not the throughput limit

- Latency is service time plus waiting time; waiting time grows with 1 / (1 − ρ).
- Plan capacity from the latency SLO, not from the throughput limit.
- Little's Law, L = λW, holds for any stable system; use it to check dashboards and size worker pools.
- Reducing variability in service time cuts waiting without adding servers.
- Fan-out turns rare slow responses into common slow pages.

Further reading: Jeffrey Dean and Luiz André Barroso, "The Tail at Scale", *Communications of the ACM*, 2013. Mor Harchol-Balter's queueing textbook (Cambridge University Press, 2013), the chapters on M/M/1 and M/G/1 queues. Gil Tene's talk "How NOT to Measure Latency" on coordinated omission.

## Chapter 3: The CAP theorem

*Needs: Chapter 1 (workers that must agree cost throughput). You will meet: the CAP (consistency, availability, partition tolerance) theorem, consistency, availability, partition tolerance, CP (consistent under partition) systems, AP (available under partition) systems, majority quorum, last writer wins, PACELC (partition: availability or consistency; else latency or consistency). Time: about 1.5 hours to read, 1 hour for the lab.*

![On a Mbarara roadside a woman frowns at her phone while a helmeted motorcycle taxi rider waits near her. Behind them an open trench holds a thick cable that has been cut in two, its thin strands showing at both ends.](../figures/illustrations/out/3.svg)

**Opening picture.** A free rider and a waiting passenger. With the cable cut, the app must either refuse the ride or accept it without being sure.

### 3.1 The problem: A cut cable forces a choice between answering and being right

A boda-boda ride app stores each rider's status (available, on a trip, offline) on three servers in two data centres, one in Kampala and one in Mbarara. One afternoon the fibre link between them is cut. A passenger in Mbarara requests a ride, and the app tries to mark the nearest rider as "on a trip".

The server in Mbarara cannot talk to the other two. It has two choices. It can refuse the request, because it cannot confirm that the other servers agree the rider is free. Or it can accept the request and reconcile later, knowing that a server in Kampala may be giving the same rider to another passenger at the same moment. There is no third choice, and this chapter explains why. Which choice is right for which data?

### 3.2 Learning goals: State the theorem, size a quorum and count the cost of each choice

By the end of this chapter you will be able to:

- state the CAP theorem precisely, including what C, A and P mean;
- explain why a partition forces a choice between consistency and availability;
- describe how a majority quorum makes a system CP, and what the minority side loses;
- describe how an AP system stays available, and what it loses when the partition heals;
- use PACELC to discuss the trade-off when there is no partition;
- run both designs through a partition and count the cost of each.

### 3.3 Core ideas: During a partition a system keeps consistency or availability, never both

*The three properties.* In the CAP theorem's precise sense:

- **Consistency (C)** means linearisability: every read returns the most recent acknowledged write, as if there were one copy of the data. This is not the C in ACID (Chapter 4).
- **Availability (A)** means every request sent to a working node gets a non-error response.
- **Partition tolerance (P)** means the system keeps operating when the network drops or delays messages between nodes.

**CAP theorem.** When a partition happens, a system must give up either C or A. Eric Brewer stated this in 2000; Seth Gilbert and Nancy Lynch proved it in 2002. The proof fits in a paragraph: put nodes on both sides of a partition, write a value on one side, read on the other. The reader either answers (and may return an old value, losing C) or waits until the partition heals (losing A).

*P is not optional.* Networks do partition: links fail, switches reboot, garbage-collection pauses make a node look dead. A distributed system cannot choose to be CA (consistent and available at once). The real question is what it does *during* a partition.

**CP systems** refuse requests they cannot make consistent. The usual tool is a majority quorum.

**Majority quorum.** An operation succeeds only if more than half the nodes take part. Two majorities always overlap, so two sides of a partition can never both accept writes. With 3 nodes, the side with 2 keeps working and the side with 1 refuses everything. Examples: ZooKeeper, etcd, and databases that use Raft or Paxos.

**AP systems** accept requests on every side and reconcile after the partition heals. Each side may accept writes to the same key, so the system needs a rule to resolve conflicts. The simplest rule is last writer wins.

**Last writer wins.** Keep the write with the latest timestamp and discard the other (LWW). LWW is simple and silently loses data. Better rules keep both versions (siblings) or merge them with CRDTs (Chapter 60). Examples: Cassandra, and DynamoDB global tables in their default mode.

*Seeing that two versions conflict.* A timestamp can only say which write is later. A **version vector** can also say that neither writer saw the other: it keeps one counter per node, and a node adds 1 to its own counter when it accepts a write. Suppose a passenger's pickup note is at {A: 2, C: 1} when the cable is cut. Through A it becomes "blue gate", {A: 3, C: 1}. Through C it becomes "near the clinic", {A: 2, C: 2}. Compare counter by counter. A's version is ahead on A and behind on C, so neither contains the other: the writes are *concurrent*, and the store keeps both as siblings. Had A's version been {A: 3, C: 2}, it would be at least as high on every counter, so it had seen C's write and may safely replace it.

**PACELC.** Daniel Abadi extended CAP: if there is a Partition, choose Availability or Consistency; Else, choose Latency or Consistency. Even with a healthy network, waiting for a majority to confirm a write takes time. Many systems choose low latency and weaker consistency most of the time, not only during partitions.

Figure 3.1 puts both designs through the same cut. CP gives up availability on the minority side; AP gives up consistency on both sides and loses writes when it heals.

![The same cluster is drawn twice: node A alone in Mbarara, nodes B and C in Kampala, and the link between the two cities cut. A client writes on each side. In the CP design A sees 1 of 3 nodes and refuses, while C copies its write to B, a majority, and accepts. When the link heals there is no conflict: A copies the writes it missed. In the AP design both sides accept, so A holds one write and B and C hold another. When the link heals, last writer wins and the other side's writes are lost.](../figures/part1/figure_3_1.svg)

**Figure 3.1.** A partition forces a choice in a three-node cluster split one against two. The CP design refuses one write and keeps one history; the AP design accepts both writes and later loses one. Source: sections 3.1 and 3.4.

*Takeaway.* When the network splits, a system must refuse some requests or answer with stale data. Choose which for each kind of data before it happens.

### 3.4 Worked example: A three-node cluster split one against two refuses or diverges

A 3-node cluster is split into {A} and {B, C}. Clients write through A and through C.

1. *Count.* A reaches 1 of 3 nodes. B and C reach 2 of 3.
2. *Majority.* A majority of 3 is 2, so only {B, C} may accept writes under CP.
3. *Compare.* Table 3.1 shows what each design does with the same requests.

**Table 3.1.** CP and AP behaviour during the worked partition

|  | CP (majority quorum) | AP (accept everywhere, LWW on heal) |
| --- | --- | --- |
| Write via A | Refused: A sees 1 of 3 nodes | Accepted on A only |
| Write via C | Accepted on B and C | Accepted on B and C |
| Read via A | Refused | Returns A's value, missing C's writes |
| Read via C | Returns the latest value | Returns C's value, missing A's writes |
| After the partition heals | No conflict: A copies the writes it missed | LWW keeps one side's writes and discards the other's |

With 5 nodes, a majority is 3, so the cluster tolerates any 2 failed or cut-off nodes. In general, a cluster of 2f + 1 nodes tolerates f failures. That is why quorum clusters have odd sizes: a 4th node adds cost without tolerating any more failures than 3.

*Try it with.* Split five nodes into {A, B} and {C, D, E}. Which side may write under CP, and how many failures does the cluster tolerate?

### 3.5 Trade-offs: Refuse requests to protect money, or answer them to stay up

- *Choose CP for money and coordination.* Account balances, leader election, locks and unique merchant codes must never diverge. Refuse when a wrong answer costs more than no answer, even if the refusals last as long as the cut.
- *Choose AP for availability-critical, merge-friendly data.* Rider locations, view counts, online presence and metrics can tolerate brief divergence, especially when merges are well defined (add-only sets, counters). Answer when silence costs more than a slightly stale reply.
- *The choice can be per operation.* Many databases let you set consistency per request: a quorum read for a wallet balance, a single-replica read for the list of nearby riders. Chapter 7 measures this.
- *Latency is paid every day.* PACELC's "else" branch applies whenever the network is healthy: every write in a CP system pays a round trip to a majority.

### 3.6 Common mistakes: Four ways to misuse the theorem

- *Calling a system "CA".* A system on one machine is CA only because it is not distributed. Once it has two nodes, partitions can happen.
- *Thinking CAP is a three-way pick.* You choose between C and A only *while* partitioned. A healthy CP system is also available.
- *Assuming AP means "no data loss".* With last-writer-wins, acknowledged writes disappear when the partition heals, and nothing reports it.
- *Using an even number of quorum nodes.* Four nodes need 3 for a majority and tolerate only 1 failure, the same as 3 nodes.

### 3.7 The lab: Run CP and AP clusters through a partition and count the cost

*Goal.* Run the same traffic through a CP cluster and an AP cluster, before, during and after a partition, and count refused requests, stale reads and lost writes.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch03_cap_theorem/cap_lab.py` in the companion repository. Three in-process nodes, A, B and C, hold one rider's status with a version (a logical timestamp plus the writer's name). The network is modelled as groups of nodes that can reach each other.

The write and read paths, where the two modes differ:

```python
def write(self, via, value):
    self.clock += 1
    version = (self.clock, via)
    peers = self.reachable(via)
    if self.mode == "CP" and len(peers) < 2:          # no majority of 3
        self.stats["writes_rejected"] += 1
        return False
    for p in peers:                                   # replicate to whoever we can reach
        self.nodes[p].value, self.nodes[p].version = value, version
        self.nodes[p].applied.add(version)
    self.stats["writes_ok"] += 1
    self.acked.append((version, value))
    return True

def read(self, via):
    peers = self.reachable(via)
    if self.mode == "CP" and len(peers) < 2:
        self.stats["reads_rejected"] += 1
        return None
    node = max((self.nodes[p] for p in peers), key=lambda n: n.version)
    self.stats["reads_ok"] += 1
    latest_acked = max(self.acked)[1] if self.acked else None
    if node.value != latest_acked:
        self.stats["stale_reads"] += 1
    return node.value

def heal(self):
    self.groups = [set("ABC")]
    newest = max(self.nodes.values(), key=lambda n: n.version)   # last writer wins
    self.stats["acked_writes_lost_at_heal"] = sum(
        version not in newest.applied for version, _ in self.acked)
    for n in self.nodes.values():
        n.value, n.version = newest.value, newest.version
        n.applied = set(newest.applied)
```

Each node remembers every version it has applied. When the link heals, the lab counts the acknowledged writes that the winning node never applied: those are the lost ones.

The traffic has three phases of 100 rounds. In each round, a client writes via A and reads via C, then writes via C and reads via A. Phase 1 is healthy, phase 2 has A cut off from B and C, and phase 3 is healed.

*Steps.*

1. Run `python -m labs.ch03_cap_theorem.cap_lab`.
2. For the CP column, explain each refused write and read: which side of the partition was it on?
3. For the AP column, explain why there are exactly 200 stale reads.
4. Explain where the 100 lost writes went, and why no client received an error for them.
5. Cut C off instead of A: add `--partition "AB|C"`. Predict both columns before you look. Whose writes does last-writer-wins drop now, and are they on the minority side?
6. On paper, take a 5-node cluster (majority 3) split into {A, B} and {C, D, E}. Which side keeps working in CP mode?

*Results to expect.* Table 3.2 is what the lab prints.

**Table 3.2.** Lab results: CP and AP clusters through a partition (from the lab, default seed)

|  | CP | AP |
| --- | --- | --- |
| Writes accepted | 500 | 600 |
| Writes refused | 100 | 0 |
| Reads answered | 500 | 600 |
| Reads refused | 100 | 0 |
| Stale reads | 0 | 200 |
| Acknowledged writes lost at heal | 0 | 100 |

CP refused every request that reached A during the partition: 100 writes and 100 reads. It never returned stale data and never lost a write. AP answered everything, but during the partition each side read only its own writes, giving 200 stale reads. When the partition healed, last-writer-wins kept C's newer value and discarded all 100 writes that A had acknowledged while cut off. Figure 3.2 sorts the writes: each column is a phase, each row is the node the client wrote through, and each cell is 100 writes.

![Two grids, one for each design. The columns are the three phases: link healthy, link cut and link healed. The rows are writes sent through A and through C, and each cell stands for 100 writes. The CP cluster accepts every cell but one: the 100 writes through A while the link is cut are refused, so it accepts 500 and refuses 100. The AP cluster accepts all 600 and refuses none, but the 100 it accepted through A during the cut are lost when the link heals.](../figures/part1/figure_3_2.svg)

**Figure 3.2.** Writes accepted, refused and later lost by the CP and AP clusters through the partition. Each cell stands for 100 writes, so the difference between the designs is one cell: refused in CP, lost in AP. Source: lab ch03_cap_theorem, `python -m labs.ch03_cap_theorem.cap_lab`, default partition.

*When your result differs.* The partition is scripted, so the counts in the table must match exactly (100 refused writes, 200 stale reads, 100 lost writes). A different count means the partition window or the node roles were edited.

*Limits of the lab.* It has three in-memory nodes and one clean cut. It cannot show a partial partition, clock skew or slow links, which break real clusters in less tidy ways.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can say, for each mode, which clients would have noticed the partition and which would not.
- [ ] I can explain why the AP mode's lost writes are worse than the CP mode's refused writes for a mobile-money balance, and better for a rider's live location.

### 3.8 Exercises: Recall the ideas, size a quorum, extend the lab

*Recall*

1. What does the C in CAP mean, and how does it differ from the C in ACID?
2. How many node failures does a 7-node majority-quorum cluster tolerate?
3. During a partition, an AP system accepts a write on both sides for the same key. Name two ways to resolve the conflict.

*Apply*

4. A 9-node majority-quorum cluster is split into 4 nodes and 5 nodes. Which side keeps working, and how many node failures does the cluster tolerate in all?

*Extend*

5. Replace last-writer-wins with siblings: on heal, keep both values if their versions are concurrent, and count how many conflicts a client would have to resolve.
6. Store a passenger's saved pickup addresses as a set and merge by union on heal. How many are lost now? What goes wrong when the passenger deletes an address on one side?
7. Add a "read-your-writes" check: a client that wrote via A then reads via A. Does AP mode satisfy it during the partition? Does CP?

*Diagnose*

8. A design review says: "Our five-node majority cluster is CP. A cut splits it into two nodes and three, so both sides now refuse writes to stay consistent." Find the error and say what each side does.

*Interview question*

9. "Design the storage that issues merchant codes for a mobile-money network. Two merchants in different regions must never get the same code. What happens when the regions are partitioned?"

*Write your own*

10. Name two kinds of record kept at two or more sites of a school, shop or clinic you know. The link between them is down for an hour. For each record choose CP or AP, say what is refused or lost, and give the copies needed to survive one failure.

The answers are under Chapter 3 in the free answers book, *Systems Design by Doing: Answers to the Questions*. Each states the answer, then the common wrong answer and why it is wrong.

### 3.9 Design record: A decision record for the rider app's data

One app needs four answers here, because a wrong wallet balance and a stale rider status do different harm. For each kind of data, the **decision record** in Table 3.3 (template in Appendix A) says which side of the lab's trade the owner accepts: 100 refused writes and 100 refused reads, or 200 stale reads and 100 lost writes.

**Table 3.3.** Decision record for the rider app's data under a partition

| Data | Choice | Reason | During a partition | Revisit when |
| --- | --- | --- | --- | --- |
| Wallet balance | CP | A balance must never diverge | The minority side refuses; the lab refused 100 writes | Refusals pass the agreed limit |
| Merchant code | CP | Two merchants must never share a code | Claims on the minority side wait | A region cannot reach a majority for hours |
| Rider status | AP | A stale status is cheap and the next update fixes it | Each side answers; the lab counted 200 stale reads | Double-booked riders pass the agreed limit |
| Saved pickup addresses | AP with a set merge | Union loses no addition | A deleted address can return | Users report returned deletions |

List your own kinds of data in the first column and fill "During a partition" before "Choice". If the owner of the data cannot accept what that cell says, the choice is wrong.

### 3.10 Notes for practitioners: Quorum settings, merge rules and what a partition looks like

Skippable on a first reading.

*Production realities.* Partitions often look like slowness: a node pauses, a switch drops packets, a route flaps. Clients cannot tell a dead node from a slow one, so timeouts decide which side acts. In the lab the cut is known at once; in production, a timeout that is too short makes healthy nodes refuse work.

*Review checklist.*

- Is every kind of data marked CP or AP, with a reason?
- Does every quorum cluster have an odd number of nodes?
- Is the merge rule for AP data written down, and does it lose nothing that matters?
- Are refused requests counted and shown to the owner of the data?
- Has the partition case been rehearsed with a real or simulated cut?
- Is it clear which clients sit on the minority side?

*Failure stories.*

- The Dynamo paper describes a shopping cart that is always writable. When two copies diverge, the cart is merged by union, and an item that was deleted can come back. Source: Giuseppe DeCandia and others, "Dynamo: Amazon's highly available key-value store", *Proceedings of the 21st ACM Symposium on Operating Systems Principles*, 2007; read in December 2026. It is the same flaw as exercise 6.
- Martin Kleppmann argues that "CP" and "AP" labels describe real databases badly, because the theorem's definitions are narrower than the guarantees products give. Source: "A critique of the CAP theorem", arXiv 1509.05393, 2015; read in December 2026.

*Further reading.* The two sources above, and Chapter 7 on consistency in practice.

### 3.11 Summary: Choose consistency or availability for each kind of data before the partition comes

- During a network partition, a distributed system must choose consistency or availability.
- CP systems use majority quorums; the minority side refuses requests.
- AP systems answer everywhere and reconcile later; last-writer-wins silently loses acknowledged writes.
- PACELC adds the everyday trade-off: latency or consistency when there is no partition.
- The right choice depends on the data, and can differ per operation.

Further reading: Seth Gilbert and Nancy Lynch, "Brewer's conjecture and the feasibility of consistent, available, partition-tolerant web services", *ACM SIGACT News*, 2002. Eric Brewer, "CAP twelve years later: how the rules have changed", *IEEE Computer*, 2012. Daniel Abadi, "Consistency tradeoffs in modern distributed database system design", *IEEE Computer*, 2012.

## Chapter 4: ACID transactions

*Needs: Chapter F5 (tables, rows and basic SQL); Chapter 3 (nodes that must agree). You will meet: ACID (four transaction guarantees), atomicity, ACID consistency, isolation, durability, write-ahead log. Time: about 2 hours to read, 1 hour for the lab.*

![In a dim savings co-operative office, a teller behind a counter holds a few banknotes in mid-air between two empty trays. He and a waiting woman look up at the hanging lamp, which has just gone dark.](../figures/illustrations/out/4.svg)

**Opening picture.** The money has left one tray and not reached the other when the lights fail. A transaction must never let the work stop here.

### 4.1 The problem: A crash or a race can destroy money in a bank app

The app of a savings and credit co-operative (SACCO) moves 30,000 shillings from a member's savings account to her loan account with two statements: subtract 30,000 from savings, add 30,000 to the loan repayment. The server crashes between them. Her savings are 30,000 lower, the loan has received nothing, and the SACCO's books no longer balance.

In another incident, two relatives send the same member 10,000 shillings by mobile money at the same moment. Each deposit reads her savings balance (100,000), adds 10,000 and writes 110,000. She should have 120,000. The second write erased the first.

Neither bug shows up in testing with one user and no crashes. Both are fixed by transactions, used correctly. What must a transaction guarantee to stop them?

### 4.2 Learning goals: Name the guarantees, name the anomalies and fix both

By the end of this chapter you will be able to:

- explain atomicity, consistency, isolation and durability with an example of each failing;
- explain how a write-ahead log or rollback journal makes a transaction atomic and durable;
- name the isolation anomalies (dirty read, non-repeatable read, lost update, write skew) and the levels that prevent them;
- recognise the read-modify-write pattern that causes lost updates, and fix it three ways;
- crash a transfer and cause a lost update in a real database, then prevent both.

### 4.3 Core ideas: A transaction makes a group of changes all-or-nothing and isolated

A transaction (Chapter F5) is a group of operations that the database treats as one unit.

**ACID** names four guarantees:

- **Atomicity.** All of the transaction happens, or none of it. A crash halfway leaves no trace.
- **ACID consistency.** The transaction moves the database from one valid state to another. The database enforces declared rules (NOT NULL, foreign keys, CHECK constraints); the application must not break invariants such as "money is neither created nor destroyed".
- **Isolation.** Concurrent transactions do not see each other's partial work. Ideally the result equals some order of running them one at a time (serialisability).
- **Durability.** Once the database says "committed", the change survives a crash or power cut.

*How atomicity and durability work.* Before changing data pages, the database writes a record of the change to a log and forces it to disk with fsync. A write-ahead log records new values; on restart, the database replays committed changes and ignores uncommitted ones.

**Write-ahead log.** The log (WAL) is written before the data pages. A **rollback journal** (SQLite's default) saves old values first; on restart, it restores them for any transaction that did not commit. Either way, a commit becomes real at one moment: when its last small change reaches disk.

*Isolation anomalies.* Weaker isolation is faster, and allows the anomalies in Table 4.1.

**Table 4.1.** Isolation anomalies and the levels that prevent them

| Anomaly | What happens | Prevented from |
| --- | --- | --- |
| Dirty read | T2 reads T1's uncommitted write; T1 then rolls back | Read committed |
| Non-repeatable read | T1 reads a row twice and gets different values | Repeatable read |
| Lost update | T1 and T2 read, compute and write the same row; one write is lost | Repeatable read in PostgreSQL; MySQL InnoDB needs SELECT ... FOR UPDATE |
| Write skew | T1 and T2 read overlapping data, write different rows, and together break a rule (two doctors both go off call) | Serialisable |

PostgreSQL defaults to read committed and MySQL InnoDB to repeatable read. SQLite is always serialisable because it allows only one writer at a time.

*The read-modify-write trap.* The lost update in 4.1 happens when an application reads a value in one statement, computes in application code, and writes in another statement, with no transaction spanning all three. The database sees two harmless statements per client and cannot protect what it cannot see. Three fixes:

1. *Do the arithmetic in the database:* `UPDATE accounts SET balance = balance + 10`. One statement, atomic.
2. *Put the read and write in one transaction* with enough isolation. The database then detects the conflict and makes one client wait or fail, and that client retries.
3. *Lock the row on read:* `SELECT ... FOR UPDATE` in PostgreSQL and MySQL, or `BEGIN IMMEDIATE` in SQLite, which takes the write lock at the start.

Read Figure 4.1 from top to bottom. At step 4 the database cannot tell that client 2's write depends on a value that has changed since it was read, because the read and the write are separate statements.

![Three columns with time running down the page: client 1, the savings account and client 2. Savings starts at 100. Step 1, client 1 reads 100. Step 2, client 2 reads 100. Step 3, client 1 writes 100 + 10 and savings becomes 110. Step 4, client 2, still using the 100 it read, also writes 100 + 10, and savings stays at 110. Two deposits of 10 were made and savings ends at 110, not 120.](../figures/part1/figure_4_1.svg)

**Figure 4.1.** Read-modify-write without a transaction loses a deposit: two deposits of 10, interleaved. Client 2 still holds the 100 it read before client 1 wrote, so savings ends at 110 and not 120. Source: section 4.4.

*Takeaway.* A transaction keeps related changes all-or-nothing, but only the isolation level you choose decides which races it still allows.

### 4.4 Worked example: Only the deposit with no transaction loses money

From here on, amounts are in thousands of shillings. The savings and loan accounts each start at 100. Two clients each deposit 10 into the savings account, interleaved.

1. *Client 1 reads.* It sees 100.
2. *Client 2 reads.* It also sees 100.
3. *Client 1 writes.* The balance becomes 110.
4. *Client 2 writes.* It adds to the 100 it read, so the balance is 110 again and one deposit is gone.

Table 4.2 sets this run beside the three fixes.

**Table 4.2.** Four ways to make two deposits of 10

| Approach | c1 reads | c2 reads | c1 writes | c2 writes | Savings end at |
| --- | --- | --- | --- | --- | --- |
| No transaction | 100 | 100 | 110 | 110 | 110 (one deposit lost) |
| Transaction (BEGIN) | 100 | 100 | Refused: c2 holds a read lock; c1 rolls back | 110 | 120 after c1 retries |
| BEGIN IMMEDIATE | 100 | Refused: c1 holds the write lock | 110 | 120 on c2's retry | 120 |
| `balance = balance + 10` | n/a | n/a | 110 | 120 | 120 |

The second and third rows are both correct, but the work moves to the application: it must catch the "database is locked" error and retry the whole transaction.

*Try it with.* Add a third client that also reads 100 before any write. With no transaction, what does the balance end at?

### 4.5 Trade-offs: Stronger isolation costs throughput and retries

- *Isolation costs throughput.* Serialisable isolation means more waiting and more retries. Most applications run at read committed and fix specific hot spots with atomic updates or row locks. Go up to serialisable when a wrong total costs more than slower writes.
- *Keep transactions short.* A transaction that holds locks while it calls an external API blocks everyone else. Open the transaction only when all the data is ready, then write and commit.
- *Durability has a price per commit.* A commit waits for an fsync, whose time depends on the disk, so measure it on yours. If one takes 5 ms (an assumption), commits made one after another cannot pass 200 a second. Batching commits (group commit) raises throughput at the cost of latency, the trade-off from Chapter 2.
- *Transactions stop at the database boundary.* Moving money between two services, each with its own database, needs a saga (Chapter 27) or an outbox (Chapter 44), not an ACID transaction.

### 4.6 Common mistakes: Five ways transactions are used wrongly

- *Autocommit by accident.* Many drivers commit each statement on its own unless you open a transaction. Two statements are then two transactions.
- *Read-modify-write in application code.* It loses a deposit in the lab with only two clients. Prefer atomic SQL updates.
- *Not retrying on serialisation failures.* A serialisable database will abort some transactions. Code that does not retry turns correctness into errors for users.
- *Assuming "repeatable read" means serialisable.* It does not prevent write skew in PostgreSQL or MySQL.
- *Storing money as floating point.* 0.1 + 0.2 is not 0.3 in binary floating point. Store whole numbers of the smallest unit, such as shillings (Chapter 32).

### 4.7 The lab: Crash a transfer in SQLite, then cause a lost update and prevent it

*Goal.* Use a real SQLite database to show a crashed transfer destroying money and a transaction preventing it, then cause a lost update and prevent it three ways.

*Setup.* Python 3.11 or later; `sqlite3` is in the standard library. The full file is `labs/ch04_acid_transactions/acid_lab.py` in the companion repository. Connections are opened with `isolation_level=None`, so Python's driver does not open transactions for you and every BEGIN and COMMIT in the code is explicit.

Part A, the transfer. Raising `Crash` and closing the connection without COMMIT behaves like a killed process: SQLite discards the open transaction.

```python
def transfer(path, amount, use_transaction, crash_midway):
    db = sqlite3.connect(path, isolation_level=None)
    try:
        if use_transaction:
            db.execute("BEGIN")
        db.execute("UPDATE accounts SET balance = balance - ? WHERE name = 'savings'", (amount,))
        if crash_midway:
            raise Crash("process died between debit and credit")
        db.execute("UPDATE accounts SET balance = balance + ? WHERE name = 'loan'", (amount,))
        if use_transaction:
            db.execute("COMMIT")
    except Crash:
        pass
    finally:
        db.close()      # closing without COMMIT discards an open transaction
```

Part B, the deposits. Each client reads and writes in separate steps so that the lab can interleave two clients by hand. `begin` is `None`, `"BEGIN"` or `"BEGIN IMMEDIATE"`, and `timeout=0` makes SQLite report a lock conflict at once instead of waiting.

```python
class Client:
    def __init__(self, path, begin=None):
        self.db = sqlite3.connect(path, isolation_level=None, timeout=0)
        self.begin = begin

    def read(self):
        if self.begin:
            self.db.execute(self.begin)
        (self.seen,) = self.db.execute(
            "SELECT balance FROM accounts WHERE name='savings'").fetchone()

    def write(self, amount=10):
        self.db.execute("UPDATE accounts SET balance = ? WHERE name='savings'",
                        (self.seen + amount,))
        if self.begin:
            self.db.execute("COMMIT")
```

The `interleave` function runs: c1 read, c2 read, c1 write, c2 write. When a step is refused, the refused client rolls back and retries after the other commits, as a real application would.

*Steps.*

1. Run `python -m labs.ch04_acid_transactions.acid_lab`.
2. In Part A, check the total of both balances in each row. Which row breaks the invariant?
3. In Part B, read the step log for each approach. Find the exact step where SQLite refused a client, and explain which lock caused it.
4. Rerun Part B in write-ahead-log mode: add `--wal`. Does c1's write still fail, or does c2's? Readers no longer block the writer in WAL mode, so the conflict moves; find where.
5. Predict what a real kill of the process (`os._exit(1)` between the two updates) would leave on disk, and compare it with the Part A rows.

*Results to expect.* Table 4.3 and Table 4.4 are what the lab prints.

**Table 4.3.** Lab results part A: crashed transfer (from the lab)

| Part A: transfer 30 from savings to loan, crash midway | Savings | Loan | Total |
| --- | --- | --- | --- |
| Without a transaction | 70 | 100 | 170 |
| With a transaction | 100 | 100 | 200 |
| No crash, with a transaction | 70 | 130 | 200 |

**Table 4.4.** Lab results part B: two deposits into savings (from the lab)

| Part B: two deposits of 10 into savings | Step log | Savings |
| --- | --- | --- |
| No transaction | all four steps ok | 110 |
| BEGIN | c1 write: database is locked; c2 write ok; c1 retry ok | 120 |
| BEGIN IMMEDIATE | c2 read: database is locked; c1 write ok; c2 retry ok | 120 |
| Atomic UPDATE | n/a | 120 |

Without a transaction, the crash lost 30,000 shillings. With a transaction, SQLite rolled the debit back. In Part B, only the approach with no transaction lost a deposit. Both transactional approaches were correct because SQLite refused the conflicting client, which then retried. Plain BEGIN refused at the write, after both clients had read; BEGIN IMMEDIATE refused earlier, at the second client's BEGIN.

Figure 4.2 plots the savings balance through the two-deposit run: the steps run across, and the balance in thousands of shillings runs up.

![Two charts, one above the other, of the savings balance after each step; both start at 100 and both axes start at 95. Without a transaction, client 1 writes and the balance is 110, client 2 writes and it is still 110: one deposit is lost. With a transaction, client 1's write is refused and the balance stays at 100, client 2 writes and it is 110, and client 1's retry brings it to 120: both deposits count.](../figures/part1/figure_4_2.svg)

**Figure 4.2.** Savings balance after each step, first with no transaction and then with plain `BEGIN`. Amounts are in thousands of shillings and the vertical axis starts at 95. Source: lab ch04_acid_transactions, `python -m labs.ch04_acid_transactions.acid_lab`.

*When your result differs.* The crash and the interleaving are scripted, so Part A's totals must be exactly 170, 200 and 200 on every run. A different total means a statement sits outside the transaction or the crash point moved.

*Limits of the lab.* It uses one SQLite file with two clients on one machine. It cannot show a server database with many connections, replicas or a disk that lies about durability.

*Check your work.*

- [ ] My Part A totals are 170, 200 and 200.
- [ ] I can explain why the no-transaction deposit lost 10 even though SQLite is serialisable.
- [ ] I can say which lock (shared read lock or reserved write lock) refused the client in each transactional row.
- [ ] I completed step 4 and can say where the conflict appears in WAL mode.

### 4.8 Exercises: Recall the ideas, apply the rules, extend the lab

*Recall*

1. Which ACID property does a write-ahead log provide, and how?
2. Give an example of write skew with two doctors and an on-call rule.
3. Why is `UPDATE ... SET balance = balance + 10` safe when read-then-write is not?

*Apply*

4. A savings account holds 500. Two deposits, of 40 and 60, both read the balance at the same moment, and each uses read-modify-write with no transaction. List the two possible final balances, then say which statement would make the result always 600.

*Extend*

5. Add a CHECK constraint `balance >= 0` and try to transfer 150 out of savings. What does the transaction do?
6. Run 4 threads, each making 1,000 deposits of 1 using read-modify-write without a transaction. How many deposits are lost? Repeat with atomic updates.
7. Implement the two-doctors write skew in SQLite. Can you make it happen? Why or why not?

*Diagnose*

8. A developer writes the withdrawal as BEGIN, read the balance, check it is at least the amount, write the new balance, COMMIT. They say: "It runs in a transaction, so two withdrawals of 80 from a balance of 100 cannot both succeed." Find the error and give the final balance.

*Interview question*

9. "Users report that their airtime bonus-points balance sometimes comes out too low after two airtime purchases at the same moment. The code reads the balance, adds points and saves it. Explain the bug and give two fixes, with the trade-offs of each."

*Write your own*

10. Find a change in your own records that must touch two entries together, such as moving stock from store to shelf. Write it as SQL between `BEGIN` and `COMMIT`. Give the total before, after, and after a crash between the two updates, with and without the transaction.

The answers are under Chapter 4 in the free answers book, *Systems Design by Doing: Answers to the Questions*. Each states the answer, then the common wrong answer and why it is wrong.

### 4.9 Design record: A failure-mode table for the SACCO transfer

The SACCO decides here that no transfer runs outside a transaction. Its reason is the first row of Table 4.5, a **failure-mode table** (template in Appendix A): a crash takes the total from 200 to 170 without a transaction and leaves it at 200 with one. The last row marks where that protection stops.

**Table 4.5.** Failure-mode table for the SACCO transfer

| Failure | Without a transaction | With a transaction | Check |
| --- | --- | --- | --- |
| Crash between debit and credit | Total falls from 200 to 170 | Debit rolled back; total stays 200 | Table 4.3 |
| Two deposits at once | One deposit lost; savings 110 | One client retries; savings 120 | Table 4.4 |
| Debit larger than the balance | CHECK constraint refuses the debit, but the credit can still run | CHECK constraint refuses it; transaction rolled back | Exercise 5 |
| Power cut after commit | Each finished statement is kept, so half a transfer can be kept | The whole committed transfer is kept | Durability, 4.3 |
| Transfer across two services | Not applicable | A transaction cannot span them; use a saga | Chapter 27 |

For your own system, name a total that must not change, as the SACCO's 200 must not, and write what each failure does to it. Any row you cannot fill from a test is a test to write.

### 4.10 Notes for practitioners: Isolation levels, retries and the limits of a transaction

Skippable on a first reading.

*Production realities.* Know your database's default isolation level: the read-modify-write that PostgreSQL refuses at repeatable read passes silently at the same level in MySQL InnoDB (Table 4.1). A retry must replay the whole transaction, starting with the read, because the value read the first time is now old.

*Review checklist.*

- Is every multi-statement change inside one transaction?
- Does the code retry a transaction that was refused or aborted?
- Is any read-modify-write replaced by an atomic update or a row lock?
- Is the isolation level named and checked against the anomalies it allows?
- Are transactions short, with no network calls inside?
- Is money stored as whole numbers of the smallest unit?
- Is there a plan for changes that cross more than one database?

*Failure stories.*

- Bailis and others studied the integrity checks that web applications written with a popular framework run in application code, such as uniqueness checks. They found that concurrent requests can break many of them, because the check and the write are not one transaction. Source: Peter Bailis and others, "Feral concurrency control: an empirical investigation of modern application integrity", *ACM SIGMOD*, 2015; read in December 2026.
- Berenson and others showed that the standard's isolation levels were ambiguous and that a popular level, snapshot isolation, allows write skew. Source: Hal Berenson and others, "A critique of ANSI SQL isolation levels", *ACM SIGMOD*, 1995; read in December 2026.

*Further reading.* The two sources above, and Chapter 27 on sagas.

### 4.11 Summary: Put related changes in one transaction and know what your isolation level allows

- A transaction is all or nothing; a crash midway leaves no trace.
- Logs (write-ahead or rollback journal) plus fsync give atomicity and durability.
- Weaker isolation levels allow named anomalies; know which ones your database's default permits.
- Lost updates come from read-modify-write split across statements; fix them with atomic updates, transactions with retries, or row locks.
- Transactions end at the database boundary; across services you need sagas or an outbox.

Further reading: Martin Kleppmann, *Designing Data-Intensive Applications*, O'Reilly, 2017, the chapter on transactions. The SQLite documentation on locking and on WAL mode.

## Chapter 5: Rate limiting

*Needs: Chapter 2 (latency and throughput limits); Chapter 4 (a read then a write loses updates). You will meet: rate limiting, quota, spike arrest, fixed window counter, sliding log, sliding window counter, token bucket, leaky bucket. Time: about 1.5 hours to read, 1 hour for the lab.*

![A guard stands at a narrow gate in a wall. Children in pale blue uniforms crowd through the gap, while three children from another school, in maroon, wait at the side behind the raised hand of the guard.](../figures/illustrations/out/5.svg)

**Opening picture.** One school pours through the narrow gate at once. The others are held at the side, though the gate was meant to be shared fairly.

### 5.1 The problem: One school's burst crowded out the others at a boundary

A bulk short message service (SMS) gateway lets schools send fee reminders to parents, and limits each school to 10 messages a second so that one school cannot crowd out the rest. The team implements it the obvious way: count messages per calendar second, and reset the count when the second changes. A school's batch job sends 10 messages at 12:00:00.95 and 10 more at 12:00:01.05. All 20 are accepted within a tenth of a second, double the promised rate.

Rate limiting protects a service from overload, enforces fair use between customers, and controls cost. Which algorithm keeps the promised rate at a boundary? This chapter sends exactly this burst through the five standard ones.

### 5.2 Learning goals: Implement five limiters and choose one for the traffic

By the end of this chapter you will be able to:

- explain why services rate-limit, and where in a system the limiter sits;
- implement fixed window, sliding log, sliding window counter, token bucket and leaky bucket;
- predict how each behaves at a window boundary;
- choose an algorithm from the trade-off between accuracy, memory and burst tolerance;
- describe the response a limited client should receive and how it should react.

### 5.3 Core ideas: Five algorithms enforce one limit and differ in memory and strictness

**Rate limiting** caps how many requests a client may make in a span of time. Every algorithm below enforces "L requests per window W". They differ in what they remember and how strictly they hold the line.

Three kinds of limit work on two time scales. A **quota** caps total use over a long span, such as 100,000 checks a month. A rate limit caps requests per second or minute. **Spike arrest** caps a short burst, such as 50 requests in any 100 milliseconds, so a sudden crowd cannot reach the backend while the rate and the quota both still look fine. An unstructured supplementary service data (USSD) gateway for a national ID check needs all three on the day exam results are announced: a monthly quota for each partner, a rate for each partner, and a spike cap for the first minute, when every parent checks at once. The algorithms below enforce the rate and, with a small window, the spike cap.

**Fixed window counter.** Divide time into windows (each whole second), count requests in the current window, reject when the count reaches L. One integer per client. Its flaw is the boundary: L requests at the end of one window and L at the start of the next are 2L in a very short span.

**Sliding log.** Keep the timestamp of every accepted request. To decide, drop timestamps older than W and compare the count with L. Exact for any span of length W, but memory grows with L per client: a limit of 10,000 an hour stores up to 10,000 timestamps per client.

**Sliding window counter.** Keep only two counters: the current and the previous fixed window. Estimate the count in the last W seconds by weighting the previous window by how much of it still overlaps:

```latex
\text{estimate} = \text{previous} \times (1 - f) + \text{current}
```

where f is how far we are into the current window (0 to 1). It assumes the previous window's requests were spread evenly.

**Token bucket.** A bucket holds up to B tokens and refills at L/W tokens per second. Each request takes one token; with no token, it is rejected. A full bucket allows a burst of B at once, then the long-run rate settles at L/W. Storage is two numbers: tokens and the last refill time. Amazon Web Services (AWS) API Gateway, for example, throttles with a token bucket: its "rate" setting is the refill rate and its "burst" setting is the bucket's capacity.

**Leaky bucket.** Requests join a queue of size B that drains at a constant L/W per second. The queue absorbs bursts, and the backend sees a perfectly steady rate, at the cost of added delay for queued requests. With a queue of zero it becomes a strict spacer: at most one request every W/L seconds.

*Where limiters sit.* Usually in the API gateway (Chapter 25) or a shared store such as Redis, so every server sees the same counts. A limiter on each server separately allows L times the number of servers. Chapter 37 builds a distributed limiter.

*What the client sees.* Hypertext Transfer Protocol (HTTP) 429 Too Many Requests with a `Retry-After` header. Well-behaved clients wait that long, with a random extra delay (Chapter 11). Many APIs also send `RateLimit-Limit` and `RateLimit-Remaining` so clients can slow down before they reach the limit.

Figure 5.1 shows why a token bucket has two settings to choose. The capacity B decides the largest burst, and the refill rate decides the long-run limit.

![A bucket with round tokens in it stands above the limiter. An arrow into the top of the bucket is the refill, L/W tokens a second; the bucket holds B tokens at most. A client sends a request to the limiter, which asks whether a token is left. If yes, it takes one token from the bucket and passes the request on to the service. If no, it sends the client the reply 429 and the request goes no further.](../figures/part1/figure_5_1.svg)

**Figure 5.1.** Token bucket with refill, take, allow and reject. A request that finds no token gets a 429 and never reaches the service. Source: section 5.3.

*Takeaway.* Every limiter trades memory for strictness. Pick the algorithm by how much of a burst you can bear at the boundary.

### 5.4 Worked example: Only the fixed window lets twenty requests through in a tenth of a second

Limit: 10 per second. Ten requests arrive at 0.95 s and ten more at 1.05 s.

1. *Fixed window.* The count resets at 1.0 s, so all 20 pass.
2. *Sliding log.* It still holds ten timestamps from the last second, so none of the second ten pass.
3. *Buckets and counter.* By 1.05 s each has room for one more request, so one more passes.

Table 5.1 gives the state that each algorithm holds when the second ten arrive.

**Table 5.1.** Five algorithms at a window boundary

| Algorithm | Accepted at 0.95 s | Accepted at 1.05 s | Why |
| --- | --- | --- | --- |
| Fixed window | 10 | 10 | 1.05 s is a new window; the count resets to 0 |
| Sliding log | 10 | 0 | All 10 earlier timestamps are within the last second |
| Sliding window counter | 10 | 1 | At 1.05 s, f = 0.05: estimate = 10 × 0.95 + 0 = 9.5, so one more fits |
| Token bucket (B = 10) | 10 | 1 | 0.1 s of refill at 10/s gives 1 token |
| Leaky bucket (queue 10) | 10 queued | 1 queued | One request has drained by 1.05 s, freeing one place |

Only the fixed window lets 20 requests through in 0.1 s. The other four stay at or near the limit.

*Try it with.* Move the second burst to 1.5 s. How many of its ten does the sliding log accept?

### 5.5 Trade-offs: No algorithm wins on every column, so choose by the failure that matters

In Table 5.2, only the sliding log is exact without adding delay, and it pays for that with the most memory.

**Table 5.2.** Five algorithms compared on memory, accuracy, bursts and delay

| Algorithm | Memory per client | Accuracy at boundaries | Allows bursts | Adds delay |
| --- | --- | --- | --- | --- |
| Fixed window | 1 counter | Poor: up to 2L | Yes, at boundaries | No |
| Sliding log | Up to L timestamps | Exact | No | No |
| Sliding window counter | 2 counters | Close | Slightly | No |
| Token bucket | 2 numbers | Up to B plus the refill | Yes, up to B, by design | No |
| Leaky bucket | Queue of B | Exact output rate | Absorbed in the queue | Yes |

- *Token bucket* is the usual default for public APIs: it is cheap, and it lets a client that has been idle send a short burst. Avoid it when the service behind cannot take that burst.
- *Sliding window counter* suits per-minute or per-hour quotas when a sliding log would hold too many timestamps.
- *Leaky bucket* fits when the downstream needs a steady rate, such as handing messages to a mobile network's SMS centre that throttles you.
- *Fixed window* is the simplest. Accept it only when a brief double rate is harmless, as with daily quotas.

### 5.6 Common mistakes: Four ways a limiter lets traffic through or blocks the wrong clients

- *Per-server limits behind a balancer.* Ten servers each allowing 10/s allow 100/s in total.
- *Read-then-increment races.* Two servers read the count 9 from Redis and both allow. Use an atomic increment or a Lua script (the lost update from Chapter 4 again).
- *Rejecting with 500 or 503.* Many clients treat these as server faults and retry at once. Send 429 with Retry-After.
- *Limiting by Internet Protocol (IP) only.* Many users share one IP behind a corporate proxy or mobile carrier. Limit by API key or account where you can.

### 5.7 The lab: Race five algorithms through a boundary burst

*Goal.* Implement the five algorithms, send each the same traffic (a burst across the 1-second boundary, then a steady 5 requests per second), and measure how many requests each accepts in its worst 1-second span.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch05_rate_limiting/rate_limit_lab.py` in the companion repository. Every limiter has one method, `allow(t)`, which takes a time in seconds and returns True or False.

Three of the five, to compare:

```python
class FixedWindow:
    def __init__(self):
        self.window, self.count = None, 0

    def allow(self, t):
        w = math.floor(t / WINDOW)
        if w != self.window:
            self.window, self.count = w, 0
        if self.count < LIMIT:
            self.count += 1
            return True
        return False


class SlidingWindowCounter:
    def __init__(self):
        self.window, self.current, self.previous = 0, 0, 0

    def allow(self, t):
        w = math.floor(t / WINDOW)
        if w != self.window:
            self.previous = self.current if w == self.window + 1 else 0
            self.window, self.current = w, 0
        overlap = 1 - (t / WINDOW - w)
        if self.previous * overlap + self.current < LIMIT:
            self.current += 1
            return True
        return False


class TokenBucket:
    def __init__(self, capacity=LIMIT):
        self.capacity, self.tokens, self.last = capacity, capacity, 0.0

    def allow(self, t):
        self.tokens = min(self.capacity, self.tokens + (t - self.last) * LIMIT / WINDOW)
        self.last = t
        if self.tokens >= 1:
            self.tokens -= 1
            return True
        return False
```

The measuring function slides a 1-second span across the accepted requests and returns the most it ever contains. For the leaky bucket it measures the times requests *leave* the queue, because that is the rate the backend sees.

*Steps.*

1. Run `python -m labs.ch05_rate_limiting.rate_limit_lab`.
2. Confirm that the fixed window lets through twice the limit, and see which others go over by one.
3. Explain why the token bucket accepted 11 of the burst, not 10.
4. Give both buckets a capacity of 20: add `--bucket-capacity 20`. What is the token bucket's worst 1-second span now, and is that acceptable? Why does the leaky bucket still deliver at most 10 a second?
5. See how long messages wait in the leaky bucket: add `--show-waits`. What is the longest wait?
6. Work out, on paper, what happens to 100 messages spread evenly over 10 seconds (exactly 10 per second). Which algorithms reject any of them, and why? Check your answer in the answer key.
7. On paper, write the response a limited client should receive when the limiter rejects a request, and how that client should react. Use the status from Exercise 3 and a header that says when to retry. Check your answer in the answer key.

*Results to expect.* Table 5.3 is what the lab prints.

**Table 5.3.** Lab results: five algorithms through a boundary burst (from the lab)

| Algorithm | Accepted (of 60) | Accepted from the burst (of 20) | Most in any 1-second span |
| --- | --- | --- | --- |
| Fixed window | 60 | 20 | 20 |
| Sliding log | 50 | 10 | 10 |
| Sliding window counter | 51 | 11 | 11 |
| Token bucket | 51 | 11 | 11 |
| Leaky bucket | 51 | 11 | 10 (as seen by the backend) |

Every algorithm accepts all 40 steady requests. They differ only on the burst. The fixed window doubles the limit; the sliding log holds it exactly; the other three allow one extra request because of refill or overlap weighting, while the leaky bucket delivers it later so that the backend never sees more than 10 in a second.

Figure 5.2 sets the worst 1-second spans against the limit: each box is one request let through.

![Five rows of boxes, one box for each request in the busiest 1-second span, with a dashed line after the limit of 10. The fixed window lets through 20, twice the limit. The sliding log lets through 10, the sliding window counter 11 and the token bucket 11. The leaky bucket sends 10 on to the backend.](../figures/part1/figure_5_2.svg)

**Figure 5.2.** Most requests let through in any 1-second span by each algorithm, with the limit of 10. The leaky bucket's count is taken where the requests reach the backend. Source: lab ch05_rate_limiting, `python -m labs.ch05_rate_limiting.rate_limit_lab`.

Figure 5.3 follows the token bucket through the burst, with the 20 requests in order across and the tokens left up.

*When your result differs.* The burst times are fixed, so the table must match exactly. If the sliding window counter or token bucket accepts a different number, check how your clock rounds the 0.1 s gap.

![A bar chart of the tokens left after each of 20 requests, with a tick under each accepted request and a cross under each refused one. The bucket starts with 10 tokens. Requests 1 to 10, sent from 0.95 seconds, are accepted and the bars step down from 9 to almost 0. By 1.05 seconds the refill has added about one token. Request 11 finds a hair under one token and is refused, request 12 takes the token, and requests 13 to 20 are refused.](../figures/part1/figure_5_3.svg)

**Figure 5.3.** Tokens left in the bucket after each burst request. The bucket starts full, with 10 tokens. Request 11 is refused because rounding in the computer's arithmetic leaves the bucket very slightly under one token. Source: lab ch05_rate_limiting, `python -m labs.ch05_rate_limiting.rate_limit_lab`.

*Check your work.*

- [ ] My table matches.
- [ ] I can explain the sliding window counter's 11th request using the formula in 5.3.
- [ ] In step 4 I found that a larger bucket raises the worst span to about 20.
- [ ] I can say which algorithm I would put in front of a payment API and why.

### 5.8 Exercises: Recall the ideas, apply the buckets, extend the lab

*Recall*

1. A sliding log enforces 1,000 requests per hour. How many timestamps might it store per client?
2. What does a token bucket's capacity control, and what does its refill rate control?
3. Why should a rate-limited response be 429 rather than 503?

*Apply*

4. A token bucket holds at most 20 tokens, refills at 5 tokens a second and starts full. Forty requests arrive at once at time 0. How many are accepted? Two seconds later another 40 arrive at once. How many are accepted?

*Extend*

5. Implement a distributed fixed window using a dictionary standing in for Redis, shared by 3 "servers" in threads. Show the race with a non-atomic read then write, then fix it with a lock.
6. Add per-client limits: 3 schools, one sending 50 messages a second. Show that the other two are unaffected.
7. Implement the Generic Cell Rate Algorithm (GCRA), which stores one timestamp per client. Compare it with the token bucket on the lab traffic.

*Diagnose*

8. A review says: "The bucket holds 20 tokens and refills at 5 a second, so this limiter lets a client send 5 requests a second and no more." Find the error and say how many requests a client that was idle can send in its first 2 seconds.

*Interview question*

9. "Design rate limiting for an SMS gateway with 1 million sender accounts, a limit of 100 messages per minute per account, and 50 gateway servers. Where is the state, what algorithm, and what happens if the state store goes down?"

*Write your own*

10. Something at your school or workplace runs out when one person takes too much: printer pages, Wi-Fi data, free messages. Protect it with a token bucket. Choose B and the refill rate, then calculate the most one person can take in the first hour and in a full day.

The answers are under Chapter 5 in the free answers book, *Systems Design by Doing: Answers to the Questions*. Each states the answer, then the common wrong answer and why it is wrong.

### 5.9 Design record: A rate-limit decision record for the SMS gateway

The gateway needs two limiters, because it makes two promises: schools may send short bursts, and the SMS centre must never see one. In Table 5.4, a **decision record** (template in Appendix A), the lab's worst seconds settle both: 11 for the token bucket facing the schools and 10 for the leaky bucket facing the SMS centre.

**Table 5.4.** Rate-limit decision record for the school SMS gateway

| Item | Choice | Basis |
| --- | --- | --- |
| Rule | 10 messages a second for each school | assumption (set by the product) |
| Key | School account, not IP address | one school may send from many addresses |
| Algorithm | Token bucket with capacity 10 | allows short bursts; the lab's worst second was 11 |
| Smooth output to the SMS centre | Leaky bucket in front of it | the lab's backend saw at most 10 a second |
| State | Shared store with atomic increments | per-server counters allow 10 times the limit on 10 servers |
| Response | 429 with Retry-After | clients back off instead of retrying at once |
| Revisit when | Complaints about refused bursts, or worst second above 12 | from the lab, the fixed window reached 20 |

The rule and the key are the rows to rethink for your own service: who shares one limit, and how large a burst does an honest customer send? Set the bucket's capacity from the second answer.

### 5.10 Notes for practitioners: Where the state lives and what clients should see

Skippable on a first reading.

*Production realities.* A shared limiter adds a call to a store on every request, so decide what happens when the store is down: allow everything, or refuse everything. Step 6 shows a smaller trap. A school that sends at exactly its limit has some messages refused by the sliding log and the sliding window counter, because of rounding, so set limits with a little headroom.

*Review checklist.*

- Is the limit keyed by account, not only by address?
- Is the counter shared across servers and updated atomically?
- Does the response carry 429 and Retry-After?
- Is the failure mode of the limiter's store decided and tested?
- Is the algorithm chosen for the burst behaviour the client needs?
- Are limited requests counted, so the limit can be tuned?

*Failure stories.*

- Stripe describes four kinds of limiter it runs: one on request rate, one on concurrent requests and two load shedders that drop lower-priority traffic first when the fleet is busy. The load shedders protect critical requests when the others are not enough. Source: Paul Tarjan, "Scaling your API with rate limiters", Stripe engineering blog, 2017; read in December 2026.
- Cloudflare reports that its sliding window counter, which uses the approximation in 5.3, was accurate on real traffic. Source: Cloudflare engineering blog, "How we built rate limiting capable of scaling to millions of domains", 2017; read in December 2026.

*Further reading.* The two sources above, and Chapter 25 on the API gateway.

### 5.11 Summary: Limit centrally, count atomically and answer with 429

- Fixed windows are cheap but allow double the limit at boundaries.
- Sliding logs are exact but cost memory proportional to the limit.
- Sliding window counters approximate the log with two integers.
- Token buckets allow bursts up to their capacity; leaky buckets smooth output.
- Limit centrally, increment atomically, and answer with 429 and Retry-After.

Further reading: Cloudflare engineering blog, "How we built rate limiting capable of scaling to millions of domains", 2017. Stripe engineering blog, "Scaling your API with rate limiters", 2017. IETF draft "RateLimit header fields for HTTP".

## Chapter 6: API design

*Needs: Chapter 4 (atomicity: a change happens fully or not at all); Chapter 5 (the rate-limit response and Retry-After). You should know what a Hypertext Transfer Protocol (HTTP) request and response look like. You will meet: idempotency, idempotency key, offset pagination, cursor pagination. Time: about 2 hours to read, 1.5 hours for the lab.*

![A mother sits on a bench under a mango tree and looks with worry at the phone in her hand. Behind her, through the office window of a school, a bursar sits beside an open cash box.](../figures/illustrations/out/6.svg)

**Opening picture.** Her phone has heard nothing back. The school may already have the money, so a second try must not make her pay twice.

### 6.1 The problem: A lost response charges a parent twice and paging shows the same payment twice

A parent pays 50,000 shillings of school fees from a mobile app. The request reaches the server and her mobile-money wallet is debited, but the phone loses signal before the response arrives. The app sees a timeout and does what most clients do: it retries. She pays twice.

In the same app, the school bursar scrolls through the fee-payment history, 10 at a time. While she reads page 1, three new payments arrive. Page 2 now starts three items earlier, and she sees three payments twice.

Both bugs come from what the API promises, so no fix inside the server alone will remove them. What must it promise so that a retry charges nothing and a new payment moves nothing?

### 6.2 Learning goals: Design an API that is safe to retry and stable to page through

By the end of this chapter you will be able to:

- design resource URLs and choose HTTP methods and status codes correctly;
- explain which HTTP methods are idempotent, and why POST is the dangerous one;
- implement idempotency keys that make POST safe to retry;
- explain why offset pagination breaks under concurrent writes, and implement cursor pagination;
- show, with a real HTTP server, that retries charge once and pages repeat nothing.

### 6.3 Core ideas: A retry must repeat no side effect and a page must not shift

*Resources and methods.* A REST (representational state transfer) API names things (nouns) in URLs and uses HTTP methods as verbs: `GET /payments` lists, `POST /payments` creates, `GET /payments/42` reads one, `PATCH /payments/42` changes part of it, `DELETE /payments/42` removes it. Plural nouns and no verbs in paths (`/payments`, not `/createPayment`) keep an API predictable.

*Status codes carry meaning that clients act on.* Table 6.1 lists the main codes and what a client should do.

**Table 6.1.** Status codes and what a client should do

| Code | Meaning | What a client should do |
| --- | --- | --- |
| 200 OK, 201 Created | Success; 201 includes a `Location` header | Continue |
| 400 Bad Request | Malformed request | Fix the request; do not retry |
| 401 / 403 | Not authenticated / not allowed | Re-authenticate or stop |
| 404 Not Found | No such resource | Stop |
| 409 Conflict | The request clashes with current state | Re-read, then decide |
| 422 Unprocessable Content | Well formed but invalid | Fix the data; do not retry |
| 429 Too Many Requests | Rate limited (Chapter 5) | Wait for `Retry-After` |
| 500, 502, 503, 504 | Server or upstream failure | Retry with backoff, if the operation is safe to retry |

**Idempotency.** An operation is idempotent if doing it twice has the same effect as doing it once. GET, PUT and DELETE are idempotent by definition: deleting payment 42 twice still leaves it deleted. POST is not: two POSTs create two payments.

The trouble is that a client cannot tell "the request never arrived" from "the request succeeded but the response was lost". Both look like a timeout. So the client must be able to retry safely, and for POST that needs help from the server.

**Idempotency key.** The client generates a unique key (a universally unique identifier (UUID)) for each logical operation and sends it in a header, `Idempotency-Key`. The server stores the key with the response the first time. If the same key arrives again, the server returns the stored response without repeating the side effect. Three rules make it correct:

1. Check for the key and perform the side effect atomically, so that two concurrent retries cannot both charge.
2. If the same key arrives with a *different* body, reject it with 422: it is a client bug, not a retry.
3. Keep keys for long enough to cover retries (Stripe may remove keys once they are at least 24 hours old), then expire them.

**Offset pagination** (`?offset=20&limit=10`) asks for "items 21 to 30 of the list as it is now". If items are inserted or deleted between pages, everything shifts and the client sees duplicates or misses items. It is also slow on deep pages, because the database must count past every skipped row.

**Cursor (keyset) pagination** asks for "the next 10 items after the last one I saw". The server returns an opaque `next_cursor` that encodes the last item's sort key, here its id. New inserts cannot shift a position that is defined by a key, not a count. The query is `WHERE id < :last_id ORDER BY id DESC LIMIT 10`, which an index answers in about the same time at any depth.

In Figure 6.1 the parent's phone sends the same key three times. Only the first reaches the charge, and the charge and the stored key commit together, so a crash cannot leave one without the other.

![Three columns with time running down the page: a parent's phone, the payments API and its database, which holds the keys and the wallet. 1, the phone sends POST /payments with key K and UGX 50,000. K is new, so the database debits UGX 50,000 and saves K with the reply in one transaction. The reply, 201 Created, is lost on its way back. 2, the phone retries with the same key and body. K is stored, so the saved 201 reply is replayed and nothing is debited. 3, the same key arrives with UGX 90,000. The body differs, so the reply is 422 and nothing is debited.](../figures/part1/figure_6_1.svg)

**Figure 6.1.** POST with an idempotency key showing three outcomes: charged, replayed and refused. Only the first moves money. Source: section 6.3.

For work that outlasts the request, return `202 Accepted` with a status link and finish the job later (Chapter 9). For a large upload, let the client ask how many bytes arrived and resume from there (Chapter 61).

*Takeaway.* Make a retry safe with a key the server stores in the same step as the action, and make paging stable with a cursor rather than an offset.

### 6.4 Worked example: Offset paging shows three payments twice and cursor paging shows none

There are 25 payments, newest first (ids 25 down to 1). A client reads 10 per page.

1. *Page 1.* Both methods return ids 25 to 16.
2. *Inserts.* Three new payments (26, 27, 28) arrive.
3. *Page 2.* Offset skips ten rows of the new list. The cursor asks for ids below 16.

Table 6.2 sets the two pages side by side.

**Table 6.2.** Offset against cursor pagination while rows are added

|  | Offset pagination | Cursor pagination |
| --- | --- | --- |
| Page 1 | ids 25 to 16 | ids 25 to 16; cursor = "after 16" |
| 3 inserts | the list is now 28 to 1 | no effect on the cursor |
| Page 2 | offset 10 of the new list: ids 18 to 9 | ids below 16: 15 to 6 |
| Duplicates | 18, 17, 16 seen twice | none |

The offset client sees three items twice. If three items had been *deleted* instead, it would have skipped three items it never saw, which is worse because nothing looks wrong.

*Try it with.* Instead of three inserts, delete payments 20, 19 and 18 after page 1. Which ids does each method return on page 2?

### 6.5 Trade-offs: Cursors and keys add safety and cost a new store and no page jumps

- *Cursors cannot jump to page 50.* Use offset when people must go to a page number and the data barely changes.
- *Cursors must be opaque.* Encode them (base64 JSON, or signed) so that clients do not build them by hand and you can change what they contain later.
- *The idempotency store is a new dependency.* It must be as durable as the side effect it guards; keep it in the same database transaction as the payment when you can. It is worth the cost when a repeated request would repeat money or messages.
- *Version the API from day one, and change it in a way old clients survive.* A path prefix (`/v1/`) lets a new major version sit beside the old one. Inside a version, add only optional fields; renaming or removing a field is a breaking change. Suppose a savings and credit co-operative (SACCO) member API renames `balance` to `balance_ugx` and three partner apps stop showing balances. The safe path starts by sending both fields for a while. Mark the old one with a `Deprecation` header (Request for Comments (RFC) 9745) and a `Sunset` header carrying the retirement date (RFC 8594), and tell partners the date. Each partner then keeps a *contract test* in its own build: it calls the API and checks the fields it reads, so a break stops a build before it reaches a member's screen.
- *Errors should be machine-readable.* A consistent error body (RFC 9457, "problem details") with a stable error code lets clients act without parsing English.

### 6.6 Common mistakes: Five habits that cause double charges, shifting pages and broken partners

- *Using 200 for errors* with `{"success": false}` in the body. Proxies, retries and monitoring all rely on the status code.
- *Retrying POST without a key.* Every retry layer (the app, a proxy, a gateway) multiplies the risk of a double charge.
- *Storing the key after the side effect, outside a transaction.* A crash between the two leaves the charge done and the key missing, so the retry charges again.
- *Trusting a cursor because it looks scrambled.* Base64 hides nothing: anyone can decode the lab's cursor and change the id inside. Check on every page that the caller may see those rows, and sign the cursor if a changed one could do harm.
- *Accepting raw queries through the API.* A school-fees endpoint that takes SQL, or exposes its tables, from a bank partner ties every client to the table layout, so renaming one column breaks the bank. Offer named resources and filters, and keep the tables private.

### 6.7 The lab: Build a real HTTP API with idempotency keys and cursors

*Goal.* Run a real HTTP server on your machine, show that retries with the same idempotency key charge once, then page through a list while new items arrive, with offsets and with cursors.

*Setup.* Python 3.11 or later, standard library only (`http.server`, `urllib`). The full file is `labs/ch06_api_design/api_lab.py` in the companion repository. The server listens on a free local port and runs in a background thread; the lab talks to it over real HTTP.

The idempotent create. The lock makes "check the key, charge, store the key" one atomic step:

```python
with LOCK:
    if key in IDEMPOTENCY:
        seen_body, status, response = IDEMPOTENCY[key]
        if seen_body != body:
            return self.send_json(422, {"error": "key reused with a different body"})
        return self.send_json(status, response, {"Idempotent-Replayed": "true"})
    CHARGES["count"] += 1                       # the wallet is debited once
    payment = {"id": len(PAYMENTS) + 1, "amount_ugx": amount}
    PAYMENTS.append(payment)
    IDEMPOTENCY[key] = (body, 201, payment)
self.send_json(201, payment, {"Location": f"/payments/{payment['id']}"})
```

The cursor page. The cursor is base64-encoded JSON holding the last id seen:

```python
after = decode_cursor(q["cursor"][0]) if "cursor" in q else None
newest_first = list(reversed(PAYMENTS))
if after is not None:
    newest_first = [p for p in newest_first if p["id"] < after]
items = newest_first[:limit]
nxt = encode_cursor(items[-1]["id"]) if len(items) == limit else None
self.send_json(200, {"items": items, "next_cursor": nxt})
```

*Steps.*

1. Run `python -m labs.ch06_api_design.api_lab`.
2. In Part A, check that the retry returned the same payment id and the header `Idempotent-Replayed: true`, and that the wallet was debited once.
3. In Part B, compare the duplicates for offset and cursor paging, and match them to the worked example.
4. Run with `--serve`: the server starts, prints its address and two example `curl` commands, and waits until you press Enter. From another terminal, try a POST with no key, with a key, and with a reused key and a new amount.
5. Run `python -m labs.ch06_api_design.api_lab --race 20`. Part C sends the same key from 20 clients at once, first to the server above and then to a broken copy. The broken copy checks the key, calls a slow wallet service and only then charges. The lab holds that service until all the requests have passed the check, so you see the worst case on every run. How many debits happen on each?
6. Run with `--change delete`: Part B now deletes the three newest payments after page 1. What does each paging method miss?

*Results to expect.* The lab prints what Table 6.3, Table 6.4 and Table 6.5 show.

**Table 6.3.** Lab results part A: requests with idempotency keys

| Part A request | Status | Response |
| --- | --- | --- |
| First request, key k-1, UGX 50,000 | 201 | payment id 1 |
| Retry, same key, same body | 201 | payment id 1, replayed |
| Same key, UGX 90,000 | 422 | key reused with a different body |
| No key | 400 | Idempotency-Key header required |

Wallets debited: 1.

**Table 6.4.** Lab results part B: pagination under inserts (from the lab)

| Part B | Items read | Duplicates | Missed from the original 25 |
| --- | --- | --- | --- |
| Offset | 28 | 3 | none |
| Cursor | 25 | 0 | none |

**Table 6.5.** Lab results: options run (from the lab)

| Option run | Result |
| --- | --- |
| `--race 20` | with the lock: wallet debited 1 time; check, then charge: 20 times |
| `--change delete` | offset: read 22 items, missed payments 13, 14 and 15; cursor: missed none |

*When your result differs.* The server is local and the payments are fixed, so the counts must match: one debit, three duplicates with offsets and none with cursors. A different count means the key was not stored with the charge or the cursor was built from an offset. In the last run the broken copy must show 20 debits, however busy the computer is, because the lab holds the wallet service until all 20 requests have passed the check.

*Check your work.*

- [ ] The wallet was debited exactly once in Part A.
- [ ] Offset paging read 3 duplicates and cursor paging read none.
- [ ] In step 5, the broken server debited the wallet 20 times and the locked one once.
- [ ] I can explain why the key must be stored in the same atomic step as the charge.

### 6.8 Exercises: Recall, apply, extend and one interview question

The answers are under Chapter 6 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. Which of GET, POST, PUT, PATCH and DELETE are idempotent by definition?
2. Why can a client not tell a lost request from a lost response?
3. Why is offset pagination slow on page 10,000?

*Apply*

4. A school fees app sends `POST /payments` and the mobile network drops the response. The app retries three times with the same `Idempotency-Key`, then once with the same key and a changed amount. List the status each of the five requests should get and how many debits happen.

*Extend the lab*

5. Add expiry: forget idempotency keys after 24 hours (use a fake clock). What should happen to a retry that arrives after expiry?
6. Store payments and keys in SQLite (Chapter 4) in one transaction, and show that a crash between the charge and the key write cannot cause a double charge.
7. Add `GET /payments?created_after=...` with cursor paging sorted by (created\_at, id). Why does the cursor need both fields?

*Diagnose*

8. A handler runs: look up the idempotency key; if absent, charge the wallet, then store the key with the result. The author says retries are safe because the key blocks repeats. Name two ways a payment is still charged twice.
9. A SACCO member API renames `balance` to `balance_ugx` in version 1 on a Friday, with no notice. Three partner apps show blank balances by Monday. Name what was wrong and the steps that would have avoided it.
10. A school-fees API lets a bank partner send `POST /query` with a SQL `SELECT` against the `pupil_fees` table. Next term the school splits that table in two and the bank's reconciliation stops. Name what was wrong and what the API should offer instead.

*Interview question*

11. "Design the API for a boda-boda app's 'request a ride' endpoint. Mobile networks are unreliable and users tap the button repeatedly. How do you make sure each tap sequence creates at most one ride?"

*Write your own*

12. Which paper form at your clinic, school or shop gets handed in twice by mistake? Design the `POST` request that replaces it: path, fields and source of the idempotency key. Then tabulate the status and number of records after a first send, a retry and a changed body.

### 6.9 Design record: An API decision record for the ride-request endpoint

A rider who taps twice must get one ride. The **decision record** in Table 6.6 (template in Appendix A) rests that promise on where the key is stored, because in the lab the server that checked the key first and charged later debited the wallet 20 times for one key, against once for the locked one.

**Table 6.6.** API decision record for the ride-request endpoint

| Decision | Choice | Reason | Revisit when |
| --- | --- | --- | --- |
| Route and method | `POST /v1/rides` | A noun, versioned from day one | A breaking change to the response shape |
| Retry safety | Client sends an `Idempotency-Key`, made at the first tap and reused | Taps and network retries must create at most one ride | Keys are seen reused across different riders |
| Key storage | Same database transaction as the ride, kept 24 hours | A crash cannot leave a ride without its key | Retries are seen after 24 hours |
| Reused key, new body | 422 with a problem-details body | It is a client bug, not a retry | Never; this is the rule |
| Second ride for one rider | 409 from a unique constraint on active rides | A second line of defence behind the key | Riders may book for others |
| Listing rides | Cursor pagination on (created_at, id), opaque cursor | Inserts never shift a page | A screen needs "go to page N" |

For an endpoint of your own, begin with the action that must not happen twice. Then name the moment the key is made and the transaction that stores it.

### 6.10 Notes for practitioners: Stripe's keys and the cost of a store

Skippable on a first reading.

Stripe documents idempotent requests: the first result is saved, including failures, and a retry with the same key returns that result; a reused key with different parameters is an error. Brandur Leach's 2017 article, "Implementing Stripe-like idempotency keys in Postgres", shows the key and the side effect committed together in one database, which is rule 1 of this chapter. RFC 9110 defines which methods are idempotent, and RFC 9457 defines the problem-details error body. Read dates: December 2026. The cost is a new store to keep alive, so size it as you would size any table: one row per write that a client may retry.

### 6.11 Summary: Make retries safe, page by key and say what went wrong

- Status codes tell clients whether to retry; use them precisely.
- GET, PUT and DELETE are idempotent; POST needs idempotency keys.
- Check the key and perform the side effect atomically; reject a reused key with a different body.
- Offset pagination shifts under concurrent writes; cursors anchored on a key do not.
- Make cursors opaque, version the API, and return machine-readable errors.

Further reading: Stripe API documentation, "Idempotent requests". RFC 9110, *HTTP Semantics*, sections on methods and status codes. RFC 9457, *Problem Details for HTTP APIs*.

## Chapter 7: Strong vs eventual consistency

*Needs: Chapter 3 (the choice between consistency and availability during a partition). You will meet: strong consistency, eventual consistency, session guarantees, replication lag, quorum, gossip. Time: about 2 hours to read, 1 hour for the lab.*

![A maize trader stands beside a full, tall sack in a market and frowns at the phone in her hand. A basket of maize cobs is at her side. Far behind her, a painter is still putting new colour on a blank board at another stall.](../figures/illustrations/out/7.svg)

**Opening picture.** She saved a new price, but the page still shows the old one. It read a copy that the change has not reached yet.

### 7.1 The problem: A price saved a moment ago still reads back as the old one

A trader updates the price of a 100 kg bag of maize in a market-price app. The app says "saved", and the page reloads showing the old price. She saves again. Same result. A few seconds later the new price appears.

The write went to one replica of the price store and was copied to the others in the background. The reload read from a replica that had not caught up yet. Nothing was broken: the system was *eventually* consistent, and the user read during the gap. How many replicas must a write and a read touch so that no read falls into it?

### 7.2 Learning goals: Choose a quorum and measure the stale reads it leaves

By the end of this chapter you will be able to:

- define strong consistency (linearisability), eventual consistency and the session guarantees between them;
- explain replication lag and why it causes stale reads;
- choose N, R and W for a quorum system, and explain why R + W > N prevents stale reads;
- explain how gossip spreads updates and why it takes about log N rounds;
- measure stale-read rates and write latency for different quorum settings.

### 7.3 Core ideas: Replicas agree eventually, and R + W > N makes every read meet the latest write

*A spectrum, not a switch.*

- **Strong consistency** (linearisability) means that once a write is acknowledged, every later read sees it, as if there were one copy.
- **Eventual consistency** means that if writes stop, all replicas eventually hold the same value. Until then, reads may return old values. It promises nothing about *when*.
- **Session guarantees** sit between them. *Read-your-writes*: a user always sees her own writes. *Monotonic reads*: a user never sees time go backwards (a newer value, then an older one). These cover most user-facing complaints at far lower cost than strong consistency.

**Replication lag** is the time a write takes to reach every replica. In leader-follower or leaderless replication, a write reaches replicas at different times. The lag is usually milliseconds but grows to seconds or minutes under load, during network trouble, or after a replica restarts. A read that lands on a lagging replica is *stale*. A replica is one copy of a value; a cached or exported copy drifts in the same way. Name the source of record, the copy that wins when they disagree, and treat every other copy as late by some lag (Chapter F5).

A **quorum** is the number of replicas that must answer before an operation counts. Leaderless stores (Dynamo, Cassandra, Riak) keep N copies of each key. A write is acknowledged once W replicas have stored it; a read asks R replicas and returns the newest version among their answers.

```latex
R + W > N \implies \text{every read set overlaps every acknowledged write set}
```

If any R replicas and any W replicas must share at least one member, the read always reaches at least one replica holding the latest acknowledged write. With N = 3, the common choice is W = 2 and R = 2.

Quorums trade latency for freshness. A write must wait for the W-th fastest replica, and a read for the R-th fastest. W = 1 and R = 1 is fastest and stalest.

*Limits of quorums.* R + W > N closes the gap in the simple model this chapter uses. Real systems have edge cases: a write that fails after reaching fewer than W replicas may still be visible on some, and "sloppy quorums" during failures (Chapter 41) write to stand-in nodes outside the usual N. Two concurrent writes leave no single newest version (3.3). Linearisable reads need extra mechanisms such as read repair before returning, or a consensus protocol.

**Gossip** lets replicas, or the nodes of a large cluster, learn about changes without a central coordinator. In each round, every node that knows an update tells one node picked at random. In the lab a node may even pick itself, which wastes that message. The number of informed nodes roughly doubles each round until most know, then the last few are found slowly. The expected number of rounds to reach all N nodes is about:

```latex
\log_2 N + \ln N
```

That is about 23 rounds for 10,000 nodes. Cassandra and Consul use gossip for membership and failure detection.

In Figure 7.1 the write reached A and B, and the read asks B and C. Try any other two replicas for each: the sets always share one, and that replica returns the latest acknowledged version.

![Three replicas, A, B and C, stand in a column. On the left a trader saves a new price: it has reached A and B, the write set, and is still on its way to C. On the right the trader reloads the page, which reads from B and C, the read set. B answers with the new price and C with the old one, so the read returns the new price. The two dashed outlines, write set and read set, overlap on B.](../figures/part1/figure_7_1.svg)

**Figure 7.1.** With R + W > N, every read set shares a replica with every write set. Replica B stands in both dashed outlines, and it carries the new price to the reader. Source: section 7.3.

*Takeaway.* Choose R and W for each kind of data. R + W > N gives fresh reads while every replica set keeps to the usual N; anything lower buys speed at the price of stale answers you should measure.

### 7.4 Worked example: With three replicas only the settings above R + W = 3 are guaranteed fresh

N = 3 replicas, mean replication delay 50 ms, a new version every 10 ms.

1. *Add.* For each setting add R and W.
2. *Compare.* If R + W is more than N = 3, every read set meets every write set.
3. *Read off.* Table 7.1 shows which settings guarantee a fresh read.

**Table 7.1.** Quorum settings for N = 3 and what each gives

| Setting | Overlap guaranteed? | Effect |
| --- | --- | --- |
| W = 1, R = 1 | No (1 + 1 = 2, not > 3) | Fast writes, many stale reads |
| W = 2, R = 1 | No (3, not > 3) | Writes wait for 2; a read of 1 replica can still miss |
| W = 2, R = 2 | Yes (4 > 3) | Every read finds the latest acknowledged version |
| W = 3, R = 1 | Yes | Slow writes (wait for the slowest replica); fast reads |
| W = 1, R = 3 | Yes | Fast writes; slow reads |

With exponential delays of mean 50 ms, the expected wait for the fastest of 3 replicas is 50/3 ≈ 17 ms, for the second fastest 17 + 25 = 42 ms, and for the slowest 42 + 50 = 92 ms. These are means; the lab measures the medians.

*Try it with.* Let N = 5. Is W = 3, R = 3 safe? Is W = 2, R = 3? What does each cost?

### 7.5 Trade-offs: Quorums move cost between reads and writes, so choose per operation

- *Choose per operation.* Cassandra and DynamoDB let you choose the consistency level per request. Use quorum (or strongly consistent) reads when staleness causes harm (balances, permissions), and fast reads elsewhere (feeds, view counts).
- *Read-your-writes cheaply.* Route a user's reads to the leader for a few seconds after she writes, or carry the version she wrote in her session and wait for a replica that has it. This is enough when only the writer must see the change at once.
- *Geography multiplies latency.* A quorum across three regions waits for a cross-region round trip, taken here as 50 to 150 ms (an assumption; measure your own). Keeping the quorum inside one region avoids that wait, and copies to other regions then arrive late.
- *Gossip is slow but survives failures.* It needs no coordinator, at the cost of seconds of propagation in large clusters.

### 7.6 Common mistakes: Four ways to misjudge stale reads

- *Reading from replicas behind a balancer without thinking.* Two requests from one user can hit replicas at different lags and see time go backwards.
- *W = N for safety.* One slow or dead replica then blocks every write.
- *Treating R + W > N as linearisability.* It prevents stale reads in the simple case, not every anomaly.
- *Measuring lag only on average.* The tail of replication lag (p99) decides how many users see stale data.

### 7.7 The lab: Measure stale reads, quorums and gossip

*Goal.* Simulate three replicas receiving a stream of writes with random replication delays, and measure the stale-read rate and write latency for six (R, W) settings. Then measure how many gossip rounds it takes to reach every node.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch07_consistency/consistency_lab.py` in the companion repository. Version k is written at time k × 10 ms and reaches each replica after its own random delay (exponential, mean 50 ms). A replica always keeps the highest version it has received. A write is acknowledged when W replicas have it. A read at a random time picks R replicas at random and returns the newest version among them. It is stale if that version is older than the newest acknowledged write.

The heart of the measurement:

```python
for _ in range(n_reads):
    t = rng.uniform(1.0, horizon)
    j = bisect.bisect_right(ack_times, t)
    latest_acked = ack_best[j - 1] if j else -1
    chosen = rng.sample(range(N), r)
    got = max(version_at(replicas[i], t) for i in chosen)
    stale += got < latest_acked
```

And the gossip simulation:

```python
def gossip_rounds(n, seed):
    rng = random.Random(seed)
    informed = {0}
    rounds = 0
    while len(informed) < n:
        rounds += 1
        for _ in range(len(informed)):
            informed.add(rng.randrange(n))
    return rounds
```

*Steps.*

1. Run `python -m labs.ch07_consistency.consistency_lab`.
2. Check that every row with R + W > N shows 0.00% stale reads.
3. Compare (W = 2, R = 1) with (W = 1, R = 2): both touch more than one replica, so why does one leave fewer stale reads than the other?
4. Compare the write medians with the expected means in 7.4. Why are medians a little lower than means?
5. Make replication four times slower: add `--mean-lag-ms 200`. Which rows change, and which stay at zero?
6. In Part B, check how close the gossip rounds are to log₂ N + ln N.

*Results to expect.* Table 7.2 and Table 7.3 give the results.

**Table 7.2.** Lab results: stale reads and write latency by R and W

| R | W | R + W > N | Stale reads | Write latency p50 (ms) |
| --- | --- | --- | --- | --- |
| 1 | 1 | No | 55.41% | 11.9 |
| 1 | 2 | No | 18.05% | 34.4 |
| 2 | 1 | No | 23.63% | 11.9 |
| 2 | 2 | Yes | 0.00% | 34.4 |
| 1 | 3 | Yes | 0.00% | 79.8 |
| 3 | 1 | Yes | 0.00% | 11.9 |

**Table 7.3.** Lab results: gossip rounds against cluster size

| Nodes | Gossip rounds (mean of 20) | log₂ N + ln N |
| --- | --- | --- |
| 10 | 6.5 | 5.6 |
| 100 | 12.8 | 11.2 |
| 1,000 | 18.0 | 16.9 |
| 10,000 | 23.1 | 22.5 |

With writes every 10 ms and 50 ms of lag, reading one replica after a one-replica write is stale more than half the time. No overlapping setting returned a stale read; they differ only in who pays the latency. The gossip rounds track the formula closely and grow by only about five or six rounds for each tenfold increase in cluster size.

Figure 7.2 plots the stale-read rates: each bar is the share of reads that returned an old version (%). Figure 7.3 plots the gossip rounds: the number of nodes runs across, ten times more at each step, and the mean number of rounds runs up. The rings at the top of Figure 7.3 follow one run with 10 nodes: a filled dot is a node that knows the update.

![Six rows, one for each setting. Each row shows three replicas with w on those written and r on those read, placed as far apart as they can be, then a bar for the share of reads that were stale. R = 1 and W = 1 gives 55.41 percent, R = 1 and W = 2 gives 18.05 percent, R = 2 and W = 1 gives 23.63 percent, R = 2 and W = 2 gives 0.00 percent, R = 1 and W = 3 gives 0.00 percent, R = 3 and W = 1 gives 0.00 percent. In the first three rows no replica carries both letters; in the last three, where R + W is more than 3, one always does.](../figures/part1/figure_7_2.svg)

**Figure 7.2.** Stale reads for six settings of R and W with three replicas. The tiles show the worst case; each read in the lab picks its replicas at random. Source: lab ch07_consistency, `python -m labs.ch07_consistency.consistency_lab`.

![A strip shows one lab run with 10 nodes. The nodes stand in a ring, and the ones that know the update are filled: 1, 2, 2, 4, 5, 9, 10 of 10 after rounds 0 to 6. Below it, a line chart of the mean rounds to reach every node over 20 runs: 6.5 for 10 nodes, 12.8 for 100 nodes, 18.0 for 1,000 nodes, 23.1 for 10,000 nodes. A dashed line for log2 N plus ln N runs just below. Each tenfold increase in nodes adds about five or six rounds.](../figures/part1/figure_7_3.svg)

**Figure 7.3.** Gossip rounds against cluster size on a log axis. Ten times as many nodes adds only about five or six rounds. Source: lab ch07_consistency, `python -m labs.ch07_consistency.consistency_lab`.

*When your result differs.* Delays are seeded, so a rerun gives the same table. Stale-read percentages vary with the delay you set, but the three overlapping rows must stay at 0.00% and the others must stay above zero. Gossip rounds for 10,000 nodes should be 21 to 26.

*Limits of the lab.* It simulates replicas as objects in one process with random delays. It cannot show real network loss, clock drift or a replica that crashes while it holds the newest value.

*Check your work.*

- [ ] All three overlapping rows show 0.00% stale reads.
- [ ] I can explain why W = 3 has a much higher write latency than W = 2.
- [ ] In step 5, the overlapping rows stayed at zero stale reads while their write latency roughly quadrupled, and I can explain why one non-overlapping row (R = 1, W = 2) got slightly better rather than worse.
- [ ] My gossip rounds for 10,000 nodes are between 21 and 26.

### 7.8 Exercises: Recall the rules, size a quorum, extend the lab

The answers are under Chapter 7 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. With N = 5, list every (R, W) pair with R + W > N and W ≤ 3.
2. What is the difference between read-your-writes and linearisability?
3. Why does gossip slow down at the end, when almost every node is informed?

*Apply*

4. A price store has N = 5 replicas. Reads of a trader's own prices must be fresh, and writes must still succeed when one replica is down. Choose W and R, and say how many replicas each write and read waits for.

*Extend the lab*

5. Add read repair: when a quorum read sees an older version on one replica, write the newest version back to it. Measure how this changes staleness for later R = 1 reads.
6. Implement read-your-writes for R = 1: a client remembers the version it last wrote and retries the read on another replica if it gets an older one. Measure the extra read latency.
7. Implement push-pull gossip (informed nodes push, uninformed nodes also ask a random node). Compare the rounds needed with push only.

*Diagnose*

8. A team runs N = 5 replicas with W = 2 and R = 2 and says: "Every read is a quorum read, so a trader always sees the newest price." Find the error and show a case where the read is stale.

*Interview question*

9. "A market-price app shows how many traders viewed each price, and lets each trader choose who may see her phone number. Both are stored in a replicated store with N = 3. What R and W would you choose for each, and why?"

*Write your own*

10. Suppose three branches of a shop, clinic or church each keep a copy of the same list. Take two facts on it, one harmless when stale and one dangerous. Choose W and R for each, check R + W against N, and say which work with one branch closed.

### 7.9 Design record: A consistency decision record for the market-price app

The price app uses two settings on one store. The view counter may be wrong and the phone-number permission may not, so Table 7.4, a **decision record** (template in Appendix A), accepts 55.41% stale reads for the first and pays a 34.4 ms median write to have none for the second.

**Table 7.4.** Consistency decision record for the market-price app

| Data | Setting | Reason | Revisit when |
| --- | --- | --- | --- |
| A trader's price update | N = 3, W = 2, R = 2 | R + W > N, so every read meets the latest write (from the lab: 0.00% stale) | Write latency passes the target (from the lab: 34.4 ms median) |
| View counts | W = 1, R = 1 | A count a few hundred milliseconds old harms nobody (assumption); from the lab, 55.41% of such reads are stale | Counts start to drive billing |
| Who may see a phone number | W = 2, R = 2 | A stale read could show a number to a blocked person | Never relax this |
| Reload after saving | Read from the leader for 5 seconds after a write (assumption) | Gives read-your-writes without a quorum read | Measured p99 replication lag passes 5 seconds |
| Quorum scope | Inside one region | A cross-region round trip adds 50 to 150 ms (assumption) | Traders in a second region need fresh reads |

Rerun the lab with your own replication lag before you copy a setting. Then ask, for each kind of data, who is harmed by an old value and for how long.

### 7.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Cassandra lets each request choose its consistency level (ONE, QUORUM or ALL), and DynamoDB reads are eventually consistent unless you ask for a strongly consistent read. Replication lag grows after a restart, during a repair and under heavy writes. The rule in Table 7.4 that reads from the leader for 5 seconds after a save fails as soon as lag passes 5 seconds, so set an alarm on the p99.

*Review checklist.*

- Does every table or query name the consistency it needs?
- Is R + W > N true for every read that must be fresh?
- Can a write still succeed with one replica down (W below N)?
- Is read-your-writes handled for a user's own edits?
- Is replication lag measured at p99 and not only on average?
- Do quorums stay inside one region?

*Failure stories.* The Dynamo paper describes sloppy quorums and hinted handoff: during failures, writes go to stand-in nodes so that they stay available, which means R + W > N no longer guarantees a fresh read. The sources in this section were cited from memory of the named documents and were not reopened for this edition (December 2026).

*Further reading.* Giuseppe DeCandia et al., "Dynamo: Amazon's highly available key-value store", SOSP, 2007. Werner Vogels, "Eventually consistent", *Communications of the ACM*, 2009. Martin Kleppmann, *Designing Data-Intensive Applications*, O'Reilly, 2017, Chapters 5 and 9.

### 7.11 Summary: Choose R and W for each kind of data, and measure the lag

- Eventual consistency promises convergence, not freshness; replication lag causes stale reads.
- Session guarantees such as read-your-writes fix most user-facing staleness cheaply.
- With N replicas, R + W > N makes every read overlap every acknowledged write.
- Quorums move latency between reads and writes; W = N makes one slow replica block all writes.
- Gossip reaches N nodes in about log₂ N + ln N rounds without any coordinator.

Further reading: Giuseppe DeCandia et al., "Dynamo: Amazon's highly available key-value store", SOSP, 2007. Werner Vogels, "Eventually consistent", *Communications of the ACM*, 2009. Alan Demers et al., "Epidemic algorithms for replicated database maintenance", PODC, 1987.

## Chapter 8: Distributed tracing

*Needs: Chapter 2 (latency is service time plus waiting). You will meet: trace, span, context propagation, waterfall, total time, self time, critical path, sampling, head-based sampling, tail-based sampling. Time: about 1.5 hours to read, 1 hour for the lab.*

![Five people stand along an office corridor and pass one small parcel from hand to hand. The third holds it now. Each person looks only at their own hands, and nobody looks along the line.](../figures/illustrations/out/8.svg)

**Opening picture.** Each of the five says their own part was quick. Nobody is watching the parcel all the way from the first hand to the last.

### 8.1 The problem: Every team's dashboard is green and the purchase still takes 412 ms

Buying a prepaid electricity token with mobile money takes 412 ms, and the target is 250 ms. Five teams own the five services a purchase touches: login, the meter lookup, the tariff, payment and fraud checks. Each team's dashboard shows its own service as fast. Each team suspects another.

Logs do not settle it: each service logs its own work, with its own clock, and nothing ties one request's log lines together across services. Distributed tracing does. It records the path of one request through every service, with timings. Where did the 412 ms go, and which piece is worth fixing first?

### 8.2 Learning goals: Read a trace, find the critical path and choose a sampling rule

By the end of this chapter you will be able to:

- explain traces, spans, parent-child links and context propagation;
- read a trace waterfall and tell sequential work from parallel work;
- find the critical path of a request and the span that dominates it;
- compute a span's self time and explain why total time misleads;
- compare head-based and tail-based sampling and choose between them.

### 8.3 Core ideas: Spans joined by context show where the time went, and the critical path sets the latency

*Traces and spans.* A **trace** is the record of one request. It is made of **spans**: one span per unit of work (a Hypertext Transfer Protocol (HTTP) handler, a database query, a call to another service), each with a name, a start time, an end time and a parent. The spans form a tree whose root is the first service the request reached.

**Context propagation** carries the trace through every call. When service A calls service B, it passes the trace id and its own span id in a header. The W3C standard header is `traceparent`. B creates its spans as children of A's span. If any service in the chain drops the header, the trace breaks into pieces. OpenTelemetry is the common open-source toolkit that does this for most languages and frameworks.

Drawing each span as a bar on a shared time axis, indented under its parent, gives a **waterfall**. Bars that overlap ran in parallel; bars that follow each other ran in sequence.

A span's **total time** includes its children. Its **self time** is the part not covered by any child: the work the span did itself, or time it spent waiting on something that was not traced. A gateway span with a total of 412 ms may have a self time of only 15 ms.

**Critical path.** A parent finishes only after the children it waits for. To find them, walk back from the parent's end: take the child that finished last, then the child that finished last *before that one started*, and so on. Children that overlap a chosen child ran alongside it and are skipped. Repeat inside every chosen child. The spans you collect are the **critical path**: the spans that set the request's latency. Speeding up a span *off* the critical path does not make the request faster; speeding up one *on* it does, until a span beside it becomes the longer of the two. The rule assumes each parent waits on its children; a parent's own work between and after them shows up as its self time.

Tracing every request is expensive at scale: storage, network and CPU. Systems keep only some traces, which is called **sampling**.

- **Head-based sampling** decides at the first span, before anything is known about the request: "keep 1% of traces". It is cheap and simple, and it throws away most of the rare, interesting traces: errors and slow requests.
- **Tail-based sampling** holds each trace for a set waiting time, then decides: keep every error, every trace slower than a threshold, and a small random share of the rest. It keeps what you need for debugging but needs a collector that holds whole traces in memory for that time.

A worked case. A mobile-money platform settles 2,000,000 payments a day and 0.05% of them take over 30 seconds, which is 1,000 slow settlements. A 1% head sample keeps about 10 of the 1,000, chosen by chance, so the one settlement a customer is complaining about has a 1% chance of being on file. A tail rule that keeps every trace over 30 seconds keeps all 1,000. The price is memory: the collector must wait longer than the slowest trace it has to judge, so here it holds every trace, fast or slow, for more than 30 seconds.

Figure 8.1 shows which of the purchase's ten spans the customer waited for; the table in 8.4 leaves out the three lookups inside the meter and tariff spans. The meter lookup, the tariff quote and the payment ran one after another. Inside the payment, the fraud score ran first and the mobile-money debit second. Auth ran alongside the meter lookup and finished before it, so the request did not wait for auth.

![A tree of 10 spans, read from left to right, each with its time. The gateway, 412 ms, calls auth.verify_token, 18 ms; meter.lookup, 54 ms, which calls redis GET meter:42, 3 ms and postgres SELECT meter, 45 ms; tariff.quote, 58 ms, which calls subsidy.lookup, 46 ms; payment.collect, 284 ms, which calls fraud.score, 36 ms and mobile_money.debit, 238 ms. Blue spans with heavy arrows are on the critical path. Only auth.verify_token is white: it ran alongside meter.lookup and finished first.](../figures/part1/figure_8_1.svg)

**Figure 8.1.** Token-purchase trace as a tree with the critical path highlighted. Only the check of the token is white, because it ran beside a slower call and delayed nothing. Source: lab ch08_distributed_tracing, `python -m labs.ch08_distributed_tracing.tracing_lab`.

*Takeaway.* Speed up only the spans on the critical path, found by self time, and sample so that errors and slow traces are the ones you keep.

### 8.4 Worked example: The mobile-money debit holds 58% of a 412 ms purchase

Find the critical path of the token purchase from the times in Table 8.1:

1. *Start at the end.* The gateway span ends at 412 ms.
2. *Walk back.* At each level take the child that finished last, then the one that finished last before that child started, and so on.
3. *Skip overlaps.* A child that ran in parallel with a longer one is off the path.
4. *Add self time.* Time not covered by children belongs to the parent.

**Table 8.1.** Spans of the token-purchase trace with start, end and parent

| Span | Start (ms) | End (ms) | Total (ms) | Parent |
| --- | --- | --- | --- | --- |
| gateway POST /tokens | 0 | 412 | 412 | none |
| auth.verify\_token | 3 | 21 | 18 | gateway |
| meter.lookup | 4 | 58 | 54 | gateway |
| tariff.quote | 60 | 118 | 58 | gateway |
| payment.collect | 121 | 405 | 284 | gateway |
| fraud.score | 124 | 160 | 36 | payment |
| mobile\_money.debit | 163 | 401 | 238 | payment |

Auth and the meter lookup ran in parallel (they overlap). The tariff quote waited for both; payment waited for the tariff. Walk back from the gateway's end: payment finished last; the tariff quote finished before payment started; the meter lookup finished before the tariff started; auth is skipped, because it overlapped the meter lookup. Inside payment, the mobile-money debit finished last and the fraud score finished before it started. So the critical path is the meter lookup, then the tariff, then payment (fraud score, then mobile-money debit), with auth the only span off it. The debit's self time is 238 ms, 58% of the request. Making auth twice as fast would save nothing: it ran alongside the meter lookup, which took longer.

*Try it with.* Suppose fraud.score ran from 124 to 220 ms. Would it join the critical path? Why?

### 8.5 Trade-offs: Sampling saves storage and can throw away the traces you need

- *Sampling rate vs cost.* At 10,000 requests a second with 20 spans each, tracing everything means 200,000 spans a second to store. In the lab, tail sampling stored 2.3% of the traces and kept every error. It saves storage only: all the spans still travel to the collector before it decides. A head sample is enough when you want typical timings and not every error.
- *Tail sampling needs whole traces in one place.* All spans of a trace must reach the same collector, which needs routing by trace id and enough memory to buffer recent traces.
- *Instrumentation depth.* Auto-instrumentation covers HTTP, gRPC and database clients. Add manual spans when a business step ("apply promotions") would otherwise show up as unexplained self time.
- *Traces, metrics and logs work together.* Metrics tell you *that* p99 rose; traces tell you *where*; logs tell you *why*. Link them by trace id.

### 8.6 Common mistakes: Four ways to read a trace wrongly

- *Optimising the biggest span instead of the critical path.* A big span that runs in parallel with a bigger one is free.
- *Reading total time as self time.* The gateway is not slow because its span is 412 ms long.
- *Dropping context at an async boundary.* Messages on a queue (Chapter 9) need the trace context in their headers, or the trace stops at the producer.
- *Head sampling at 1% and expecting to debug rare errors.* At 0.5% errors and 1% sampling, you keep one error trace in about every 20,000 requests.

### 8.7 The lab: Build a waterfall, find the bottleneck, compare sampling

*Goal.* Build a trace from spans, draw it as a text waterfall, compute self times and the critical path, then sample 10,000 synthetic traces three ways and count the errors and slow requests each keeps.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch08_distributed_tracing/tracing_lab.py` in the companion repository.

Self time merges the children's intervals (they may overlap) and subtracts the covered time:

```python
def self_time(self):
    intervals = sorted((c.start, c.end) for c in self.children)
    covered, cur_s, cur_e = 0.0, None, None
    for s, e in intervals:
        if cur_e is None or s > cur_e:
            if cur_e is not None:
                covered += cur_e - cur_s
            cur_s, cur_e = s, e
        else:
            cur_e = max(cur_e, e)
    if cur_e is not None:
        covered += cur_e - cur_s
    return self.duration - covered
```

The critical path walks back from each span's end, as described in 8.3:

```python
def critical_path(span):
    chosen, cursor = [], span.end
    for c in sorted(span.children, key=lambda c: c.end, reverse=True):
        if c.end <= cursor:
            chosen.append(c)
            cursor = c.start
    path = [span]
    for c in reversed(chosen):
        path += critical_path(c)
    return path
```

The two samplers. Head-based decides before the outcome is known; tail-based decides after:

```python
def head_sample(traces, rate, seed=9):
    rng = random.Random(seed)
    return [t for t in traces if rng.random() < rate]

def tail_sample(traces, slow_ms, base_rate, seed=9):
    rng = random.Random(seed)
    return [t for t in traces
            if t["error"] or t["latency"] > slow_ms or rng.random() < base_rate]
```

*Steps.*

1. Run `python -m labs.ch08_distributed_tracing.tracing_lab`.
2. In the waterfall, identify which spans ran in parallel and which in sequence.
3. Check the critical path and self times against the worked example.
4. On paper, move `mobile_money.debit` so that it ends at 300 ms and `payment.collect` at 304 ms. Is the debit still the bottleneck? What is the new request latency?
5. Suppose `meter.lookup` ran from 20 to 100 ms instead. What happens to the tariff quote's start time in a real system, and how much longer would the whole request take?
6. In Part C, find the head-based rate that keeps at least 50 of the 57 errors: try `--head-rate 0.5`, then higher. How many traces does it keep in total, compared with tail sampling?

*Results to expect.* Figure 8.2 draws the waterfall: time in milliseconds runs across, and each bar is one span. It shows auth and the meter lookup overlapping at the start, then the tariff quote, then payment, which covers most of the request. Table 8.2 lists the critical path.

![Ten spans as bars on one time axis from 0 to 412 ms, each indented under its parent. auth.verify_token, off the critical path, and meter.lookup overlap at the start; tariff.quote follows, then payment.collect. Inside payment, fraud.score runs first and then mobile_money.debit, hatched, takes 238 ms, 58% of the request and the most self time of any span. Start and end of each, in ms: gateway POST /tokens 0 to 412; auth.verify_token 3 to 21; meter.lookup 4 to 58; redis GET meter:42 6 to 9; postgres SELECT meter 10 to 55; tariff.quote 60 to 118; subsidy.lookup 64 to 110; payment.collect 121 to 405; fraud.score 124 to 160; mobile_money.debit 163 to 401.](../figures/part1/figure_8_2.svg)

**Figure 8.2.** Waterfall of the token-purchase trace. The hatched bar, the mobile-money debit, takes 58% of the request, so it is the first place to look for time. Source: lab ch08_distributed_tracing, `python -m labs.ch08_distributed_tracing.tracing_lab`.

**Table 8.2.** Lab results: critical path with total and self time

| Span on the critical path | Total (ms) | Self (ms) |
| --- | --- | --- |
| gateway POST /tokens | 412 | 15 |
| meter.lookup | 54 | 6 |
| redis GET meter:42 | 3 | 3 |
| postgres SELECT meter | 45 | 45 |
| tariff.quote | 58 | 12 |
| subsidy.lookup | 46 | 46 |
| payment.collect | 284 | 10 |
| fraud.score | 36 | 36 |
| mobile\_money.debit | 238 | 238 |

The self times add up to 411 ms; the remaining 1 ms is the moment when auth had started and the meter lookup had not.

Bottleneck: mobile\_money.debit, 238 of 412 ms (58%).

There are 10,000 traces, 57 of them errors; 99 are slower than the p99 of 538 ms. Table 8.3 shows what each strategy keeps.

**Table 8.3.** Lab results: traces, errors and slow requests kept by sampling strategy

| Sampling strategy | Traces kept | Errors kept (of 57) | Slow kept (of 99) |
| --- | --- | --- | --- |
| Head-based 1% | 119 | 0 | 2 |
| Head-based 10% | 1,080 | 2 | 8 |
| Tail: errors + slow + 1% | 232 | 57 | 99 |

The 1% head sample kept 119 traces and not one error. The 10% sample had bad luck: it should keep about 6 of the 57 errors on average, and with this seed it kept 2. Tail sampling stored only twice as many traces and kept every error and every slow request. Figure 8.3 plots the same counts, one row for each strategy: each square is one error or one slow request, filled if its trace was kept.

![Three rows, one for each strategy. One square stands for each of the 57 errors and each of the 99 slow requests among 10,000 traces, and is filled if the strategy kept it. Head-based 1% stores 119 traces and keeps 0 of 57 errors and 2 of 99 slow requests. Head-based 10% stores 1,080 traces and keeps 2 of 57 errors and 8 of 99 slow requests. Tail-based stores 232 traces and keeps 57 of 57 errors and 99 of 99 slow requests.](../figures/part1/figure_8_3.svg)

**Figure 8.3.** Errors and slow requests kept by sampling strategy. A filled square is a trace that was kept: the tail-based row is full, and the 1% head-based row is almost empty. Source: lab ch08_distributed_tracing, `python -m labs.ch08_distributed_tracing.tracing_lab`.

*When your result differs.* The trace is built from fixed timings, so the critical path and the sampling counts must match exactly (119, 1,080 and 232 traces kept). A different count means the sampler or the seed was changed.

*Limits of the lab.* It builds spans in one process with no real clocks to disagree. Real services have clock skew, lost spans and traces that arrive in pieces.

*Check your work.*

- [ ] My critical path has nine spans and leaves out only auth.verify\_token.
- [ ] I can explain why the gateway's self time is 15 ms (the gaps between its children).
- [ ] In step 4, I found the new latency and whether the bottleneck moved.
- [ ] I can explain why head sampling misses errors even at 10%.

### 8.8 Exercises: Recall the terms, compute a critical path, extend the lab

The answers are under Chapter 8 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What does a service need to pass to the next service so that its spans join the same trace?
2. A span has a total of 300 ms and two children of 100 ms each that ran in parallel. What is its self time?
3. Name one cost of tail-based sampling that head-based sampling does not have.

*Apply*

4. A span `checkout` runs from 0 to 500 ms. Its children are A (10 to 210 ms), B (10 to 110 ms) and C (220 to 480 ms). Find the critical path and the self time of `checkout`. Would making B twice as fast shorten the request?

*Extend the lab*

5. Write a function that, given a trace, prints the top three spans by self time on the critical path. Test it on a trace where the slowest span is *not* on the critical path.
6. Generate traces as JSON in the OpenTelemetry format (trace id, span id, parent span id, start and end in nanoseconds) and rebuild the tree from a flat list of spans.
7. Add a "slow-endpoint" rule to tail sampling: keep 100% of traces for an endpoint whose p99 exceeds its service level objective (SLO). Measure how many extra traces it keeps.

*Diagnose*

8. A team keeps 1% of traces, chosen at random when each request starts, and says: "We will always have the trace of any slow request we need to study." Find the error. Of 1,000 slow requests, how many traces do you expect to have?

*Interview question*

9. "Our p99 token-purchase latency doubled after a release, but no service's own p99 changed much. How would you find the cause using traces?"

*Write your own*

10. Trace one visit, order or parcel through a place you know. Record the start and end minute of at least five steps, two of which overlap. Draw the waterfall, mark the critical path, compute the self time of the whole visit and name the step you would shorten first.

### 8.9 Design record: A tracing decision record for the token-purchase service

The team pays for a collector that buffers whole traces. The **decision record** in Table 8.4 (template in Appendix A) shows what the money buys: 57 of 57 errors kept, against none from a 1% head sample.

**Table 8.4.** Tracing decision record for the token-purchase service

| Decision | Choice | Reason | Revisit when |
| --- | --- | --- | --- |
| Context header | `traceparent` on every call and every queue message | A dropped header breaks the trace | A service cannot forward headers |
| Spans | Auto-instrumentation plus manual spans for the tariff and the subsidy | Untraced work shows only as self time | Unexplained self time passes 10% (assumption) |
| Sampling | Tail-based: every error, every trace over the p99 (538 ms), 1% of the rest | From the lab, it kept all 57 errors in 232 traces; a 1% head sample kept none | The collector runs out of memory |
| Collector routing | By trace id | A tail sampler needs the whole trace in one place | The trace rate outgrows one collector |
| First look at a slow trace | Self time along the critical path | From the lab, the debit holds 238 of 412 ms | The debit is fixed and the next span leads |

The slow threshold and the manual spans will differ in your system. Take the threshold from your own p99, and add a manual span wherever a trace shows self time that nobody can explain.

### 8.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* The W3C Trace Context recommendation defines the `traceparent` header, and OpenTelemetry carries it through most languages. A tail sampler in the OpenTelemetry Collector holds spans in memory for a set waiting time and then decides, so all spans of one trace must reach the same collector instance. Dapper, Google's tracer, kept its cost low by sampling a small share of requests.

*Review checklist.*

- Does every service forward `traceparent`, including through queues?
- Are the business steps spans, not only the HTTP and database calls?
- Does the sampler keep every error and every slow trace?
- Is trace routing by trace id when tail sampling is on?
- Can you jump from a trace to its logs by trace id?
- Do you read self time on the critical path before you optimise?

*Failure stories.* No outside incident is cited for this chapter; the failure shown, a 1% head sample that kept none of 57 errors, comes from the lab. The sources in this section were cited from memory of the named documents and were not reopened for this edition (December 2026).

*Further reading.* Benjamin Sigelman et al., "Dapper, a large-scale distributed systems tracing infrastructure", Google technical report, 2010. The W3C Trace Context recommendation. The OpenTelemetry documentation on sampling.

### 8.11 Summary: Read the critical path by self time and keep the traces that matter

- A trace is a tree of spans joined by context passed between services.
- Self time, not total time, shows where work happens.
- The critical path, found by walking back from the end through the children each span waited for, is what sets latency.
- Head-based sampling is cheap and misses rare events; tail-based sampling keeps errors and slow traces.
- Link traces with metrics and logs by trace id.

Further reading: Benjamin Sigelman et al., "Dapper, a large-scale distributed systems tracing infrastructure", Google technical report, 2010. The W3C Trace Context recommendation. The OpenTelemetry documentation on sampling.

## Chapter 9: Synchronous vs asynchronous communication

*Needs: Chapter 2 (waiting grows sharply as load nears capacity). You will meet: synchronous communication, asynchronous communication, message queue. Time: about 1.5 hours to read, 1 hour for the lab.*

![At a bus stop table a worried clerk holds a telephone handset to one ear and keeps a paper ticket back in the other hand. A traveller reaches out for the ticket, more travellers wait behind, and a bus stands ready.](../figures/illustrations/out/9.svg)

**Opening picture.** The seat is free and the bus is waiting. Yet no ticket changes hands until the silent telephone at her ear answers.

### 9.1 The problem: A five-minute SMS outage failed 600 bookings that did not need the SMS yet

A bus company's booking service calls a short message service (SMS) provider to send the ticket before it tells the passenger "booked". One evening the SMS provider goes down for five minutes. For those five minutes, every booking fails. The company loses 600 bookings because a ticket message could not be sent at that moment.

The booking did not need the SMS to go out *now*. It needed the SMS to go out *eventually*. Which steps must finish before the passenger sees "booked" (synchronous), and which can wait (asynchronous)?

### 9.2 Learning goals: Compute the cost of waiting on a dependency and size a queue for an outage

By the end of this chapter you will be able to:

- explain temporal coupling and how synchronous calls multiply failure;
- compute the availability of a chain of synchronous dependencies;
- explain how a queue decouples a producer from a consumer in time;
- size a queue for an outage and compute how long it takes to drain;
- decide which steps of a workflow should be synchronous and which asynchronous.

### 9.3 Core ideas: Synchronous calls multiply failure, and a queue trades failure for delay

In **synchronous communication**, the caller sends a request and waits for the response before continuing (Hypertext Transfer Protocol (HTTP), gRPC). It is simple, gives an immediate answer, and couples the caller to the callee in time: if the callee is slow, the caller is slow; if the callee is down, the caller fails.

*Availability multiplies.* If a request needs services A, B and C to all succeed, synchronously, its availability is the product of theirs:

```latex
A_{\text{request}} = A_1 \times A_2 \times \dots \times A_n
```

Three services at 99.9% each give 99.7%: three times the downtime of any one. Ten give 99.0%, about 7 hours a month.

In **asynchronous communication**, the caller hands a message to an intermediary, usually a **message queue** (Chapter 26) or a log (Chapter 34), and continues at once. A consumer processes the message later. The producer needs only the queue to be up, not the consumer.

*What a queue buys.*

- *Outage absorption.* Messages wait while the consumer is down and are processed when it recovers.
- *Load levelling.* A burst of 1,000 messages does not hit the consumer at once; it drains at the consumer's pace.
- *Independent scaling.* Add consumers to drain faster, without touching the producer.

*What a queue costs.*

- *No immediate answer.* The passenger is told "booked, your ticket is on its way", not "ticket delivered".
- *Delivery semantics.* Most queues deliver *at least once*: after a consumer crash, a message may be delivered again. Consumers must be idempotent (Chapter 6).
- *A new thing to run and watch.* The queue's depth and the age of its oldest message become key metrics.

*Sizing and draining.* During an outage of length T with arrivals at rate λ, the backlog grows to λT. After recovery, a consumer with capacity μ drains it while new messages keep arriving, so:

```latex
t_{\text{drain}} = \frac{\lambda T}{\mu - \lambda}
```

If μ is barely above λ, draining takes a very long time: the same 1/(1 − ρ) effect as Chapter 2. A bounded queue that fills up must either block the producer (back-pressure) or drop messages.

Look for who meets the failure in Figure 9.1. The provider is down for 300 seconds while 2 bookings arrive each second. With a direct call, 600 passengers see an error. With a queue, 600 messages wait and only the worker sees one.

![Two rows during the same outage. Top, direct call: the passenger's request reaches the booking service, which calls the SMS provider; the call fails, so the passenger is told the booking failed. 600 bookings fail. Bottom, with a queue: the booking service puts the SMS in a queue and at once tells the passenger it is booked. An SMS worker takes from the queue, and only its call to the provider fails. No booking fails, and up to 600 SMS wait until the provider is back.](../figures/part1/figure_9_1.svg)

**Figure 9.1.** A queue keeps bookings succeeding while the SMS provider is down. In the top row the passenger meets the failure; in the bottom row only the worker does. Source: sections 9.3 and 9.4.

When the work is too slow to finish inside the request, answer `202 Accepted` at once, with a job id and a status link, and let the client ask again or receive a callback. A mobile-money payment shows why. The customer taps pay, the operator takes 40 seconds, and the customer gives up after 15 seconds. The callback then arrives for a request nobody is waiting on. The server must keep the job by its id, so a late callback still marks the fee as paid, and the status link tells a returning customer the truth. `202` means "received", not "done".

*Takeaway.* Keep synchronous only what the user waits for, and put a queue, sized for the longest outage you accept, between everything else.

### 9.4 Worked example: A queue turns 600 lost bookings into 600 late tickets

Bookings arrive at λ = 2 per second. The SMS provider sends up to μ = 5 per second and is down for T = 300 s.

1. *Synchronous.* Every booking in the outage fails: 2 × 300 = 600.
2. *Asynchronous.* Bookings succeed and 600 SMS messages wait in the queue.
3. *Drain.* After recovery the queue empties at μ − λ = 3 per second, so 600 / 3 = 200 s.

Table 9.1 adds the figure the passenger notices, the age of the oldest ticket.

**Table 9.1.** Synchronous and asynchronous design during a 5-minute outage

|  | Synchronous | Asynchronous (queue) |
| --- | --- | --- |
| Bookings failed during the outage | 2 × 300 = 600 | 0 |
| Backlog at the end of the outage | none | 2 × 300 = 600 SMS tickets |
| Time to drain after recovery | none | 600 / (5 − 2) = 200 s |
| Oldest ticket's delay | n/a | about 300 s |

The asynchronous design turns 600 lost bookings into 600 late tickets. If the SMS provider could send only 2.5 per second, the drain would take 600 / 0.5 = 1,200 s: twenty minutes of late tickets after a five-minute outage.

*Try it with.* The outage lasts 600 s. How big is the backlog, and how long does it take to drain?

### 9.5 Trade-offs: Keep synchronous only what the passenger waits for

- *Keep synchronous what the passenger is waiting for.* The fare must be collected before "booked". Call synchronously only when the caller cannot go on without the answer. The SMS ticket, the analytics event and the conductor's manifest update can all be asynchronous.
- *Bound every queue, deliberately.* An unbounded queue hides problems until memory runs out. Choose the bound from the longest outage you want to absorb. Drop messages when a lost one costs less than a refused booking; otherwise refuse new work.
- *Watch age, not only depth.* A queue of 600 is fine if it drains in minutes, and alarming if it is growing.
- *Timeouts make synchronous calls safer.* If you must call synchronously, set a timeout shorter than the caller's own deadline and decide what to do on timeout. Chapter 11 adds retries and circuit breakers.

### 9.6 Common mistakes: Four ways a queue still lets you down

- *Calling non-essential services synchronously.* Every synchronous dependency lowers your availability.
- *Assuming exactly-once delivery.* Duplicate tickets follow when consumers are not idempotent.
- *Ignoring the drain.* A queue that absorbs an outage but drains at a rate barely above arrivals leaves users waiting long after the incident is over.
- *Writing to the database and the queue separately.* A crash between the two loses the message or sends one for a booking that does not exist. The outbox pattern (Chapter 44) fixes this.

### 9.7 The lab: Survive a 5-minute outage with a queue

*Goal.* Simulate 15 minutes of bookings with a 5-minute SMS-provider outage, first with a synchronous call, then with an unbounded queue, then with a queue that holds only 300 messages. Compare failures, backlog, delay and recovery time.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch09_sync_vs_async/outage_lab.py` in the companion repository. Time moves in 1-second steps. Each second, 2 bookings arrive; when the SMS provider is up, it sends up to 5 messages.

The synchronous booking handler fails the booking when the SMS call fails:

```python
def synchronous():
    made = failed = 0
    for t in range(DURATION):
        for _ in range(BOOKING_RATE):
            if sms_up(t):
                made += 1
            else:
                failed += 1                      # the passenger sees an error page
    return {"bookings_made": made, "bookings_failed": failed}
```

The asynchronous handler always makes the booking and queues the SMS; a worker drains the queue when it can:

```python
for t in range(DURATION):
    for _ in range(BOOKING_RATE):
        made += 1                          # the booking always succeeds
        if queue_capacity is not None and len(q) >= queue_capacity:
            dropped += 1                     # queue full: this SMS is lost
        else:
            q.append(t)
    if sms_up(t):
        for _ in range(min(SMS_CAPACITY, len(q))):
            max_delay = max(max_delay, t - q.popleft())
            sent += 1
```

*Steps.*

1. Run `python -m labs.ch09_sync_vs_async.outage_lab`.
2. Check the synchronous failures and the queue's peak depth against the worked example.
3. Check the measured drain time against the formula in 9.3.
4. Make the SMS provider slower: add `--sms-capacity 3 --duration 1200` (the run must be long enough to see the drain). Predict the drain time first.
5. For the bounded queue, predict the result of back-pressure instead of dropping: when the queue is full, the booking fails. Which is better for this bus company, a lost SMS or a failed booking?
6. Predict how much faster the recovery would be with a second SMS worker (double the capacity) running only while the queue holds more than 100 messages.

*Results to expect.* Table 9.2 gives the results.

**Table 9.2.** Lab results: synchronous, unbounded queue and bounded queue

|  | Synchronous | Queue, unbounded | Queue, capacity 300 |
| --- | --- | --- | --- |
| Bookings made | 1,200 | 1,800 | 1,800 |
| Bookings failed | 600 | 0 | 0 |
| SMS sent | n/a | 1,800 | 1,498 |
| SMS dropped | n/a | 0 | 302 |
| Peak queue depth | n/a | 600 | 300 |
| Worst SMS delay | n/a | 300 s | 300 s |
| Back to normal after the outage | immediately | 199 s | 98 s |

The synchronous design lost 600 of the 1,800 bookings, a third. The unbounded queue lost nothing and recovered in 199 s, matching 600 / (5 − 2) = 200 s. The 300-message queue recovered faster because it had less to drain, but it dropped 302 tickets: the 300 that did not fit during the outage, and 2 more in the first second after it, because that second's bookings arrived before the worker began draining. Figure 9.2 plots both queues, with time in seconds across and the number of SMS waiting up.

![Line chart of SMS waiting in the queue over 900 seconds, with the outage from 100 to 400 seconds shaded. The unbounded queue climbs to 600 when the provider returns and is back to normal 199 seconds later. The queue bounded at 300 stays flat at 300, drops 302 SMS and is back to normal 98 seconds after the outage.](../figures/part1/figure_9_2.svg)

**Figure 9.2.** Queue depth through the outage. The bounded queue recovers sooner, but it drops 302 messages to do so. Source: lab ch09_sync_vs_async, `python -m labs.ch09_sync_vs_async.outage_lab`.

*When your result differs.* The outage and the arrivals are scripted, so 600 failed bookings and a drain within 2 seconds of 200 s must repeat exactly. A different count means the outage length or the arrival rate was edited.

*Limits of the lab.* It runs a toy queue and a fake provider in one process. It cannot show a broker that crashes, messages delivered twice or a provider that fails only some calls.

*Check your work.*

- [ ] My synchronous run failed 600 bookings and the unbounded queue failed none.
- [ ] My drain time is within 2 seconds of the formula.
- [ ] In step 4 I predicted the new drain time before running it.
- [ ] I can argue for one choice in step 5.

### 9.8 Exercises: Recall the ideas, size a backlog, extend the lab

The answers are under Chapter 9 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. A request synchronously depends on 5 services, each 99.95% available. What is its availability?
2. Why must queue consumers be idempotent?
3. An outage lasts 10 minutes, messages arrive at 50 per second, and consumers handle 60 per second. How long does draining take?

*Apply*

4. Orders arrive at 4 a second. The notification provider is down for 120 s and sends at most 10 a second when it is back. How many orders fail if the call is synchronous? With a queue, what is the backlog at recovery and how long does it take to drain?

*Extend the lab*

5. Add consumer crashes: each sent SMS has a 1% chance that the worker crashes before acknowledging it, so it is delivered again. Count duplicates, then deduplicate them with a booking id.
6. Make arrivals random (Poisson, mean 2 per second) instead of exactly 2. How much larger must the queue be to drop nothing in 99 of 100 runs?
7. Add a dead-letter queue: an SMS that fails 3 times moves aside instead of blocking the queue.

*Diagnose*

8. A team moves SMS sending behind a queue and says: "Now an overload can never fail a booking." Messages arrive at 50 a second and the consumers handle 40 a second. Find the error and give the backlog and the wait of the newest message after one hour.

*Interview question*

9. "Walk me through what happens, end to end, when a passenger books a bus seat in your design. Which steps are synchronous, which are asynchronous, and what does the user see if the mobile-money operator, the conductor's manifest system or the SMS provider is down?"

*Write your own*

10. Think of a message your workplace sends after serving somebody: a receipt, a result, a reminder. Put it behind a queue. Estimate arrivals an hour, the longest outage and the sending rate, then calculate the backlog and the drain time, and choose a queue bound with a reason.

### 9.9 Design record: A communication decision record for the bus booking workflow

A passenger waits for the fare to be collected and for nothing else. That is the first row of Table 9.3, a **decision record** (template in Appendix A). The other rows deal with the SMS: the lab's peak backlog of 600 sets the queue bound at 700, and a full queue drops the message, not the booking.

**Table 9.3.** Communication decision record for the bus booking workflow

| Step | Style | Reason | Revisit when |
| --- | --- | --- | --- |
| Collect the fare | Synchronous | The passenger needs the answer before "booked" | Never |
| Send the SMS ticket | Asynchronous, through a queue | From the lab, a queue lost no bookings in a 5-minute outage | The ticket must arrive before the seat is held |
| Queue bound | 700 messages (300 s at 2 a second is 600, plus a margin) | Covers the 5-minute outage we want to absorb, with room for uneven arrivals | Outages grow beyond 5 minutes |
| Queue full | Drop the SMS, raise an alert, keep the booking | A lost SMS costs less than a failed booking | Tickets can never be re-sent |
| Consumer | Idempotent, keyed by booking id | Most queues deliver at least once | The SMS provider itself refuses a repeated booking id |
| Alert | Age of the oldest message over 120 s (assumption) | Depth alone does not say how long people wait | Drain time is measured in production |

Mark the steps of your own request that the user is really waiting for. For every other step, multiply your arrival rate by the longest outage you accept, then add a margin for uneven arrivals: that is the size of queue you need.

### 9.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Standard queues in Amazon Simple Queue Service (SQS) deliver a message at least once and do not promise order, so consumers must handle duplicates. Kafka keeps messages in a log that consumers read at their own pace, which suits replay. Chris Richardson's outbox pattern, described on microservices.io, writes the message to the same database as the booking and publishes it afterwards.

*Review checklist.*

- Is every synchronous call one the user is actually waiting for?
- Does every queue have a bound chosen from the outage you want to absorb?
- Is every consumer idempotent?
- Do you alert on the age of the oldest message?
- Is the database write and the publish done with an outbox?
- Do you know the drain time after an outage, not only the peak depth?

*Failure stories.* The chapter's own story, 600 bookings lost in a five-minute SMS outage, is an illustration built for this book, not a reported incident. No outside incident is cited. The sources in this section were cited from memory of the named documents and were not reopened for this edition (December 2026).

*Further reading.* Amazon SQS documentation on standard queues and at-least-once delivery. Chris Richardson, "Transactional outbox", microservices.io. Martin Kleppmann, *Designing Data-Intensive Applications*, O'Reilly, 2017, Chapter 11.

### 9.11 Summary: Keep the answer synchronous and size the queue for the outage

- Synchronous calls couple services in time; availability multiplies along the chain.
- A queue lets the producer succeed while the consumer is down, at the price of delay.
- Backlog after an outage is λT; draining takes λT / (μ − λ).
- Bound queues deliberately and decide between back-pressure and dropping.
- Consumers must be idempotent, because delivery is at least once.

Further reading: Gregor Hohpe and Bobby Woolf, *Enterprise Integration Patterns*, Addison-Wesley, 2003. Martin Kleppmann, *Designing Data-Intensive Applications*, O'Reilly, 2017, the chapter on streams.

## Chapter 10: Batch vs stream processing

*Needs: Chapter 9 (a queue holds a backlog while a consumer is slow or down). You will meet: batch processing, stream processing, event time, processing time, tumbling window, sliding window, session window, watermark, late event, allowed lateness, Lambda architecture, Kappa architecture. Time: about 2 hours to read, 1 hour for the lab.*

![A dispatcher sits at an open book beside a road, pen in hand, with a clock on the table. Three motorcycles pass a raised gate close together. The dispatcher looks up at one more rider, far behind the rest, who is only now coming over a hill.](../figures/illustrations/out/10.svg)

**Opening picture.** Close the count now and it misses the rider still on the hill. Wait for that rider and the count comes late.

### 10.1 The problem: A live count must choose between waiting for stragglers and being current

A boda-boda ride app shows dispatchers "trips started in the last 10 seconds" for each area of the city, counted from events sent by riders' phones. Some phones are on slow networks; a few lose coverage and send their events a minute later. The dashboard must decide, for each 10-second window, when to stop waiting and publish the count.

Publish too early and late events are missed, so counts are wrong. Wait too long and the "live" dashboard is a minute behind. A nightly batch job would count every event exactly, a day late. How long should a window wait? Stream processors manage this trade-off between completeness and freshness with a tool called the watermark.

### 10.2 Learning goals: Compare batch and stream and tune allowed lateness

By the end of this chapter you will be able to:

- compare batch and stream processing on latency, completeness and cost;
- distinguish event time from processing time;
- define tumbling, sliding and session windows;
- explain watermarks and allowed lateness, and what happens to events that arrive after the watermark;
- tune allowed lateness by measuring dropped events against result delay.

### 10.3 Core ideas: A watermark says when a window is complete, and allowed lateness sets the price

**Batch processing** runs over a bounded set of data that has already been collected (yesterday's logs, a full table) and produces a result once. It is simple, cheap per record and exact, because by the time it runs, everything has arrived. Its latency is the batch interval: hours or a day. MapReduce and Spark batch jobs are the classic tools.

**Stream processing** runs continuously over an unbounded flow of events and updates results as events arrive. Latency is seconds or less. The difficulty is that it must produce answers before it can know that all the data is in. Apache Flink, Kafka Streams and Spark Structured Streaming are common tools.

**Event time** is when something happened (the rider started the trip). **Processing time** is when the system sees the event. Network delays, retries, offline phones and queue backlogs (Chapter 9) put gaps between them, often milliseconds, sometimes hours, and events arrive out of order. Counting by processing time is easy and wrong; counting by event time is correct and needs a way to decide when a window is complete.

*Windows.*

- **Tumbling windows** are fixed, non-overlapping intervals (every 10 seconds).
- **Sliding windows** have a fixed length and overlap (the last 60 seconds, updated every 10).
- **Session windows** hold a burst of activity per user and close after a gap of inactivity.

A **watermark** is the system's statement "I believe I have now seen all events with event time up to W". A simple and common heuristic:

```latex
\text{watermark} = \max(\text{event time seen so far}) - \text{allowed lateness}
```

When the watermark passes the end of a window, the window is emitted. An event that arrives for a window already emitted is a **late event**. The system can drop it, send it to a side output for correction, or update the result and emit a correction (which downstream consumers must handle).

*The trade-off.* **Allowed lateness** is a dial. Higher lateness waits for more stragglers: fewer dropped events, more exact windows, and results published later. The right setting depends on how late your events really are, so you measure the delay distribution and choose.

*Lambda and Kappa.* The **Lambda architecture** runs both a fast, approximate stream job and a slow, exact batch job, and merges their outputs. The **Kappa architecture** uses only a stream processor, and recomputes by replaying the event log (Chapter 34) when logic changes. Kappa avoids keeping two implementations in step; Lambda keeps batch's simplicity for the exact numbers.

Every event runs through the loop in Figure 10.1. Follow one late event first: it leaves at the first question and is never counted. A larger allowed lateness sends fewer events that way.

![A loop, read from the top. A phone sends an event, a trip start. First question: is its window already closed? If yes, the event is late and is dropped, and the loop waits for the next one. If no, the event is added to its window and the watermark is set to the newest event time minus the allowed lateness. Second question: has the watermark passed the end of a window? If yes, that window's count is sent out and the window closes. Either way, the loop waits for the next event.](../figures/part1/figure_10_1.svg)

**Figure 10.1.** A window closes when the watermark passes its end; an event that arrives for it after that is late. Allowed lateness holds the watermark back, which gives slow events more time to arrive. Source: section 10.3.

*Takeaway.* A stream answers early by guessing when a window is complete, so set allowed lateness from the delay you measure and plan for corrections.

### 10.4 Worked example: A watermark at 30.2 closes the window and drops the event at 27.1

Windows are 10 s long and allowed lateness is 5 s. Consider the window \[20 s, 30 s).

1. *Track.* Keep the largest event time seen so far.
2. *Watermark.* Subtract the allowed lateness: 35.2 − 5 = 30.2.
3. *Close.* When the watermark passes 30, emit the window.
4. *Drop or correct.* An event whose window has already been sent out, such as the one at 27.1, is late.

Read Table 10.1 from the top; the third event is the one that moves the watermark past 30.

**Table 10.1.** Four events against the watermark in the worked example

| Arrival order | Event time | Max event time seen | Watermark | What happens |
| --- | --- | --- | --- | --- |
| 1 | 24.0 | 24.0 | 19.0 | counted in \[20, 30) |
| 2 | 29.5 | 29.5 | 24.5 | counted in \[20, 30) |
| 3 | 35.2 | 35.2 | 30.2 | watermark passes 30: \[20, 30) is emitted with 2 events |
| 4 | 27.1 | 35.2 | 30.2 | late: \[20, 30) is already out; dropped |

With allowed lateness 10 s, the window would stay open until an event with event time of at least 40 arrived, and event 4 would be counted. The result would be published about 5 seconds later.

*Try it with.* Allowed lateness is 2 s. Which of the four events is now late, and when is the window emitted?

### 10.5 Trade-offs: More lateness buys completeness and costs freshness and memory

- *Choose lateness from the delay distribution.* If 99% of events arrive within 5 s, lateness of 5 s drops at most about 1%, because a late event is lost only if its window has already closed, and it costs 5 s of freshness.
- *Late data has to go somewhere.* Dropping is simplest. Choose it only when a slightly low count does no harm. Billing and reporting usually send late events to a correction path, so that daily totals still balance.
- *Batch is still the right tool for exact history.* Invoices, payroll and monthly reports are examples. Run a batch job when an exact total can wait for a day.
- *State costs memory.* Every open window is state held by the stream processor. Long lateness on many keys needs much more memory.

### 10.6 Common mistakes: Four ways to get event time wrong

- *Windowing by processing time* when the question is about event time. A backlog after an outage then appears as a traffic spike.
- *Trusting device clocks blindly.* Phones' clocks are wrong by minutes or more. Correct with server receive time, or reject event times too far in the future.
- *One watermark for very different sources.* With one shared watermark, the fast sources push it forward and a slow source's events are dropped. Track a watermark per source and take the minimum; results then wait for the slowest source.
- *Assuming streams are exact.* A stream result with lateness is an estimate; label it so.

### 10.7 The lab: Tune watermarks and late events

*Goal.* Count 6,000 events in 10-second event-time windows as they arrive late and out of order, with allowed lateness from 0 to 120 seconds. Measure dropped events, exact windows and how long results take to publish.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch10_batch_vs_stream/watermark_lab.py` in the companion repository. Events happen uniformly over 10 minutes. Their delay is random: 90% average 1 second late, 9% average 5 seconds, and 1% average 60 seconds (phones that were offline). The stream delivers events in arrival order.

The stream processor:

```python
def stream(events, allowed_lateness):
    open_windows = collections.Counter()
    emitted = {}             # window -> (count, emitted at processing time)
    max_event_time = float("-inf")
    dropped = 0
    for et, at in events:
        w = int(et // WINDOW)
        if w in emitted:
            dropped += 1                         # too late: the result is already out
        else:
            open_windows[w] += 1
        max_event_time = max(max_event_time, et)
        watermark = max_event_time - allowed_lateness
        for win in sorted(open_windows):
            if (win + 1) * WINDOW <= watermark:
                emitted[win] = (open_windows.pop(win), at)
    ...
```

A window is "exact" if its emitted count equals the true count of events whose event time falls in it. "Result delay" is the processing time at emission minus the window's end.

*Steps.*

1. Run `python -m labs.ch10_batch_vs_stream.watermark_lab`.
2. Explain why lateness 0 drops about 10% of events even though 90% of events are only about a second late.
3. Find the lateness that gives at least 99% of events counted. What does it cost in result delay?
4. Explain why few windows are exact even at 30 s of lateness. (Look at the 1% of events that are a minute late.)
5. Use 60-second windows: add `--window 60`. Do the dropped percentages go up or down, and why?
6. Explain how a correction table, filled from the dropped late events, would make the windows plus the corrections equal the true counts.

*Results to expect.* Table 10.2 gives the results.

**Table 10.2.** Lab results: allowed lateness against drops, exact windows and delay

| Allowed lateness | Events dropped | Exact windows | Result delay (median) |
| --- | --- | --- | --- |
| 0 s | 10.00% | 2% | 0.4 s |
| 2 s | 3.95% | 2% | 2.4 s |
| 5 s | 2.10% | 8% | 5.5 s |
| 10 s | 1.22% | 25% | 10.4 s |
| 30 s | 0.55% | 63% | 30.4 s |
| 120 s | 0.05% | 95% | 120.5 s |

A batch job run once after the last event arrived would drop nothing and get every window exact, but only after waiting for the whole data set.

Each step up in lateness buys fewer dropped events with a matching delay: result delay is almost exactly the lateness. Exact windows stay rare until lateness covers the minute-late stragglers, because one missing event makes a window inexact. For a live dashboard, 5 to 10 s is reasonable; for anything that must balance, add a correction path or a batch job. Figures 10.2 and 10.3 give one row to each allowed lateness. Figure 10.2 plots the share of the 6,000 events dropped (%). Figure 10.3 plots the share of windows that were exact (%) beside the median result delay in seconds.

![Bar chart, one row for each allowed lateness, of the share of 6,000 events dropped as late: 10.00 percent at 0 seconds, 3.95 percent at 2 seconds, 2.10 percent at 5 seconds, 1.22 percent at 10 seconds, 0.55 percent at 30 seconds, 0.05 percent at 120 seconds.](../figures/part1/figure_10_2.svg)

**Figure 10.2.** Events dropped against allowed lateness. The first 5 seconds of waiting save most of the late events, and each later second saves fewer. Source: lab ch10_batch_vs_stream, `python -m labs.ch10_batch_vs_stream.watermark_lab`.

![Two bar charts side by side, sharing one row for each allowed lateness. Exact windows, as a share of 60: 2% at 0 seconds, 2% at 2 seconds, 8% at 5 seconds, 25% at 10 seconds, 63% at 30 seconds, 95% at 120 seconds. Median result delay: 0.4 seconds at 0, 2.4 seconds at 2, 5.5 seconds at 5, 10.4 seconds at 10, 30.4 seconds at 30, 120.5 seconds at 120. Both grow together: more exact results come later.](../figures/part1/figure_10_3.svg)

**Figure 10.3.** Exact windows against allowed lateness, with the median result delay. Read down both charts: each setting that makes more windows exact also makes the results later. Source: lab ch10_batch_vs_stream, `python -m labs.ch10_batch_vs_stream.watermark_lab`.

*When your result differs.* Event times and delays are seeded, so the table must match exactly. If the dropped count differs, check the allowed lateness you set; the median delay should rise with it.

*Limits of the lab.* It replays a fixed list of events in one process. It cannot show partitions that advance at different speeds, an idle source that stalls the watermark or a processor that restarts.

*Check your work.*

- [ ] My table matches.
- [ ] I can explain why result delay tracks allowed lateness so closely.
- [ ] In step 3 I chose a lateness and stated its cost in seconds.
- [ ] In step 6 I explained why the windows plus the corrections equal the true counts.

### 10.8 Exercises: Recall the ideas, place events in windows, extend the lab

The answers are under Chapter 10 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What is the difference between event time and processing time? Give a cause of the gap.
2. What happens to an event that arrives after the watermark has passed its window?
3. Name one advantage of the Kappa architecture over Lambda.

*Apply*

4. Windows are 10 s long and allowed lateness is 5 s. Events arrive in this order, with these event times in seconds: 12.0, 18.0, 26.0, 31.0 and then 17.5. Say when window [10, 20) is emitted and what happens to 17.5. Would an allowed lateness of 15 s count 17.5?

*Extend the lab*

5. Implement sliding windows of 60 s every 10 s. How many windows does each event belong to?
6. Implement session windows per rider with a 30 s gap, using a rider id added to each event.
7. Make the 1% of very late events come from one "source" and track a watermark per source (the minimum across sources). How does that change drops and delay?

*Diagnose*

8. A team counts rides per minute by the time each event reaches the server and says: "Processing time and event time give the same counts, so we keep it simple." The phones in one area lose signal at 12:00:00. When it returns they upload 20 rides that began between 12:00:05 and 12:00:35, and these arrive at 12:01:10. Find the error and say which minute each method counts the 20 rides in.

*Interview question*

9. "Design the pipeline that computes 'the busiest pickup areas in the last 5 minutes' for a ride app with 50,000 events a second. How do you handle late events, and how would you check the numbers against an exact daily count?"

*Write your own*

10. Collect six events that get written down late, such as milk deliveries or attendance marks, with the times each happened and was recorded. Count them per hour both ways. Then use a watermark to find an allowed lateness that keeps at least five, and state the delay it costs.

### 10.9 Design record: A windowing decision record for the dispatcher dashboard

Dispatchers get a count that is 5.5 seconds old and misses 2.10% of trips. The **decision record** in Table 10.3 (template in Appendix A) accepts that error on the screen and names the two places that repair it: a correction table and a nightly recount.

**Table 10.3.** Windowing decision record for the dispatcher dashboard

| Decision | Choice | Reason | Revisit when |
| --- | --- | --- | --- |
| Window | Tumbling, 10 seconds, by event time | The question is trips started in 10 seconds | Dispatchers want a rolling view |
| Allowed lateness | 5 seconds | From the lab, 2.10% of events are dropped and results lag by 5.5 s | Dispatchers accept a later number |
| Late events | Send to a correction table | Daily totals still balance | Corrections are too many to apply |
| Event time source | The phone's time, rejected if over a minute in the future (assumption) | Phone clocks are often wrong | Server receive time proves better |
| Exact figures | A nightly batch recount | From the lab, only 8% of windows are exact at 5 s | Billing needs fresher exact figures |
| Dashboard label | "Live, approximate" | A stream result with lateness is an estimate | The numbers become exact |

Do not copy the 5 seconds. Record for a week when your own events happen and when they arrive, and pick the lateness from that list. Then name who must have the exact figure.

### 10.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Apache Flink and Apache Beam both work out watermarks from event times, but they use the words of this chapter differently. In both, *allowed lateness* is extra time after the watermark has passed the end of a window, during which a late event still updates the result. The delay that this chapter subtracts from the newest event time is called *bounded out-of-orderness* in Flink. Flink can also send events that are later still to a side output. A watermark that waits for the slowest source holds back every result, so production jobs watch watermark lag as a metric.

*Review checklist.*

- Is the window defined by event time, not processing time?
- Is allowed lateness chosen from the measured delay distribution?
- Do late events go to a correction path?
- Are watermarks tracked per source?
- Do you reject event times too far in the future?
- Is the output labelled approximate where lateness can still change it?

*Failure stories.* No outside incident is cited for this chapter; the dropped events and inexact windows come from the lab. The sources in this section were cited from memory of the named documents and were not reopened for this edition (December 2026).

*Further reading.* Tyler Akidau et al., "The Dataflow Model", *Proceedings of the VLDB Endowment*, 2015. Tyler Akidau, Slava Chernyak and Reuven Lax, *Streaming Systems*, O'Reilly, 2018. Jay Kreps, "Questioning the Lambda Architecture", O'Reilly Radar, 2014.

### 10.11 Summary: Set allowed lateness from the measured delay and plan for corrections

- Batch is exact and late; streams are fresh and must decide when to stop waiting.
- Count by event time; processing time mixes up when things happened with when you heard.
- A watermark says "all events up to here have arrived"; allowed lateness sets how much to wait.
- More lateness means fewer dropped events and later results, almost second for second.
- Late events need a policy: drop, correct, or reconcile with batch.

Further reading: Tyler Akidau et al., "The Dataflow Model", *Proceedings of the VLDB Endowment*, 2015. Tyler Akidau, Slava Chernyak and Reuven Lax, *Streaming Systems*, O'Reilly, 2018. Jay Kreps, "Questioning the Lambda Architecture", O'Reilly Radar, 2014.

## Chapter 11: Fault tolerance

*Needs: Chapter 2 (load and waiting); Chapter 9 (queues and timeouts). You will meet: fault, failure, exponential backoff, jitter, circuit breaker, redundancy. Time: about 2 hours to read, 1.5 hours for the lab.*

![A door in the front of an office has opened only part of the way and an attendant holds up a hand in the gap. People press in from both sides and from the front, two with phones in their hands, and nobody can pass.](../figures/illustrations/out/11.svg)

**Opening picture.** Everybody turned away has come back at once, so nobody gets through. Apps that all try again together do the same to a database.

### 11.1 The problem: Retries turned a three-second blip into a long outage

The ledger database behind a mobile-money agent app fails over to its standby, and for three seconds every query fails. Every agent's app was written to be resilient: on error, retry. Within a second the failing database is receiving four times its normal traffic: every original request plus three retries. When it comes back it must serve that crowd as well. It slows down, more requests time out, and those retry too. A three-second blip has become a long outage.

A retry can rescue a request, and thousands of retries can turn a small failure into a large one. What does each protection (retry strategies, circuit breakers and redundancy) save, and what does it cost?

### 11.2 Learning goals: Choose retry, breaker and redundancy policies and measure their cost

By the end of this chapter you will be able to:

- explain how retries amplify load, and how they can keep a recovered system overloaded;
- implement exponential backoff with jitter, and explain what jitter is for;
- implement a circuit breaker with closed, open and half-open states;
- compute the availability of redundant replicas, and explain why shared failures cap it;
- measure load, lost requests and recovery time for five retry policies.

### 11.3 Core ideas: Retries amplify load, so add backoff, jitter and a breaker, and count failure domains

A **fault** is one component misbehaving: a crashed process, a dropped packet, a slow disk. A **failure** is the system as a whole not doing its job. Fault tolerance keeps faults from becoming failures, by retrying, isolating, or having a spare.

*Retries amplify load.* If each request is retried up to r times and the dependency fails every attempt, the dependency receives up to (r + 1) times its normal traffic. This happens when it is least able to cope. Retries at several layers multiply: 3 retries in the app, 3 in a library and 3 in a proxy can turn 1 request into 64 attempts.

**Exponential backoff** waits before each retry and doubles the wait each time: 0.5 s, 1 s, 2 s. Spreading retries over time gives a struggling dependency room to recover, and gives a short outage time to end before the last retry.

**Jitter** is randomness added to the wait. If many clients fail at the same moment (a restart, a network blip), plain backoff makes them all retry at the same moment too, in waves. *Full jitter* picks a random wait between 0 and the backoff value, so that retries spread out instead of arriving together. The lab in this chapter draws from 0 to twice the backoff value. Its waits then have the same mean as plain backoff, so the comparison shows the effect of the spread alone.

*Retry only what is safe.* Retry timeouts and 503s on idempotent operations (Chapter 6). Do not retry 400s or 422s; they will fail again. Honour 429's Retry-After (Chapter 5).

A **circuit breaker** wraps calls to a dependency and watches their outcomes. It has three states:

- *Closed:* calls pass through. If too many fail recently (say over half of at least 20 calls in the last second), the breaker *trips*.
- *Open:* every call fails immediately, without touching the dependency, for a cool-down period (2 s here). Users get a fast error or a fallback instead of a slow one, and the dependency gets a rest.
- *Half-open:* after the cool-down, one probe call goes through. If it succeeds, the breaker closes; if it fails, it opens again.

A call refused by an open breaker must not be retried by the client. Otherwise the retries pile up and hit the dependency the moment the breaker closes, trip it again, and the cycle never ends. The lab first got this wrong and never recovered; section 11.7 shows the fix.

**Redundancy** means keeping spare replicas. If one replica is down a fraction p of the time, independently, then n replicas are all down a fraction pⁿ of the time:

```latex
A_n = 1 - p^n
```

The word *independently* carries the weight. Replicas that share a power supply, a network, a region or a deploy pipeline can fail together. If a shared fault takes everything down a fraction s of the time, availability can never exceed 1 − s, however many replicas you add.

Figure 11.1 shows the breaker with the lab's thresholds. Notice that the only way back to closed is through one successful probe.

![Three states, each drawn as a switch between the app and the database. Closed: the switch is shut and calls pass. When over half of at least 20 calls in the last second fail, it trips to open: the switch is up and every call fails at once. After 2 seconds it moves to half-open, where exactly one probe goes through. If the probe succeeds, the breaker returns to closed; if it fails, it goes back to open.](../figures/part1/figure_11_1.svg)

**Figure 11.1.** A breaker fails fast while open and lets one probe test recovery. While the switch is open, calls fail at once and the database is left alone to recover. Source: section 11.3.

*Takeaway.* Retry with backoff and jitter, trip a breaker when most calls fail, and count shared failures, because they cap what extra replicas can buy.

### 11.4 Worked example: A third replica adds almost nothing once a shared failure dominates

Each replica is down 2% of the time.

1. *One replica.* Availability is 1 − 0.02 = 98%.
2. *Two.* Service fails only if both are down: 1 − 0.02² = 99.96%.
3. *Three.* 1 − 0.02³ = 99.9992%.
4. *Shared failure.* Add a 0.5% fault that takes all replicas down together, and the gain stops near 99.5%.

Compare the two right-hand columns of Table 11.1 row by row.

**Table 11.1.** Availability of one, two and three replicas with and without a shared failure

| Replicas | Independent failures only | With a 0.5% shared failure |
| --- | --- | --- |
| 1 | 98.0% | about 97.5% |
| 2 | 1 − 0.02² = 99.96% | about 99.46% |
| 3 | 1 − 0.02³ = 99.9992% | about 99.50% |

Going from 2 to 3 replicas buys almost nothing once the shared failure dominates. The next gain comes from removing the shared failure (separate regions, staged deploys), not from more copies.

*Retry amplification.* New traffic is 80 requests a second and the database fails for 3 seconds. With 3 immediate retries, every new request makes 4 attempts during the outage: up to 320 attempts a second on a server built for 100.

*Try it with.* Each replica is down 5% of the time. What is the availability of two replicas, with no shared failure?

### 11.5 Trade-offs: Every protection buys safety with load, errors or cost

- *Retries trade load for success.* Backoff with jitter wins back requests only when the outage ends before the last retry, and pays for them with extra load afterwards. Cap the extra load with a *retry budget*: retries may add at most 10% to normal traffic. In a full outage the budget gives up most retries, so more requests are lost.
- *Breakers trade errors for protection.* An open breaker gives users fast errors, so more requests fail outright, but it keeps a struggling dependency from being buried. It earns its place when outages outlast your retries, and more so with a fallback (a cached result, a default).
- *Timeouts come first.* Without a timeout, a slow dependency holds your threads until you run out. Every network call needs one, shorter than the caller's own deadline.
- *Keep the control path apart from the data path.* A service that hands out configuration, leaders or routes is the control path; the requests it helps route are the data path. Let the data path keep working from its last known answer when the control path is down, as a till keeps selling when the head office is unreachable.
- *Redundancy needs independence.* Spread replicas across failure domains: racks, zones, regions. Each step costs more and protects against a rarer, larger fault.

### 11.6 Common mistakes: Five ways fault tolerance causes outages

- *Retrying at every layer.* Pick one layer to retry, usually the one closest to the user, and make the others fail fast.
- *Backoff without jitter* for clients that fail together.
- *Retrying fast failures* from an open breaker.
- *Counting replicas instead of failure domains.* Three replicas in one rack are one replica during a rack power failure.
- *No retry limit.* Infinite retries turn every outage into a permanent overload.

### 11.7 The lab: Compare retry storms, jitter, circuit breakers and redundancy

*Goal.* Simulate a 3-second database outage under five client policies (no retry, immediate retry, exponential backoff, backoff with jitter, and a circuit breaker). Measure peak load, calls that reached the failing database, lost requests and recovery time. Then measure the availability of redundant replicas with and without a shared failure.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch11_fault_tolerance/retry_lab.py` in the companion repository. Time moves in 0.1-second steps. The server processes up to 100 requests a second; clients send 80 new requests a second; every call between t = 10 s and t = 13 s fails. Each request may be retried up to 3 times. A request is "lost" when its last attempt fails.

The retry delays:

```python
def policy_delay(name, attempt, rng):
    if name == "immediate":
        return TICK
    base = 0.5 * 2 ** (attempt - 1)          # 0.5 s, 1 s, 2 s
    if name == "backoff":
        return base
    if name in ("backoff+jitter", "breaker"):
        return rng.uniform(0, base * 2)      # jitter: the mean wait is still base
```

The circuit breaker:

```python
class Breaker:
    def __init__(self, open_for=2.0):
        self.state, self.open_for = "closed", open_for
        self.opened_at = 0.0
        self.recent = collections.deque()        # (time, ok)
        self.probe_in_flight = False

    def allow(self, t):
        if self.state == "open" and t - self.opened_at >= self.open_for:
            self.state, self.probe_in_flight = "half-open", False
        if self.state == "closed":
            return True
        if self.state == "half-open" and not self.probe_in_flight:
            self.probe_in_flight = True          # exactly one probe
            return True
        return False

    def record(self, t, ok):
        if self.state == "half-open":
            if ok:
                self.state = "closed"
                self.recent.clear()
            else:
                self.state, self.opened_at = "open", t
            return
        self.recent.append((t, ok))
        while self.recent and self.recent[0][0] <= t - 1.0:
            self.recent.popleft()
        fails = sum(not k for _, k in self.recent)
        if len(self.recent) >= 20 and fails / len(self.recent) > 0.5:
            self.state, self.opened_at = "open", t
```

In the simulation loop, a call refused by the breaker is counted as lost straight away and is not retried:

```python
elif policy != "none" and tries < MAX_RETRIES and not fast_fail:
    due = s + max(1, round(policy_delay(policy, tries + 1, rng) / TICK))
    pending[due].append(tries + 1)
```

*A note from writing this lab.* The first version did retry fast failures. Its breaker tripped at 10.4 s and then reopened every 2 seconds until the end of the run, long after the database had recovered: each time it closed, the retries it had held back arrived together, overloaded the server and tripped it again.

*Steps.*

1. Run `python -m labs.ch11_fault_tolerance.retry_lab`.
2. Explain why immediate retries reach a peak of exactly 320 a second, and why they save almost no requests.
3. Compare backoff with and without jitter. Which loses fewer requests? Did jitter lower the peak? Explain why not in this scenario (look at when each client's first failure happens).
4. Make the failures synchronised: add `--burst 300`, so that 300 extra requests arrive and fail together at t = 10 s (a connection-pool reset). Compare the busiest 0.1-second tick after the burst with and without jitter.
5. Predict what happens if the client retries calls that the open breaker refused. Describe the cycle and say why it never ends.
6. Make the outage 30 seconds: add `--outage 30`. Which policy now loses the fewest requests, and which protects the database best?

*Results to expect.* Table 11.2 and Table 11.3 give the results.

**Table 11.2.** Lab results: retry, backoff, jitter and circuit breaker policies

| Policy | Peak load (per second) | Calls during the outage | Requests lost | Recovered after |
| --- | --- | --- | --- | --- |
| No retry | 80 | 240 | 240 | 0 s |
| Immediate retry | 320 | 912 | 234 | 1 s |
| Backoff | 240 | 560 | 170 | 4 s |
| Backoff with jitter | 246 | 575 | 140 | 5 s |
| Circuit breaker | 80 | 42 | 352 | 2 s |

The server's capacity is 100 a second and new traffic is 80 a second, 4,800 requests in total. "Recovered after" is the first full second after the outage in which 99% of calls succeed.

**Table 11.3.** Lab results: replica availability with independent and shared failure

| Replicas (each down 2%) | Independent | With 0.5% shared failure |
| --- | --- | --- |
| 1 | 98.03% | 97.52% |
| 2 | 99.96% | 99.46% |
| 3 | 99.9995% | 99.50% |

The independent figures in Table 11.3 differ slightly from Table 11.1 because the lab draws failures at random.

Immediate retries quadrupled the load and saved only 6 requests, because all three retries fell inside the 3-second outage. Backoff saved more by retrying after the outage ended, but its delayed retries landed on a server already busy with new traffic, pushing load above capacity and delaying full recovery to 4 to 5 seconds. Jitter saved a further 30 requests. The breaker sent only 42 calls to the failing database instead of 240 to 912, and recovered in 2 seconds, at the cost of the most lost requests: users got fast errors. No single policy wins every column. Production systems combine them: jittered backoff with a retry budget, behind a breaker. Figure 11.2 plots the load each policy puts on the database through the outage, with time in seconds across and calls a second up.

![Five small bar charts, one under another, of calls reaching the database in each second from 8 to 20 seconds. All use the same scale. The outage, 10 to 13 seconds, is shaded, and a dashed line marks the capacity of 100 calls a second. Peak load: no retry 80, immediate retry 320, backoff 240, backoff with jitter 246, circuit breaker 80. Bars above capacity are hatched. During the outage the breaker lets through 41, 0 and 1 calls a second. Backoff, with or without jitter, stays above capacity from second 10 to second 16.](../figures/part1/figure_11_2.svg)

**Figure 11.2.** Load on the database each second through the outage, for five retry policies. Bars above the dashed line are more than the database can carry, and of the four policies that retry or react, only the breaker stays below it. Source: lab ch11_fault_tolerance, `python -m labs.ch11_fault_tolerance.retry_lab`.

*When your result differs.* The outage is scripted and the jitter is seeded, so the table must match exactly. If plain backoff shows no wave of retries, check that all clients start their delay at the same moment.

*Limits of the lab.* It models one dependency and identical clients in one process. Real outages have mixed clients, partial failures and dependencies that fail one behind another.

*Check your work.*

- [ ] My table matches.
- [ ] I can explain each policy's "requests lost" in one sentence.
- [ ] In step 4 I saw plain backoff send its retries back as one wave of over 300 calls in a single tick, and jitter spread them to under 70 per tick.
- [ ] In step 5 I explained why a breaker whose refusals are retried never recovers.
- [ ] My redundancy numbers stop improving after 2 replicas when the shared failure is on.

### 11.8 Exercises: Recall the ideas, compute availability, extend the lab

The answers are under Chapter 11 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. A request passes through 3 layers, each retrying up to 2 times. In the worst case, how many attempts reach the bottom service?
2. What problem does jitter solve that backoff alone does not?
3. Why must a half-open breaker allow only a few probe calls?

*Apply*

4. Each replica is down 5% of the time, independently. Find the availability of two replicas. A shared failure takes both down 1% of the time as well: what is the ceiling, and what is the availability of two replicas?

*Extend the lab*

5. Add a retry budget: retries may not exceed 10% of new requests in the last second. Compare load and lost requests with plain backoff with jitter.
6. Add a fallback to the breaker: when open, serve a cached answer that is good enough for 70% of requests. How many requests are lost now?
7. Model a dependency that slows down under load instead of failing: latency grows as in Chapter 2, and calls time out after 200 ms. Show a retry storm keeping it overloaded after the trigger is gone (a metastable failure).

*Diagnose*

8. A service runs three replicas, each 99% available and failing independently, behind one load balancer that is 99.5% available. The team says: "Three replicas give 99.9999%, so that is what we promise." Find the error and compute the availability a customer can expect.

*Interview question*

9. "Our prepaid-electricity service calls a mobile-money operator's API that occasionally has 30-second outages. Design the client side: timeouts, retries, circuit breaking and what the user sees. How do you avoid debiting a customer twice?"

*Write your own*

10. Your clinic, farm or business needs one supply, such as power, water or internet. Estimate how often it and a backup are down. Calculate the availability of the main supply, of the pair, and of the pair with one shared failure. Decide what to fix first.

### 11.9 Design record: A fault-tolerance decision record for the ledger client

No policy in the lab won every column, so the ledger client combines several, and each one costs something. Table 11.4, a **decision record** (template in Appendix A), sets the price beside the gain: jittered retries cut lost requests from 240 to 140, and the breaker cuts calls to the failing database to 42 but fails more users fast.

**Table 11.4.** Fault-tolerance decision record for the ledger client

| Decision | Choice | Reason | Revisit when |
| --- | --- | --- | --- |
| Timeout | On every call, shorter than the caller's deadline | A slow dependency must not hold threads | Calls often finish just after the timeout |
| Retries | Up to 3, exponential backoff with jitter, in one layer only | From the lab, 140 requests lost against 240 with no retry | A dependency is down for longer than the retries last |
| Retry budget | Retries add at most 10% to normal traffic (assumption) | Caps the load added after an outage, at the price of more lost requests | Capacity changes |
| Circuit breaker | Trip when over half of at least 20 calls in a second fail; open 2 s; refused calls are not retried | From the lab, 42 calls reached the failing database instead of 240 to 912 | Fast errors cost more than slow ones |
| Replicas | Two, in separate zones | From the lab, 99.96% independent and 99.46% with a 0.5% shared failure | The shared failure is removed |
| Fallback | Show the last known balance, marked stale (assumption) | Users prefer a flagged old answer to an error | The ledger is the only source of truth for a decision |

The 2 seconds, the 20 calls and the 3 retries suit a three-second failover. Put the length of your own usual outage into the lab with `--outage`, and write down the shared failure that could take both your replicas away.

### 11.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Marc Brooker's article in the Amazon Builders' Library, "Timeouts, retries and backoff with jitter", argues for jitter on every retry and for retrying at one layer only. Google's *Site Reliability Engineering* book describes retry budgets in its chapter on cascading failures. Michael Nygard's *Release It!* made the circuit breaker a common pattern, and Martin Fowler's short article describes the same three states used here.

*Review checklist.*

- Does every network call have a timeout shorter than its caller's deadline?
- Do retries happen in one layer only?
- Is there backoff with jitter and a retry cap?
- Is there a retry budget for the whole client?
- Are refused calls from an open breaker left unretried?
- Are replicas spread across failure domains, not only counted?
- Is there a fallback for when the breaker is open?

*Failure stories.* The chapter's own story, a three-second failover that became a long outage, is built for this book from the pattern the sources describe, not from one named incident. The sources in this section were cited from memory of the named documents and were not reopened for this edition (December 2026).

*Further reading.* Marc Brooker, "Timeouts, retries and backoff with jitter", Amazon Builders' Library. Betsy Beyer et al., *Site Reliability Engineering*, O'Reilly, 2016, the chapter on cascading failures. Michael Nygard, *Release It!*, Pragmatic Bookshelf, 2nd edition, 2018.

### 11.11 Summary: Retry with backoff and jitter, trip a breaker and remove shared failures

- Retries multiply load on a failing dependency; limit them, back off, and add jitter.
- Retry only idempotent operations and only retryable errors.
- Circuit breakers fail fast to protect a dependency; fast failures must not be retried.
- Redundancy multiplies availability only for independent failures; shared failures set the ceiling.
- Measure the trade-offs: requests saved, load added and recovery time pull in different directions.

Further reading: Marc Brooker, "Exponential Backoff and Jitter", Amazon Web Services (AWS) Architecture Blog, 2015. Michael Nygard, *Release It!*, second edition, Pragmatic Bookshelf, 2018. Nathan Bronson et al., "Metastable Failures in Distributed Systems", HotOS, 2021.

#### Part 1 closer: Looking back

This part named the forces that shape every design: growth, delay, agreement and failure.

*Mixed exercise.* A phone-payment API handles its usual load. During an outage clients retry every failed call at once. (a) Why does the load rise? (b) Name two controls from this part that limit the damage. (c) Which measure would show whether they work?

*Answer.* (a) Each failed call comes back as one or more new calls, so the system receives its normal load plus the retries (Chapters 2 and 11). (b) A rate limit (Chapter 5) and a timeout with waiting between retries (Chapter 11). (c) The latency seen by users and the share of calls that succeed, traced across the services (Chapters 2 and 8).

*Next.* Part 2 turns these ideas into the building blocks: databases, caches, balancers and queues.
