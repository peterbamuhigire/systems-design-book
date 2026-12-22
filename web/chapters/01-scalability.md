---
title: "Scalability"
description: "Learn why throughput stops growing in step with servers, fit the Universal Scalability Law to load-test data, and watch the bottleneck move in the lab."
chapter: 1
part: 1
needs: []
read_minutes: 120
lab_minutes: 60
updated: 2026-12-22
---

*Needs: nothing (Part 0 helps if a word below is new). You will meet: performance, scalability, contention, coherence, the Universal Scalability Law, bottleneck. Time: about 2 hours to read, 1 hour for the lab.*

![Nine cooks are squeezed shoulder to shoulder behind an orange kitchen hatch, their arms crossing in front of one another. Full plates of food wait on the shelf. A waiter stands outside with an empty tray.](../images/ch01-opening.svg)

**Opening picture.** Each extra cook should help, but all need the same small space, so less food comes out. Threads in a server can jam this way.

## 1.1 The problem: Adding workers made a busy system slower

A national exam-results portal runs on one machine with 8 worker threads and serves 5,600 requests a second (its throughput; [Chapter 2](ch:2) defines the word). On results day, traffic will triple, so the team asks for 32 threads. With 32 threads, throughput rises to about 9,000, not 22,000. A colleague suggests 64 threads. Throughput falls to 8,000.

Adding resources made the system slower. This chapter explains why, and gives you a formula that predicts the turning point from a handful of measurements. The question: at how many workers does throughput peak, and what limits it?

## 1.2 Learning goals: Fit the law, find the peak and find the bottleneck

By the end of this chapter you will be able to:

- define scalability and tell it apart from performance;
- explain the two costs that stop linear scaling: contention and coherence;
- fit the Universal Scalability Law (USL) to load-test data and read off the peak;
- find the bottleneck in a multi-tier system and predict where it moves next;
- recognise the tier that cannot be scaled out, and name the patterns that fix it.

## 1.3 Core ideas: Contention and coherence cap scaling, and the weakest tier sets the pace

**Performance** is how fast the system serves one unit of load.

**Scalability** is how throughput changes as you add resources: threads, cores, servers. A system scales *linearly* if twice the resources give twice the throughput. Almost nothing does, for two reasons.

**Contention (σ, sigma).** Some work must happen one request at a time: taking a lock, appending to a log, updating a shared counter. While one worker holds the resource, the others wait. Contention caps throughput. This is Amdahl's Law: if 5% of the work is serial, no number of workers can go faster than 20 times one worker.

**Coherence (κ, kappa).** Workers must agree with each other: cache lines bounce between cores, nodes exchange state, replicas confirm writes. Every pair of workers may need to talk, and the number of pairs grows as N(N − 1). Coherence does more than cap throughput: it makes throughput *fall* once N is large enough.

**Universal Scalability Law.** Neil Gunther combined both effects. With N workers and λ (lambda) the throughput of one worker:

$$
X(N) = \frac{\lambda N}{1 + \sigma (N - 1) + \kappa N (N - 1)}
$$

With σ = κ = 0 the system scales linearly. With κ = 0 it is Amdahl's Law. With κ > 0, throughput peaks at:

$$
N^{*} = \sqrt{\frac{1 - \sigma}{\kappa}}
$$

*Fitting the law.* You do not guess σ and κ; you measure them. Run a load test at several values of N and record throughput. Divide each result by the one-worker throughput to get the relative capacity C(N). Rearranged, the law becomes a straight-line problem with two unknowns:

$$
\frac{N}{C(N)} - 1 = \sigma (N - 1) + \kappa N (N - 1)
$$

Ordinary least squares finds σ and κ from as few as five points.

**Bottleneck.** The tier that limits the whole system's throughput. A real system is a chain: balancer ([Chapter 16](ch:16)), web servers, application servers, database. Its throughput is the throughput of its weakest tier. Scaling any other tier does nothing. When you scale the bottleneck, the bottleneck moves to the next weakest tier. Eventually it lands on a tier that cannot be scaled out simply, usually the primary database, which accepts every write.

The three tiers of the results portal are drawn in Figure 1.1.

![Requests pass from the clients through the web tier, drawn as 4 servers, and the app tier, drawn as 9 servers, to one primary database. A column under each tier shows what it can carry: web 3,200 requests a second, app 2,700 and database 2,500. A dashed line marks the target of 3,000. The database column is the shortest and is marked as the bottleneck.](../images/ch01-figure-1-1.svg)

**Figure 1.1.** The three tiers of the results portal, with the database as the bottleneck. The database column is the shortest, so adding web or app servers would not reach the target. Source: section 1.3 and Part B of the lab, target 3,000 req/s.

Every request passes through all three tiers, so the slowest tier sets the throughput. Web and app tiers scale out; the primary database does not. The bars show the lab's last step: with 4 web servers and 9 app servers, the one database is the lowest.

*Takeaway.* Scaling stops paying when workers wait on each other or on one shared tier. Measure σ and κ, cap the workers below the peak and expect the bottleneck to move to the next tier.

## 1.4 Worked example: Throughput peaks near 31 workers and then falls

Take λ = 1,000 req/s, σ = 0.05 and κ = 0.001. Table 1.1 gives the throughput at four worker counts and shows the fall after the peak.

**Table 1.1.** Throughput of one machine at four worker counts (σ = 0.05, κ = 0.001)

| Workers N | Denominator 1 + σ(N−1) + κN(N−1) | Throughput (req/s) |
| --- | --- | --- |
| 1 | 1.000 | 1,000 |
| 8 | 1.406 | 5,690 |
| 32 | 3.542 | 9,034 |
| 64 | 8.182 | 7,822 |

Follow the steps:

1. *Denominator.* For each N compute 1 + σ(N−1) + κN(N−1). At N = 32 it is 1 + 0.05 × 31 + 0.001 × 32 × 31 = 3.542.
2. *Throughput.* Divide: X(N) = λN / denominator, which is 1,000 × 32 / 3.542 = 9,034.
3. *Peak.* The peak is at N\* = √((1 − σ) / κ).
4. *Compare.* Set κ to 0 and see that the fall disappears.

The peak is at N\* = √(0.95 / 0.001) = 30.8 workers. Going from 32 to 64 workers costs 1,200 req/s. Under Amdahl's Law alone (κ = 0), throughput would approach 1,000 / 0.05 = 20,000 req/s and never fall. Coherence is what turns the curve down.

*What σ and κ tell you to fix.* A large σ says "remove serial work": split a global lock, shard a counter, batch log writes. A large κ says "stop workers from talking": partition data so each worker owns its own keys, cut cross-node consensus. The fix is different for each, which is why measuring both matters.

*Try it with.* Let σ = 0.02 and κ = 0.0005. Where is the peak, and is it higher or lower than before?

## 1.5 Trade-offs: Scaling up is simple until it hits a ceiling, and scaling out needs partitions

- *Scale up or scale out.* A bigger machine (scale up) avoids coherence between machines but hits a price and size ceiling. More machines (scale out) need the work to be partitionable. [Chapter 13](ch:13) models the cost of each. Scaling up: choose this when the work cannot be split yet and one machine still has room. Scaling out: choose this when the work splits by key.
- *Partitioning removes coherence.* If each worker owns a disjoint slice of the data, workers rarely need to agree, and κ falls towards zero. This is why sharding ([Chapter 21](ch:21)) and stable key placement ([Chapter 15](ch:15)) matter.
- *Stateless tiers are easy.* Web and application servers that keep no state between requests scale out almost linearly behind a balancer ([Chapter 16](ch:16)). State (the database) is where scaling gets hard.
- *Measure before you buy.* A load test at 5 to 10 levels of N takes an afternoon. It tells you whether the next server will help or hurt. Choose this when the next purchase costs more than the afternoon. A quick estimate from σ and κ will do when the change is small.

## 1.6 Common mistakes: Four ways to misread a scaling curve

- *Extrapolating from two points.* Throughput doubling from 1 to 2 workers says nothing about 32. Fit the curve.
- *Scaling the wrong tier.* Adding web servers when the application tier is saturated wastes money. Find the bottleneck first.
- *Ignoring the stateful tier.* Plans that say "add servers as traffic grows" forget that every write still lands on one primary database.
- *Confusing latency with throughput.* A system can scale in throughput while latency rises ([Chapter 2](ch:2)). Check both.

## 1.7 The lab: Fit the law, then move the bottleneck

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

![A chart of throughput against workers from 1 to 64. The nine measured points rise steeply from 995 requests per second at 1 worker to 5,654 at 8, flatten, then fall to 7,984 at 64. The fitted curve passes close to every point and peaks at 31.8 workers and 9,086 requests per second.](../images/ch01-figure-1-2.svg)

**Figure 1.2.** Throughput of one machine against workers, measured and fitted. Past about 32 workers the curve turns down, so more workers finish fewer requests. Source: lab ch01_scalability, `python -m labs.ch01_scalability.usl_lab`, default seed 7.

![A chart of speed-up over one worker. The ideal is a straight dashed line that reaches 64 times at 64 workers. The fitted curve leaves it early, is about 9 times at 32 workers, where the ideal is 32, and then sinks to about 8 times at 64. The measured points, drawn as squares, lie on the fitted curve.](../images/ch01-figure-1-3.svg)

**Figure 1.3.** Speed-up against workers compared with ideal linear speed-up. The space between the straight line and the curve is the work lost to waiting and coordination. Source: lab ch01_scalability, `python -m labs.ch01_scalability.usl_lab`, default seed 7.

*When your result differs.* Part A adds seeded noise, so your fitted σ and κ should sit near 0.05 and 0.001 and match a second run exactly. A fit far off means a changed input file or a typing slip in the fit; restore the file and run again. Part B's bottleneck should be the database; if another tier shows, check the instance counts you set.

*Check your work.*

- [ ] My fitted σ is within 0.01 of 0.05 and κ within 0.0002 of 0.001.
- [ ] I can explain why throughput at 64 workers is lower than at 32.
- [ ] Part B ends with the database as the bottleneck.
- [ ] I can name two ways to raise the database tier's capacity (see [Chapter 18](ch:18)).

## 1.8 Exercises: Recall the ideas, apply the law, extend the lab

*Recall*

1. A system has σ = 0.1 and κ = 0. What is the most throughput it can reach, as a multiple of one worker?
2. What does a large κ tell you about how the workers interact?
3. Why does scaling a non-bottleneck tier give no extra throughput?

*Apply*

4. A load test gives λ = 500 requests a second, σ = 0.04 and κ = 0.0004. At how many workers does throughput peak, and what is the peak?

*Extend*

5. Set κ = 0 in `load_test`, refit, and plot both curves. At what N does the difference exceed 20%?
6. Add a cache tier in front of the database that absorbs 80% of reads. Model it by multiplying the database's effective capacity by 5. How many app instances can you now add?
7. Add cost: web \$50, app \$120, database \$900 a month per instance. What is the cheapest way to reach 2,400 req/s?
8. A shop's web and app tiers scale out well, but all writes go to one primary database. Which tier do you recognise as the one that cannot be scaled out, and which patterns would you name to fix it?

*Diagnose*

9. A colleague reads a fit of λ = 100 requests a second, σ = 0.04 and κ = 0.0004 and writes: "This scales until it reaches 1 / σ = 25 times one worker, so 100 workers will give us 2,500 requests a second." Find the error and give the real figures for 100 workers and for the peak.

*Interview question*

10. "Our results portal handled 10,000 req/s on 20 servers. We added 20 more and now handle 11,000. What would you investigate, and what would you change?"

*Write your own*

11. Pick a job that several people can share, such as serving lunch or packing orders. Estimate λ for one person, then σ and κ, giving reasons. Use the Universal Scalability Law to find output at three team sizes and the size at which to stop adding people.

The answers are under Chapter 1 in the free answers book, *Systems Design by Doing: Answers to the Questions*. Each states the answer, then the common wrong answer and why it is wrong.

## 1.9 Design record: A capacity estimate for one machine

The artefact is a **capacity estimate** (template in Appendix A). Table 1.3 records the estimate for the results portal, from the fit in 1.7 and the traffic in 1.1.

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

Now do the same for your own system.

## 1.10 Notes for practitioners: Load tests, thread pools and the one primary database

Skippable on a first reading.

*Production realities.* More threads are not free: each one holds memory and adds switching. Connection pools to the database add coherence cost as servers are added, because every server opens its own pool. Load tests must run past the planned load, or the fit cannot see the peak.

*Review checklist.*

- Was the load test run at five or more worker counts, including some past the expected peak?
- Were σ and κ fitted, not guessed?
- Is the weakest tier named, with its measured limit?
- Is the next bottleneck after that one named too?
- Does the plan say how the stateful tier grows?
- Is the worker count capped below the fitted peak?

*Failure stories.* No sourced failure story is cited here yet. A team that doubled its servers and gained 10% is a teaching case, set as exercise 10. [Chapter 2](ch:2) cites sourced cases on tail latency.

*Further reading.* Gunther and Amdahl, as in 1.11, and [Chapter 13](ch:13) on scaling policies.

## 1.11 Summary: Fit the curve, cap the workers below the peak and watch the next bottleneck

- Scalability is how throughput grows with resources; linear scaling is rare.
- Contention (σ) caps throughput; coherence (κ) makes it fall past N\* = √((1 − σ)/κ).
- Fit the USL to load-test data; do not extrapolate from a few points.
- Throughput is set by the weakest tier; scaling it moves the bottleneck to the next one.
- The tier that holds state is the hardest to scale; Part 2 of this book is largely about that tier.

Further reading: Neil J. Gunther, *Guerrilla Capacity Planning*, Springer, 2007. Gene Amdahl, "Validity of the single processor approach to achieving large scale computing capabilities", AFIPS Conference Proceedings, 1967.
