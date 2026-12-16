![Cover of Systems Design by Doing by Peter Bamuhigire](book/cover.png)

# Systems Design by Doing: A Lab Textbook

Dec 1, 2026 · @Pierre

This tab holds the preface, the contents and the pattern every chapter follows. Each part of the book has its own tab. All seven parts are written; start with Part 1: Core concepts.

## Preface

This book teaches system design by building and measuring. Each of its 76 chapters ends with a lab, and the chapter before the lab teaches everything you need to carry it out alone.

**Who it is for.** University students meeting distributed systems for the first time, working engineers preparing for design interviews, and self-taught developers who want to understand why large systems are built the way they are. You need to be able to read and write basic Python. You do not need prior experience with databases, networking or cloud platforms; each chapter introduces the terms it uses.

**How the book is organised.** Seven parts move from single ideas to whole products:

1. **Core concepts** (Chapters 1 to 11): the vocabulary of performance, consistency and failure.
2. **Building blocks** (Chapters 12 to 26): databases, caches, load balancers, queues and gateways.
3. **Architectural patterns** (Chapters 27 to 30): how the blocks are arranged.
4. **Low-level design** (Chapters 31 to 34): object design and correctness inside one program.
5. **High-level design: foundations** (Chapters 35 to 46): the classic interview systems.
6. **High-level design: products** (Chapters 47 to 65): everyday products and services, each built around one hard problem.
7. **Capstone: designing an ML system** (Chapters 66 to 76): one worked case study, mobile-money fraud detection, taken from problem statement to production monitoring.

**The products.** Every lab is set in an everyday East African product or service: mobile money, savings groups (SACCOs), boda-boda rides, school fees, clinics, markets and exam results. No lab copies or names a real company's product; each describes the system to design. Real tools that the labs use, such as SQLite, keep their names.

**How to read it.** Parts 1 and 2 are the foundation, so read them in order. After that, chapters can be read in any order; each one names the earlier chapters it depends on. Do the lab before moving on. A chapter you have only read is a chapter you will forget; a lab you have run gives you numbers you can quote in an interview or a design review.

**What the labs need.** Python 3.11 or later, a terminal and a laptop. Every lab uses only the standard library; one exercise (Chapter 2) suggests plotting, with `matplotlib` or a spreadsheet. No lab needs a cloud account. Distributed systems are simulated with threads, processes or local sockets so that you can see every moving part.

**The companion repository.** *systems-design-book* (github.com/peterbamuhigire/systems-design-book) holds the full code of every lab, an answer key for every exercise, and tests that confirm your results match the book's. Every simulation uses fixed random seeds, so your numbers should match the book's exactly. The exceptions are wall-clock timings and thread races, which the book marks where they appear: those vary by machine and run. The tests pass on Python 3.11, 3.12 and 3.13.

## Table of contents

Each row names the chapter, the idea it teaches, and the lab you will be able to run at its end.

### Part 1: Core concepts

| Ch | Title | What the chapter teaches | The lab at the end |
| --- | --- | --- | --- |
| 1 | Scalability | Throughput limits, contention and coherence; the Universal Scalability Law | Fit the Universal Scalability Law to an exam-results portal's load test, then scale it tier by tier until the database is the wall |
| 2 | Latency vs throughput | Queueing, utilisation, percentiles, Little's Law, tail latency | Simulate a mobile-money payment-confirmation server and watch p99 explode as utilisation rises; check Little's Law |
| 3 | The CAP theorem | Partitions, consistency and availability; CP and AP choices | Run CP and AP versions of a boda-boda app's rider-status store through a network partition |
| 4 | ACID transactions | Atomicity, isolation levels, write-ahead logs | Crash a SACCO savings-to-loan transfer in SQLite, then lose a member's deposit to a race |
| 5 | Rate limiting | Token bucket, leaky bucket, fixed, sliding log and sliding window counters | Race five algorithms through a burst of school fee-reminder SMS at a window boundary |
| 6 | API design | REST resources, status codes, idempotency, pagination | Build a school-fees payment API with idempotency keys and cursor paging |
| 7 | Strong vs eventual consistency | Replication lag, quorums (R + W > N), gossip | Measure stale reads, quorums and gossip in a market-price app's replicated store |
| 8 | Distributed tracing | Spans, context propagation, sampling | Trace a prepaid-electricity token purchase, find its critical path, and compare sampling strategies |
| 9 | Synchronous vs asynchronous communication | Coupling, queues, back-pressure | Keep a bus-ticket booking service selling through a 5-minute SMS-provider outage |
| 10 | Batch vs stream processing | Event time, processing time, windows, watermarks | Count boda-boda trip starts by event time, and tune watermarks for phones that go offline |
| 11 | Fault tolerance | Retries, exponential backoff, jitter, circuit breakers, redundancy | Compare retry storms, jitter, circuit breakers and redundancy during a mobile-money ledger failover |

### Part 2: Building blocks

| Ch | Title | What the chapter teaches | The lab at the end |
| --- | --- | --- | --- |
| 12 | Databases | Storage engines, query planners, row vs column layout | Read query plans on land-registry records, and race row and column storage for district reports |
| 13 | Horizontal vs vertical scaling | Cost curves, blast radius, autoscaling policy | Model cost, blast radius and autoscaling for a mobile-money platform on salary day |
| 14 | Caching | Hit ratio, eviction policies, TTLs, invalidation | Compare LRU, LFU, FIFO and random eviction on a bus-ticket app's fare lookups, and tune TTLs |
| 15 | Distributed caching | Key placement, consistent hashing | Add a cache node for SIM-registration lookups with modulo hashing, then with a hash ring, and count moved keys |
| 16 | Load balancing | Round robin, least connections, power of two choices, hashing | Compare four algorithms at p99 for a national ID verification service |
| 17 | SQL vs NoSQL | Relational modelling, document modelling, denormalisation costs | Model a farmers' produce marketplace with a join and with documents, then rename a cooperative in both |
| 18 | Database scaling | Connection pooling, read replicas, caches, shards | Scale a school-fees platform for the first week of term: pooling, then caches, replicas and shards |
| 19 | Data replication | Leader-follower logs, synchronous and asynchronous replication | Replay a SACCO branch's ledger log, and compare sync and async replication |
| 20 | Data redundancy | Replication factor, parity, erasure coding | Rebuild a lost block of a hospital's patient records with XOR parity, and compare erasure coding |
| 21 | Database sharding | Hash and range partitioning, hot spots, resharding | Shard health-insurance claims by hash and by district, then measure scatter-gather queries and resharding |
| 22 | Database indexing | B-trees, selectivity, covering indexes | Time a real B-tree on a million vehicle number plates |
| 23 | Proxy servers | Forward and reverse proxies, HTTP caching headers | Build a caching reverse proxy for a university results site |
| 24 | WebSockets | The upgrade handshake, frames, masking | Stream live coffee-auction prices over the RFC 6455 handshake and frames on raw sockets |
| 25 | API gateway | Authentication, rate limits, routing, response aggregation | Chain auth, limits, routing and aggregation in a government e-services gateway |
| 26 | Message queues | Delivery guarantees, visibility timeouts, dead-letter queues | Run clinic appointment-reminder jobs through consumer crashes, visibility timeouts and a dead-letter queue |

### Part 3: Architectural patterns

| Ch | Title | What the chapter teaches | The lab at the end |
| --- | --- | --- | --- |
| 27 | Event-driven architecture | Events, sagas, compensation, event replay | Run a boda-boda parcel-delivery saga (pay, assign a rider, deliver) with compensation and replay |
| 28 | Client-server architecture | Server concurrency models, peer-to-peer trade-offs | Load-test a school e-library server, and compare it with peer-to-peer sharing in a classroom |
| 29 | Serverless architecture | Cold starts, per-request pricing | Simulate cold starts for a USSD menu service, and find the cost break-even with always-on servers |
| 30 | Microservices architecture | Service discovery, failure isolation, bulkheads | Build a service registry for an agricultural advisory platform, and measure failure isolation |

### Part 4: Low-level design

| Ch | System to design | What the chapter teaches | The lab at the end |
| --- | --- | --- | --- |
| 31 | A taxi park with bays for buses, minibuses and boda-bodas | Object modelling, the Strategy pattern, thread safety | Assign bays by vehicle type with the Strategy pattern, heaps and thread-safe bays |
| 32 | A savings-group contribution and expense splitter | Money as integers, graph simplification | Split contributions and expenses in whole shillings, and simplify who owes whom |
| 33 | A move validator for a schools' chess league | Rule encoding, move generation, testing by counting | Implement all the rules, and prove them with perft |
| 34 | A distributed log for mobile-money transaction events | Partitions, offsets, consumer groups | Build partitions, offsets and consumer groups |

### Part 5: High-level design, foundations

| Ch | System to design | What the chapter teaches | The lab at the end |
| --- | --- | --- | --- |
| 35 | A short-link and note-sharing service for SMS campaigns | ID encoding, collisions, read-heavy caching, expiry | Build Base62 codes, handle collisions, add caching and expiry |
| 36 | A weather and market-price alert system for farmers | Priorities, user preferences, delivery retries, provider failover | Build priority queues, opt-outs, retries and SMS-provider failover |
| 37 | A per-subscriber rate limiter for a USSD gateway | Shared counters, atomic operations, local token batches | Build atomic counters and local token batches |
| 38 | Medicine-name autocomplete for pharmacies | Tries, top-k caching, time decay, client debouncing | Build a top-k trie with time decay and debouncing |
| 39 | A load balancer for a tax-filing portal on deadline day | Health checks, retries, connection handling | Build a real load balancer with health checks and retries |
| 40 | A video-lesson delivery network for rural schools | Cache tiers, origin shield, stale-while-revalidate | Build delivery tiers, an origin shield and stale-while-revalidate |
| 41 | A key-value store for SIM-card registrations | Hash rings, quorums, hinted handoff, anti-entropy | Build a ring with quorums, hinted handoff and Merkle trees |
| 42 | A cache for national exam results on results day | Cache stampede, penetration and avalanche | Cause and fix stampede, penetration and avalanche |
| 43 | Login for a mobile-banking app | PIN and password hashing, tokens, refresh rotation, one-time codes | Build scrypt hashing, JWTs, refresh rotation and TOTP |
| 44 | Tricky patterns in a mobile-money agent network | Outbox, fencing tokens, back-pressure, hedged requests | Build the outbox, fencing tokens, back-pressure and hedging |
| 45 | Consistent hashing for prepaid-electricity token servers | Rings, virtual nodes, weights, bounded load | Build a ring with virtual nodes, weights and bounded load |
| 46 | A receipt-number generator for tax e-receipts | Time-ordered IDs, clock skew | Build a thread-safe Snowflake-style generator that survives clock rollback |

### Part 6: High-level design, everyday products

| Ch | System to design | The hard problem | The lab at the end |
| --- | --- | --- | --- |
| 47 | A district community noticeboard feed | Fan-out on write vs fan-out on read | Find the best push and pull threshold |
| 48 | Group chat for market traders' associations | Ordering and delivery guarantees | Deliver messages exactly once and in order over a flaky mobile network |
| 49 | A lecture-video platform for universities | Video processing and streaming | Build a processing DAG, resumable uploads and adaptive bitrate |
| 50 | A streaming service for local music | Recommendations and storage cost | Build collaborative filtering, pre-fetching and storage tiers |
| 51 | A photo marketplace for second-hand goods | Media variants and hot counters | Build shard-aware IDs, image variants and viral like counters |
| 52 | Matching casual workers with nearby jobs | Location search and mutual matches | Build geohash search and match detection |
| 53 | A question-and-answer forum for farmers | Ranking and threaded comments | Build hot ranking, Wilson scores and comment trees |
| 54 | A city alerts and public-complaints board | Search and trends | Build an inverted index, a Count-Min Sketch and trend detection |
| 55 | An online shop's back-to-school flash sale | Inventory under contention, checkout | Run a real flash sale and a checkout saga |
| 56 | A streaming service for local films | Content placement and server selection | Build predictive fill and server steering |
| 57 | Booking guesthouses near national parks | Double booking and availability | Race bookings and build availability bitmaps |
| 58 | A coding-practice judge for university courses | Running untrusted code safely | Build a real judge with all four verdicts |
| 59 | A publishing platform for community journalists | Drafts, safe rendering, ranking, abuse limits | Build draft diffs, safe rendering, TF-IDF ranking and applause limits |
| 60 | A shared editor for district planning documents | Concurrent editing | Build operational transformation and a CRDT |
| 61 | File sync for clinics with poor connectivity | Sync efficiency and sharing | Build content-defined chunking and inherited permissions |
| 62 | A route planner for motorcycle-taxi deliveries | Map tiles and routing | Build tile maths, Dijkstra, A\* and rerouting |
| 63 | A replicated queue for mobile-money settlement | Durability through replication | Build in-sync replicas, acks and failover |
| 64 | Monitoring and alerting for a mobile network's cell towers | Storing and querying time series | Build Gorilla compression, rollups and alert rules |
| 65 | A community voice-chat and call-in platform | Real-time fan-out at scale | Build gateway sharding, relays and voice with an SFU |

### Part 7: Capstone: designing an ML system

One example system, mobile-money fraud detection, runs through all eleven chapters: flagging fraudulent transfers and cash-outs among millions of legitimate ones. Each chapter takes one stage, from the cost of each error to serving at national scale, and every lab works on the same seeded synthetic network, so results carry from chapter to chapter.

| Ch | Stage of the system | What the chapter teaches | The lab at the end |
| --- | --- | --- | --- |
| 66 | Defining the fraud problem | Costs of each error, what to automate, the synthetic network | Compare allow, verify and block policies by expected cost |
| 67 | Metrics and loss functions | Accuracy, ROC-AUC, PR-AUC, expected cost; weighted and focal loss | Choose a metric, a loss and a threshold by cost |
| 68 | Dataset and ETL | Point-in-time features, leakage, label delay | Measure a leak and the labels a snapshot gets wrong |
| 69 | Validation | Time, customer and random splits; walk-forward validation | Compare three estimates with the truth after fraud changes |
| 70 | Baselines, calibration and error analysis | Rule baselines, reliability, Platt scaling, slices | Beat the rules, recalibrate a weighted model, read the misses |
| 71 | The training pipeline | Reproducibility, a runs log, a model registry, rollback | Rebuild a model from its record; promote and roll back |
| 72 | Features and training-serving skew | Feature registry, skew checks, versioned features | Find four serving mistakes and what each costs |
| 73 | Measuring with uncertainty | Bootstrap intervals, power, A/A tests, peeking | Put intervals on two models and size an online test |
| 74 | Integration: latency, fallbacks and safe rollout | Tail latency, fallbacks, canary and shadow, SLOs | Choose a fallback and catch a faulty version in shadow |
| 75 | Monitoring and retraining | PSI drift, delayed labels, retraining policies | Watch a model through a change in fraud tactics |
| 76 | Serving at scale | Capacity planning, micro-batching, 8-bit quantization | Size the service and count decisions quantization changes |

## How every chapter is built

Every chapter has the same nine parts, in the same order, so you always know where you are. The first six parts teach. The lab tests whether the teaching worked. The last two parts make it stick.

1. **The problem.** A concrete situation that the chapter's idea solves, told in a few paragraphs. You should feel the problem before you meet the solution.
2. **Learning goals.** Four to six things you will be able to do by the end of the chapter, written as verbs: compute, explain, choose, build, measure.
3. **Core ideas.** The concepts, defined in plain words first and then precisely, with one diagram of the chapter's central mechanism. Formulas appear only when you will use them in the lab.
4. **Worked example.** One calculation or design worked through step by step with real numbers, so you can check your own working against it.
5. **Trade-offs in practice.** When to choose each option, what it costs, and how real systems decide.
6. **Common mistakes.** The errors that beginners and interview candidates make most often, and how to spot them.
7. **The lab.** Goal, setup, the code that does the teaching, numbered steps, the results you should expect, and a checklist that tells you whether you got it right. The full runnable file is in the companion repository; run it with the command in step 1. A step that changes a number uses a command-line option (add `--help` to see them all), so you never edit code just to run an experiment; steps that ask you to change the code do so on purpose.
8. **Exercises and review questions.** Short questions to check recall, longer ones that extend the lab, and one interview-style design question. Answers are in the repository, in the chapter's `ANSWERS.md`.
9. **Summary and further reading.** The chapter in five lines, plus two or three primary sources.

Dependencies between chapters are stated at the top of each chapter, for example "Needs: Chapter 2".

## Status and next steps

Part 1 (Chapters 1 to 11) is written and has been through three review cycles; the review and what changed are in Review log. The companion repository holds every written chapter's lab, its answer key, and 330 passing tests, including a check that the code and options printed in the book match the repository. Part 2 (Chapters 12 to 26) is written, with every lab, test and answer in the repository; Chapters 12 to 23 have had two review cycles, and Chapters 24 to 26 were written to the standards those cycles set. Parts 3 to 7 (Chapters 27 to 76) are written to the same standards, each part in its own tab, and went through improvement cycle 6 together after Part 7 was finished. Part 7, the capstone, follows one fraud-detection system from the cost of each error to serving at national scale.
# Part 1: Core concepts

Chapters 1 to 11 build the vocabulary of performance, consistency and failure that every later part uses. Read them in order. Each chapter ends with a lab; the full code, tests and answers are in the companion repository.

## Chapter 1: Scalability

*Needs: nothing. Time: about 2 hours to read, 1 hour for the lab.*

### 1.1 The problem

A national exam-results portal runs on one machine with 8 worker threads and serves 5,600 requests a second. On results day, traffic will triple, so the team asks for 32 threads. With 32 threads, throughput rises to about 9,000, not 22,000. A colleague suggests 64 threads. Throughput falls to 8,000.

Adding resources made the system slower. This chapter explains why, and gives you a formula that predicts the turning point from a handful of measurements.

### 1.2 Learning goals

By the end of this chapter you will be able to:

- define scalability and tell it apart from performance;
- explain the two costs that stop linear scaling: contention and coherence;
- fit the Universal Scalability Law (USL) to load-test data and read off the peak;
- find the bottleneck in a multi-tier system and predict where it moves next;
- recognise the tier that cannot be scaled out, and name the patterns that fix it.

### 1.3 Core ideas

**Performance** is how fast the system serves one unit of load. **Scalability** is how throughput changes as you add resources: threads, cores, servers. A system scales *linearly* if twice the resources give twice the throughput. Almost nothing does, for two reasons.

**Contention (σ, sigma).** Some work must happen one request at a time: taking a lock, appending to a log, updating a shared counter. While one worker holds the resource, the others wait. Contention caps throughput. This is Amdahl's Law: if 5% of the work is serial, no number of workers can go faster than 20 times one worker.

**Coherence (κ, kappa).** Workers must agree with each other: cache lines bounce between cores, nodes exchange state, replicas confirm writes. Every pair of workers may need to talk, and the number of pairs grows as N(N − 1). Coherence does more than cap throughput: it makes throughput *fall* once N is large enough.

**The Universal Scalability Law.** Neil Gunther combined both effects. With N workers and λ (lambda) the throughput of one worker:

```latex
X(N) = \frac{\lambda N}{1 + \sigma (N - 1) + \kappa N (N - 1)}
```

With σ = κ = 0 the system scales linearly. With κ = 0 it is Amdahl's Law. With κ > 0, throughput peaks at:

```latex
N^{*} = \sqrt{\frac{1 - \sigma}{\kappa}}
```

**Fitting the law.** You do not guess σ and κ; you measure them. Run a load test at several values of N and record throughput. Divide each result by the one-worker throughput to get the relative capacity C(N). Rearranged, the law becomes a straight-line problem with two unknowns:

```latex
\frac{N}{C(N)} - 1 = \sigma (N - 1) + \kappa N (N - 1)
```

Ordinary least squares finds σ and κ from as few as five points.

**Bottlenecks in tiers.** A real system is a chain: load balancer, web servers, application servers, database. Its throughput is the throughput of its weakest tier. Scaling any other tier does nothing. When you scale the bottleneck, the bottleneck moves to the next weakest tier. Eventually it lands on a tier that cannot be scaled out simply, usually the primary database, which accepts every write.

*Diagram: Throughput is set by the weakest tier (three-tier system · where the bottleneck ends up)*

Every request passes through all three tiers, so the slowest tier sets the throughput. Web and app tiers scale out; the primary database does not.

### 1.4 Worked example

Take λ = 1,000 req/s, σ = 0.05 and κ = 0.001.

| Workers N | Denominator 1 + σ(N−1) + κN(N−1) | Throughput (req/s) |
| --- | --- | --- |
| 1 | 1.000 | 1,000 |
| 8 | 1.406 | 5,690 |
| 32 | 3.542 | 9,035 |
| 64 | 8.182 | 7,822 |

The peak is at N\* = √(0.95 / 0.001) = 30.8 workers. Going from 32 to 64 workers costs 1,200 req/s. Under Amdahl's Law alone (κ = 0), throughput would approach 1,000 / 0.05 = 20,000 req/s and never fall. Coherence is what turns the curve down.

**What σ and κ tell you to fix.** A large σ says "remove serial work": split a global lock, shard a counter, batch log writes. A large κ says "stop workers from talking": partition data so each worker owns its own keys, cut cross-node consensus. The fix is different for each, which is why measuring both matters.

### 1.5 Trade-offs in practice

- **Scale up or scale out.** A bigger machine (scale up) avoids coherence between machines but hits a price and size ceiling. More machines (scale out) need the work to be partitionable. Chapter 13 models the cost of each.
- **Partitioning removes coherence.** If each worker owns a disjoint slice of the data, workers rarely need to agree, and κ falls towards zero. This is why sharding (Chapter 21) and consistent hashing (Chapter 45) matter.
- **Stateless tiers are easy.** Web and application servers that keep no state between requests scale out almost linearly behind a load balancer. State (the database) is where scaling gets hard.
- **Measure before you buy.** A load test at 5 to 10 levels of N takes an afternoon. It tells you whether the next server will help or hurt.

### 1.6 Common mistakes

- **Extrapolating from two points.** Throughput doubling from 1 to 2 workers says nothing about 32. Fit the curve.
- **Scaling the wrong tier.** Adding web servers when the application tier is saturated wastes money. Find the bottleneck first.
- **Ignoring the stateful tier.** Plans that say "add servers as traffic grows" forget that every write still lands on one primary database.
- **Confusing latency with throughput.** A system can scale in throughput while latency rises (Chapter 2). Check both.

### 1.7 The lab: fit the Universal Scalability Law, then move the bottleneck

**Goal.** Fit the USL to the results portal's load-test measurements, find the peak, then scale the portal's three tiers one instance at a time and watch the bottleneck move.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch01_scalability/usl_lab.py` in the companion repository. Part A uses a stand-in for a load test: throughput from a known USL plus 2% random noise, so you can check whether your fit recovers the true σ = 0.05 and κ = 0.001.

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

**Steps.**

1. Run `python -m labs.ch01_scalability.usl_lab`.
2. Compare the fitted σ and κ with the true values. Compare the measured and fitted columns.
3. Read off the peak N\* and check it against the formula in 1.3.
4. In Part B, follow the bottleneck column. Count how many app and web instances it took to reach the database's limit.
5. Allow three database instances, as if all traffic were reads served by replicas: add `--db-instances 3`. Where does the bottleneck go now?
6. Fit using only the first four load-test points: add `--fit-points 1,2,4,8`. How far off is the predicted peak? This is why you test past the load you plan to run at.

**Results to expect.**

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

**Check your work.**

- [ ] My fitted σ is within 0.01 of 0.05 and κ within 0.0002 of 0.001.
- [ ] I can explain why throughput at 64 workers is lower than at 32.
- [ ] Part B ends with the database as the bottleneck.
- [ ] I can name two ways to raise the database tier's capacity (see Chapter 18).

### 1.8 Exercises and review questions

**Recall**

1. A system has σ = 0.1 and κ = 0. What is the most throughput it can reach, as a multiple of one worker?
2. What does a large κ tell you about how the workers interact?
3. Why does scaling a non-bottleneck tier give no extra throughput?

**Extend the lab**

4. Set κ = 0 in `load_test`, refit, and plot both curves. At what N does the difference exceed 20%?
5. Add a cache tier in front of the database that absorbs 80% of reads. Model it by multiplying the database's effective capacity by 5. How many app instances can you now add?
6. Add cost: web $50, app $120, database $900 a month per instance. What is the cheapest way to reach 2,400 req/s?

**Interview question**

7. "Our results portal handled 10,000 req/s on 20 servers. We added 20 more and now handle 11,000. What would you investigate, and what would you change?"

### 1.9 Summary and further reading

- Scalability is how throughput grows with resources; linear scaling is rare.
- Contention (σ) caps throughput; coherence (κ) makes it fall past N\* = √((1 − σ)/κ).
- Fit the USL to load-test data; do not extrapolate from a few points.
- Throughput is set by the weakest tier; scaling it moves the bottleneck to the next one.
- The tier that holds state is the hardest to scale; Part 2 of this book is largely about that tier.

Further reading: Neil J. Gunther, *Guerrilla Capacity Planning*, Springer, 2007. Gene Amdahl, "Validity of the single processor approach to achieving large scale computing capabilities", AFIPS Conference Proceedings, 1967.

## Chapter 2: Latency vs throughput

*Needs: Chapter 1 (the idea of a bottleneck). Time: about 2 hours to read, 1 to 2 hours for the lab.*

### 2.1 The problem

Your team runs the service that confirms mobile-money payments to merchants. Each request takes about 10 ms of CPU, so one server can handle 100 requests a second. On salary day, traffic grows from 50 to 90 requests a second. The server is still below its limit, yet merchants complain that customers are left waiting at the till for confirmation. The dashboard shows average latency up from 20 ms to 100 ms, and the slowest 1% of requests now take almost half a second.

Nothing is broken. The server is doing exactly what queueing theory predicts. This chapter explains that prediction, so that you can see the slowdown coming and plan for it.

### 2.2 Learning goals

By the end of this chapter you will be able to:

- define latency, throughput, utilisation and percentiles, and explain why averages hide the problem;
- use Little's Law to connect throughput, latency and the number of requests in flight;
- predict how mean and p99 latency grow with utilisation for a single server;
- choose a safe utilisation target from a latency SLO;
- explain why tail latency gets worse when one request fans out to many servers;
- build and run a queue simulation that confirms all of the above.

### 2.3 Core ideas

**Latency** is the time one request takes, from when it arrives until its response leaves. It has two parts: *service time* (the work itself) and *waiting time* (time spent queued behind other requests).

**Throughput** is how many requests the system completes per second. **Capacity** is the highest throughput it can sustain. **Utilisation** (ρ, rho) is the fraction of time the server is busy: throughput divided by capacity. At 90 requests a second on a 100-a-second server, ρ = 0.9.

*Diagram: Latency is waiting time plus service time (single-server queue · where latency comes from)*

Every request passes through the queue and then the server. Service time stays the same as load rises. Waiting time is what grows.

**Percentiles.** The p50 (median) latency is the value half of requests beat; p99 is the value 99% of requests beat. Users notice the slow ones, and a page that makes 20 requests meets the p99 of at least one of them on 18% of page loads (1 − 0.99^20). That is why SLOs are written in percentiles, never in averages.

**Little's Law.** In any stable system, the average number of requests inside it (L) equals the arrival rate (λ, lambda) times the average time each spends inside (W):

```latex
L = \lambda W
```

It holds for any arrival pattern and any service-time distribution, which makes it the most useful sanity check in capacity planning. A service handling 2,000 requests a second at 50 ms average latency has 2,000 × 0.05 = 100 requests in flight, so it needs at least 100 concurrent workers or connections.

**Why waiting time explodes.** Requests arrive at random, not on a schedule. Sometimes several arrive together and queue. The busier the server, the less idle time it has to drain a queue before the next burst. For the simplest model (random arrivals, random service times, one server, called M/M/1), with average service time S:

```latex
W = \frac{S}{1 - \rho} \qquad p_{99} = \frac{\ln(100) \, S}{1 - \rho} \approx \frac{4.6 \, S}{1 - \rho}
```

The 1 − ρ in the denominator is the whole story. Going from 50% to 90% busy shrinks idle time from 0.5 to 0.1, a factor of five, so latency grows five times.

**Variability matters too.** If every request took exactly S, queues would be shorter. The Pollaczek–Khinchine formula gives the mean wait for any service-time distribution, where C\_s is the coefficient of variation of service time (standard deviation divided by mean):

```latex
W_q = \frac{\rho \, S}{1 - \rho} \cdot \frac{1 + C_s^2}{2}
```

Fixed service times (C\_s = 0) halve the waiting compared with exponential ones (C\_s = 1). Cutting variability, for example by moving slow reports off the request path, is often cheaper than adding servers.

**Tail amplification.** When one user request fans out to N servers and must wait for all of them, it is as slow as the slowest. If each server is slow 1% of the time, the chance that at least one of 100 is slow is 1 − 0.99^100 = 63%. At large fan-out, every server's p99 becomes the user's median.

### 2.4 Worked example

The confirmation server has S = 10 ms. Applying the formulas above:

| Utilisation ρ | Throughput (req/s) | Mean latency (ms) | p50 (ms) | p99 (ms) |
| --- | --- | --- | --- | --- |
| 0.50 | 50 | 20 | 14 | 92 |
| 0.70 | 70 | 33 | 23 | 154 |
| 0.80 | 80 | 50 | 35 | 230 |
| 0.90 | 90 | 100 | 69 | 461 |
| 0.95 | 95 | 200 | 139 | 921 |
| 0.99 | 99 | 1,000 | 693 | 4,605 |

**Choosing a utilisation target from an SLO.** Suppose the SLO is p99 ≤ 100 ms. Solve 4.6 × 10 / (1 − ρ) ≤ 100: then 1 − ρ ≥ 0.46, so ρ ≤ 0.54. Each server should carry at most 54 requests a second, not 100. At a peak of 900 requests a second you need 900 / 54 = 16.7, so 17 servers, plus headroom for losing one.

**Checking with Little's Law.** At ρ = 0.9, λ = 90 per second and W = 0.1 s, so on average L = 9 requests are in the system. If your monitoring shows 30 in flight at that throughput, something other than queueing (a slow dependency, a lock) is adding latency.

### 2.5 Trade-offs in practice

- **Latency vs cost.** Running hot (ρ near 0.9) is cheap per request and slow at the tail. Latency-sensitive services usually run at 40 to 60%; batch systems run near 100% because nobody waits on a single job.
- **Batching.** Grouping requests raises throughput (less overhead per item) and raises latency (items wait for the batch to fill). Use a maximum batch size *and* a maximum wait time. Chapter 76 applies this to model serving.
- **More servers vs faster servers.** One server twice as fast halves S and so halves every latency. Two servers sharing one queue keep S the same but absorb bursts better. Chapter 13 compares the costs.
- **Shedding load.** Past a certain queue length, extra requests will miss their deadline anyway. Rejecting them early (HTTP 503 with retry-after) protects the requests that can still succeed. Chapters 5 and 11 build on this.

### 2.6 Common mistakes

- **Reporting averages.** A 40 ms mean can hide a 2-second p99. Always report p50, p95 and p99.
- **Averaging percentiles.** The mean of ten servers' p99 values is not the fleet's p99. Merge the raw data or the histograms, then compute the percentile.
- **Planning to 100% capacity.** "The server handles 100 req/s, so we can send it 95" ignores queueing. Plan from the SLO, as in 2.4.
- **Coordinated omission.** A load tester that waits for each response before sending the next one sends fewer requests exactly when the server is slow, and so under-reports latency. Use an open-loop generator that sends on a fixed schedule, as the lab does.
- **Measuring too briefly.** Near saturation, queues swing for minutes. Short tests produce very noisy tails.

### 2.7 The lab: watch p99 explode, and check Little's Law

**Goal.** Simulate one server under rising load, measure p50 and p99 at each utilisation, compare them with the formulas from 2.3, and confirm Little's Law with an independent measurement.

**Setup.** Python 3.11 or later, standard library only. This lab is short, so the whole file is printed below; it is also `labs/ch02_latency_vs_throughput/queue_lab.py` in the companion repository. If you type it yourself, save it as `queue_lab.py`.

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

**How the simulation works.** Arrivals come at random intervals (`expovariate`), so the load generator is open-loop: it never waits for the server, which avoids coordinated omission (2.6). Each request starts at its arrival time or when the server becomes free, whichever is later; the gap is its waiting time. Little's Law is checked independently: at 10,000 random instants, the script counts arrivals so far minus departures so far, which is the number of requests in the system at that instant.

**Steps.**

1. Run `python -m labs.ch02_latency_vs_throughput.queue_lab` (or `python queue_lab.py` if you typed the file yourself). It takes about a second.
2. Copy the table it prints next to the worked-example table in 2.4. Compare p50 and p99 at each utilisation.
3. Compare the L column (counted) with the λW column (computed). They should agree within a few percent at every row.
4. Plot p99 against utilisation (`pip install matplotlib`, or use a spreadsheet). Mark the knee where the curve turns upward.
5. Make the server twice as fast (5 ms per request): add `--service-rate 200`. Predict the new p99 at ρ = 0.9 before you look.
6. Compare fixed and random service times: add `--deterministic`, and check both means against the Pollaczek–Khinchine formula.
7. Use your numbers to answer the capacity question in 2.4: what utilisation meets p99 ≤ 100 ms?

**Results to expect.** With the given seeds, the script prints:

| Target ρ | Measured ρ | Throughput (req/s) | p50 (ms) | p99 (ms) | L counted | λW |
| --- | --- | --- | --- | --- | --- | --- |
| 0.50 | 0.50 | 49.9 | 13.9 | 91.8 | 0.99 | 1.00 |
| 0.70 | 0.70 | 69.9 | 23.0 | 151.7 | 2.30 | 2.32 |
| 0.80 | 0.80 | 79.8 | 34.1 | 236.0 | 3.93 | 3.97 |
| 0.90 | 0.90 | 89.8 | 67.8 | 485.8 | 8.79 | 8.86 |
| 0.95 | 0.95 | 94.8 | 135.7 | 1,194.3 | 21.10 | 20.89 |
| 0.99 | 0.99 | 98.8 | 657.6 | 3,737.3 | 106.28 | 104.63 |

Up to ρ = 0.9, the simulated p99 is within about 6% of theory (485.8 ms against 460.5 ms). At 0.95 and 0.99 it drifts further from theory, because near saturation the queue swings so widely that 200,000 requests are not enough for the tail to settle. That is the "measuring too briefly" mistake, visible in your own data. In step 6, fixed service times give a mean of 55.0 ms against 98.6 ms for exponential ones; the formula predicts 55 and 100.

**Check your work.** You have completed the lab when you can answer yes to each:

- [ ] My table's p99 at ρ = 0.9 is between 400 and 550 ms.
- [ ] L and λW agree within 5% at every utilisation up to 0.95.
- [ ] My plot shows latency roughly flat below ρ ≈ 0.6 and climbing steeply above 0.8.
- [ ] I predicted the p99 for step 5 correctly before running it (it halves).
- [ ] I can explain, without notes, why the server is not "overloaded" at ρ = 0.9 yet the users are unhappy.

### 2.8 Exercises and review questions

**Recall**

1. A service handles 400 requests a second with a mean latency of 250 ms. How many requests are in flight on average?
2. Why is a p99 more useful in an SLO than a mean?
3. What happens to M/M/1 mean latency when utilisation goes from 0.8 to 0.9? From 0.9 to 0.95?

**Extend the lab**

4. Add a second server that takes requests from the same queue (one queue, two servers). At the same total utilisation, how much lower is p99 than for one server?
5. Add load shedding: reject any request that arrives when 50 are already queued. Plot the rejection rate and the p99 of accepted requests against utilisation.
6. Simulate fan-out: each user request goes to 20 servers at ρ = 0.7 and waits for the slowest. Compare the user-level p50 with a single server's p99.

**Interview question**

7. "Our API's p99 jumped from 80 ms to 900 ms on salary day, but CPU is only at 85%. Explain what happened, and how you would size the fleet for the end-of-year holidays, which will double traffic."

### 2.9 Summary and further reading

- Latency is service time plus waiting time; waiting time grows with 1 / (1 − ρ).
- Plan capacity from the latency SLO, not from the throughput limit.
- Little's Law, L = λW, holds for any stable system; use it to check dashboards and size worker pools.
- Reducing variability in service time cuts waiting as effectively as adding capacity.
- Fan-out turns rare slow responses into common slow pages.

Further reading: Jeffrey Dean and Luiz André Barroso, "The Tail at Scale", *Communications of the ACM*, 2013. Mor Harchol-Balter, *Performance Modeling and Design of Computer Systems*, Cambridge University Press, 2013, the chapters on M/M/1 and M/G/1 queues. Gil Tene's talk "How NOT to Measure Latency" on coordinated omission.

## Chapter 3: The CAP theorem

*Needs: nothing beyond Chapter 1. Time: about 1.5 hours to read, 1 hour for the lab.*

### 3.1 The problem

A boda-boda ride app stores each rider's status (available, on a trip, offline) on three servers in two data centres, one in Kampala and one in Mbarara. One afternoon the fibre link between them is cut. A passenger in Mbarara requests a ride, and the app tries to mark the nearest rider as "on a trip".

The server in Mbarara cannot talk to the other two. It has two choices. It can refuse the request, because it cannot confirm that the other servers agree the rider is free. Or it can accept the request and reconcile later, knowing that a server in Kampala may be giving the same rider to another passenger at the same moment. There is no third choice, and this chapter explains why.

### 3.2 Learning goals

By the end of this chapter you will be able to:

- state the CAP theorem precisely, including what C, A and P mean;
- explain why a partition forces a choice between consistency and availability;
- describe how a majority quorum makes a system CP, and what the minority side loses;
- describe how an AP system stays available, and what it loses when the partition heals;
- use PACELC to discuss the trade-off when there is no partition;
- run both designs through a partition and count the cost of each.

### 3.3 Core ideas

**The three properties.** In the CAP theorem's precise sense:

- **Consistency (C)** means linearisability: every read returns the most recent acknowledged write, as if there were one copy of the data. This is not the C in ACID (Chapter 4).
- **Availability (A)** means every request sent to a working node gets a non-error response.
- **Partition tolerance (P)** means the system keeps operating when the network drops or delays messages between nodes.

**The theorem.** When a partition happens, a system must give up either C or A. Eric Brewer stated this in 2000; Seth Gilbert and Nancy Lynch proved it in 2002. The proof fits in a paragraph: put nodes on both sides of a partition, write a value on one side, read on the other. The reader either answers (and may return an old value, losing C) or waits until the partition heals (losing A).

**P is not optional.** Networks do partition: links fail, switches reboot, garbage-collection pauses make a node look dead. A distributed system cannot choose to be "CA". The real question is what it does *during* a partition.

**CP systems** refuse requests they cannot make consistent. The usual tool is a **majority quorum**: an operation succeeds only if more than half the nodes take part. Two majorities always overlap, so two sides of a partition can never both accept writes. With 3 nodes, the side with 2 keeps working and the side with 1 refuses everything. Examples: ZooKeeper, etcd, and databases that use Raft or Paxos.

**AP systems** accept requests on every side and reconcile after the partition heals. Each side may accept writes to the same key, so the system needs a rule to resolve conflicts. The simplest is **last writer wins (LWW)**: keep the write with the latest timestamp and discard the other. LWW is simple and silently loses data. Better rules keep both versions (siblings) or merge them with CRDTs (Chapter 60). Examples: Cassandra and DynamoDB in their default modes.

**PACELC.** Daniel Abadi extended CAP: if there is a Partition, choose Availability or Consistency; Else, choose Latency or Consistency. Even with a healthy network, waiting for a majority to confirm a write takes time. Many systems choose low latency and weaker consistency most of the time, not only during partitions.

*Diagram: A partition forces a choice: refuse the minority, or let the sides diverge (3-node cluster split 1 | 2 · CP and AP behaviour)*

The same partition, two designs. CP gives up availability on the minority side; AP gives up consistency on both sides and loses writes when it heals.

### 3.4 Worked example

A 3-node cluster is split into {A} and {B, C}. Clients write through A and through C.

|  | CP (majority quorum) | AP (accept everywhere, LWW on heal) |
| --- | --- | --- |
| Write via A | Refused: A sees 1 of 3 nodes | Accepted on A only |
| Write via C | Accepted on B and C | Accepted on B and C |
| Read via A | Refused | Returns A's value, missing C's writes |
| Read via C | Returns the latest value | Returns C's value, missing A's writes |
| After the partition heals | Nothing to repair | LWW keeps one side's writes and discards the other's |

With 5 nodes, a majority is 3, so the cluster tolerates any 2 failed or cut-off nodes. In general, a cluster of 2f + 1 nodes tolerates f failures. That is why quorum clusters have odd sizes: a 4th node adds cost without tolerating any more failures than 3.

### 3.5 Trade-offs in practice

- **Choose CP for money and coordination.** Account balances, leader election, locks and unique merchant codes must never diverge. A few seconds of refused requests is the lesser harm.
- **Choose AP for availability-critical, merge-friendly data.** Rider locations, view counts, online presence and metrics can tolerate brief divergence, especially when merges are well defined (add-only sets, counters).
- **The choice can be per operation.** Many databases let you set consistency per request: a quorum read for a wallet balance, a single-replica read for the list of nearby riders. Chapter 7 measures this.
- **Partitions are rarer than latency.** In practice the PACELC "else" branch matters more often: every write in a CP system pays a round trip to a majority.

### 3.6 Common mistakes

- **Calling a system "CA".** A system on one machine is CA only because it is not distributed. Once it has two nodes, partitions can happen.
- **Thinking CAP is a three-way pick.** You choose between C and A only *while* partitioned. A healthy CP system is also available.
- **Assuming AP means "no data loss".** With last-writer-wins, acknowledged writes disappear when the partition heals, and nothing reports it.
- **Using an even number of quorum nodes.** Four nodes need 3 for a majority and tolerate only 1 failure, the same as 3 nodes.

### 3.7 The lab: run CP and AP clusters through a real partition

**Goal.** Run the same traffic through a CP cluster and an AP cluster, before, during and after a partition, and count refused requests, stale reads and lost writes.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch03_cap_theorem/cap_lab.py` in the companion repository. Three in-process nodes, A, B and C, hold one rider's status with a version (a logical timestamp plus the writer's name). The network is modelled as groups of nodes that can reach each other.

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
    if self.mode == "AP":              # anti-entropy: last writer wins
        newest = max(self.nodes.values(), key=lambda n: n.version)
        for n in self.nodes.values():
            n.value, n.version = newest.value, newest.version
```

The traffic has three phases of 100 rounds. In each round, a client writes via A and reads via C, then writes via C and reads via A. Phase 1 is healthy, phase 2 has A cut off from B and C, and phase 3 is healed.

**Steps.**

1. Run `python -m labs.ch03_cap_theorem.cap_lab`.
2. For the CP column, explain each refused write and read: which side of the partition was it on?
3. For the AP column, explain why there are exactly 200 stale reads.
4. Explain where the 100 lost writes went, and why no client received an error for them.
5. Cut C off instead of A: add `--partition "AB|C"`. Predict both columns before you look. Whose writes does last-writer-wins drop now, and are they on the minority side?
6. Make the cluster 5 nodes (add D and E in the code, majority 3) and partition {A, B} from {C, D, E}. Which side keeps working in CP mode?

**Results to expect.**

|  | CP | AP |
| --- | --- | --- |
| Writes accepted | 500 | 600 |
| Writes refused | 100 | 0 |
| Reads answered | 500 | 600 |
| Reads refused | 100 | 0 |
| Stale reads | 0 | 200 |
| Acknowledged writes lost at heal | 0 | 100 |

CP refused every request that reached A during the partition: 100 writes and 100 reads. It never returned stale data and never lost a write. AP answered everything, but during the partition each side read only its own writes, giving 200 stale reads. When the partition healed, last-writer-wins kept C's newer value and discarded all 100 writes that A had acknowledged while cut off.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can say, for each mode, which clients would have noticed the partition and which would not.
- [ ] I can explain why the AP mode's lost writes are worse than the CP mode's refused writes for a mobile-money balance, and better for a rider's live location.

### 3.8 Exercises and review questions

**Recall**

1. What does the C in CAP mean, and how does it differ from the C in ACID?
2. How many node failures does a 7-node majority-quorum cluster tolerate?
3. During a partition, an AP system accepts a write on both sides for the same key. Name two ways to resolve the conflict.

**Extend the lab**

4. Replace last-writer-wins with siblings: on heal, keep both values if their versions are concurrent, and count how many conflicts a client would have to resolve.
5. Store a passenger's saved pickup addresses as a set and merge by union on heal. How many are lost now? What goes wrong when the passenger deletes an address on one side?
6. Add a "read-your-writes" check: a client that wrote via A then reads via A. Does AP mode satisfy it during the partition? Does CP?

**Interview question**

7. "Design the storage that issues merchant codes for a mobile-money network. Two merchants in different regions must never get the same code. What happens when the regions are partitioned?"

### 3.9 Summary and further reading

- During a network partition, a distributed system must choose consistency or availability.
- CP systems use majority quorums; the minority side refuses requests.
- AP systems answer everywhere and reconcile later; last-writer-wins silently loses acknowledged writes.
- PACELC adds the everyday trade-off: latency or consistency when there is no partition.
- The right choice depends on the data, and can differ per operation.

Further reading: Seth Gilbert and Nancy Lynch, "Brewer's conjecture and the feasibility of consistent, available, partition-tolerant web services", *ACM SIGACT News*, 2002. Eric Brewer, "CAP twelve years later: how the rules have changed", *IEEE Computer*, 2012. Daniel Abadi, "Consistency tradeoffs in modern distributed database system design", *IEEE Computer*, 2012.

## Chapter 4: ACID transactions

*Needs: basic SQL (SELECT, INSERT, UPDATE). Time: about 2 hours to read, 1 hour for the lab.*

### 4.1 The problem

A SACCO's app moves 30,000 shillings from a member's savings account to her loan account with two statements: subtract 30,000 from savings, add 30,000 to the loan repayment. The server crashes between them. Her savings are 30,000 lower, the loan has received nothing, and the SACCO's books no longer balance.

In another incident, two relatives send the same member 10,000 shillings by mobile money at the same moment. Each deposit reads her savings balance (100,000), adds 10,000 and writes 110,000. She should have 120,000. The second write erased the first.

Neither bug shows up in testing with one user and no crashes. Both are fixed by transactions, used correctly.

### 4.2 Learning goals

By the end of this chapter you will be able to:

- explain atomicity, consistency, isolation and durability with an example of each failing;
- explain how a write-ahead log or rollback journal makes a transaction atomic and durable;
- name the isolation anomalies (dirty read, non-repeatable read, lost update, write skew) and the levels that prevent them;
- recognise the read-modify-write pattern that causes lost updates, and fix it three ways;
- crash a transfer and cause a lost update in a real database, then prevent both.

### 4.3 Core ideas

A **transaction** is a group of operations that the database treats as one unit. ACID names four guarantees:

- **Atomicity.** All of the transaction happens, or none of it. A crash halfway leaves no trace.
- **Consistency.** The transaction moves the database from one valid state to another. The database enforces declared rules (NOT NULL, foreign keys, CHECK constraints); the application must not break invariants such as "money is neither created nor destroyed".
- **Isolation.** Concurrent transactions do not see each other's partial work. Ideally the result equals some order of running them one at a time (serialisability).
- **Durability.** Once the database says "committed", the change survives a crash or power cut.

**How atomicity and durability work.** Before changing data pages, the database writes a record of the change to a log and forces it to disk with fsync. A **write-ahead log (WAL)** records new values; on restart, the database replays committed changes and ignores uncommitted ones. A **rollback journal** (SQLite's default) saves old values first; on restart, it restores them for any transaction that did not commit. Either way, a commit becomes real at one moment: when one record reaches disk.

**Isolation anomalies.** Weaker isolation is faster, and allows these anomalies:

| Anomaly | What happens | Prevented from |
| --- | --- | --- |
| Dirty read | T2 reads T1's uncommitted write; T1 then rolls back | Read committed |
| Non-repeatable read | T1 reads a row twice and gets different values | Repeatable read |
| Lost update | T1 and T2 read, compute and write the same row; one write is lost | Repeatable read in PostgreSQL; MySQL InnoDB needs SELECT ... FOR UPDATE |
| Write skew | T1 and T2 read overlapping data, write different rows, and together break a rule (two doctors both go off call) | Serialisable |

PostgreSQL defaults to read committed and MySQL InnoDB to repeatable read. SQLite is always serialisable because it allows only one writer at a time.

**The read-modify-write trap.** The lost update in 4.1 happens when an application reads a value in one statement, computes in application code, and writes in another statement, with no transaction spanning all three. The database sees two harmless statements per client and cannot protect what it cannot see. Three fixes:

1. **Do the arithmetic in the database:** `UPDATE accounts SET balance = balance + 10`. One statement, atomic.
2. **Put the read and write in one transaction** with enough isolation. The database then detects the conflict and makes one client wait or fail, and that client retries.
3. **Lock the row on read:** `SELECT ... FOR UPDATE` in PostgreSQL and MySQL, or `BEGIN IMMEDIATE` in SQLite, which takes the write lock at the start.

*Diagram: Read-modify-write without a transaction loses a deposit (two deposits of 10, interleaved, no transaction)*

Each client's read and write are separate statements, so the database cannot tell that client 2's write depends on a value that changed after it read.

### 4.4 Worked example

From here on, amounts are in thousands of shillings. The savings and loan accounts each start at 100. Two clients each deposit 10 into the savings account, interleaved: client 1 reads, client 2 reads, client 1 writes, client 2 writes.

| Approach | c1 reads | c2 reads | c1 writes | c2 writes | Savings end at |
| --- | --- | --- | --- | --- | --- |
| No transaction | 100 | 100 | 110 | 110 | 110 (one deposit lost) |
| Transaction (BEGIN) | 100 | 100 | Refused: c2 holds a read lock; c1 rolls back | 110 | 120 after c1 retries |
| BEGIN IMMEDIATE | 100 | Refused: c1 holds the write lock | 110 | 120 on c2's retry | 120 |
| `balance = balance + 10` | n/a | n/a | 110 | 120 | 120 |

The second and third rows are both correct, but the work moves to the application: it must catch the "database is locked" error and retry the whole transaction.

### 4.5 Trade-offs in practice

- **Isolation costs throughput.** Serialisable isolation means more waiting and more retries. Most applications run at read committed and fix specific hot spots with atomic updates or row locks.
- **Keep transactions short.** A transaction that holds locks while it calls an external API blocks everyone else. Gather the data first, then open the transaction, write and commit.
- **Durability has a price per commit.** Each fsync takes 0.1 to 10 ms depending on the disk. Batching commits (group commit) raises throughput at the cost of latency, the trade-off from Chapter 2.
- **Transactions stop at the database boundary.** Moving money between two services, each with its own database, needs a saga (Chapter 27) or an outbox (Chapter 44), not an ACID transaction.

### 4.6 Common mistakes

- **Autocommit by accident.** Many drivers commit each statement on its own unless you open a transaction. Two statements are then two transactions.
- **Read-modify-write in application code.** The most common source of lost updates. Prefer atomic SQL updates.
- **Not retrying on serialisation failures.** A serialisable database will abort some transactions. Code that does not retry turns correctness into errors for users.
- **Assuming "repeatable read" means serialisable.** It does not prevent write skew in PostgreSQL or MySQL.
- **Storing money as floating point.** 0.1 + 0.2 is not 0.3 in binary floating point. Store whole numbers of the smallest unit, such as shillings (Chapter 32).

### 4.7 The lab: crash a bank transfer in SQLite, and cause a lost update

**Goal.** Use a real SQLite database to show a crashed transfer destroying money and a transaction preventing it, then cause a lost update and prevent it three ways.

**Setup.** Python 3.11 or later; `sqlite3` is in the standard library. The full file is `labs/ch04_acid_transactions/acid_lab.py` in the companion repository. Connections are opened with `isolation_level=None`, so Python's driver does not open transactions for you and every BEGIN and COMMIT in the code is explicit.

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

Part B, the deposits. Each client reads and writes in separate steps so that the lab can interleave two clients by hand. `timeout=0` makes SQLite report a lock conflict at once instead of waiting.

```python
class Client:
    def __init__(self, path, begin=None):
        self.db = sqlite3.connect(path, isolation_level=None, timeout=0)
        self.begin = begin              # None, "BEGIN" or "BEGIN IMMEDIATE"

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

**Steps.**

1. Run `python -m labs.ch04_acid_transactions.acid_lab`.
2. In Part A, check the total of both balances in each row. Which row breaks the invariant?
3. In Part B, read the step log for each approach. Find the exact step where SQLite refused a client, and explain which lock caused it.
4. Rerun Part B in write-ahead-log mode: add `--wal`. Does c1's write still fail, or does c2's? Readers no longer block the writer in WAL mode, so the conflict moves; find where.
5. Make the crash real: run the transfer in a child process (`multiprocessing`) and kill it with `os._exit(1)` between the two updates. Confirm the result matches Part A.

**Results to expect.**

| Part A: transfer 30 from savings to loan, crash midway | Savings | Loan | Total |
| --- | --- | --- | --- |
| Without a transaction | 70 | 100 | 170 |
| With a transaction | 100 | 100 | 200 |
| No crash, with a transaction | 70 | 130 | 200 |

| Part B: two deposits of 10 into savings | Step log | Savings |
| --- | --- | --- |
| No transaction | all four steps ok | 110 |
| BEGIN | c1 write: database is locked; c2 write ok; c1 retry ok | 120 |
| BEGIN IMMEDIATE | c2 read: database is locked; c1 write ok; c2 retry ok | 120 |
| Atomic UPDATE | n/a | 120 |

Without a transaction, the crash lost 30,000 shillings. With a transaction, SQLite rolled the debit back. In Part B, only the approach with no transaction lost a deposit. Both transactional approaches were correct because SQLite refused the conflicting client, which then retried. Plain BEGIN refused at the write, after both clients had read; BEGIN IMMEDIATE refused earlier, at the second client's BEGIN.

**Check your work.**

- [ ] My Part A totals are 170, 200 and 200.
- [ ] I can explain why the no-transaction deposit lost 10 even though SQLite is serialisable.
- [ ] I can say which lock (shared read lock or reserved write lock) refused the client in each transactional row.
- [ ] I completed step 4 and can say where the conflict appears in WAL mode.

### 4.8 Exercises and review questions

**Recall**

1. Which ACID property does a write-ahead log provide, and how?
2. Give an example of write skew with two doctors and an on-call rule.
3. Why is `UPDATE ... SET balance = balance + 10` safe when read-then-write is not?

**Extend the lab**

4. Add a CHECK constraint `balance >= 0` and try to transfer 150 out of savings. What does the transaction do?
5. Run 4 threads, each making 1,000 deposits of 1 using read-modify-write without a transaction. How many deposits are lost? Repeat with atomic updates.
6. Implement the two-doctors write skew in SQLite. Can you make it happen? Why or why not?

**Interview question**

7. "Users report that their airtime bonus-points balance sometimes comes out too low after two airtime purchases at the same moment. The code reads the balance, adds points and saves it. Explain the bug and give two fixes, with the trade-offs of each."

### 4.9 Summary and further reading

- A transaction is all or nothing; a crash midway leaves no trace.
- Logs (write-ahead or rollback journal) plus fsync give atomicity and durability.
- Weaker isolation levels allow named anomalies; know which ones your database's default permits.
- Lost updates come from read-modify-write split across statements; fix them with atomic updates, transactions with retries, or row locks.
- Transactions end at the database boundary; across services you need sagas or an outbox.

Further reading: Martin Kleppmann, *Designing Data-Intensive Applications*, O'Reilly, 2017, the chapter on transactions. Hal Berenson et al., "A Critique of ANSI SQL Isolation Levels", SIGMOD, 1995. The SQLite documentation on locking and on WAL mode.

## Chapter 5: Rate limiting

*Needs: Chapter 2. Time: about 1.5 hours to read, 1 hour for the lab.*

### 5.1 The problem

A bulk SMS gateway lets schools send fee reminders to parents, and limits each school to 10 messages a second so that one school cannot crowd out the rest. The team implements it the obvious way: count messages per calendar second, and reset the count when the second changes. A school's batch job sends 10 messages at 12:00:00.95 and 10 more at 12:00:01.05. All 20 are accepted within a tenth of a second, double the promised rate, at exactly the moment the gateway is busiest.

Rate limiting protects a service from overload, enforces fair use between customers, and controls cost. This chapter compares the five standard algorithms on exactly this kind of burst.

### 5.2 Learning goals

By the end of this chapter you will be able to:

- explain why services rate-limit, and where in a system the limiter sits;
- implement fixed window, sliding log, sliding window counter, token bucket and leaky bucket;
- predict how each behaves at a window boundary;
- choose an algorithm from the trade-off between accuracy, memory and burst tolerance;
- describe the response a limited client should receive and how it should react.

### 5.3 Core ideas

Every algorithm below enforces "L requests per window W". They differ in what they remember and how strictly they hold the line.

**Fixed window counter.** Divide time into windows (each whole second), count requests in the current window, reject when the count reaches L. One integer per client. Its flaw is the boundary: L requests at the end of one window and L at the start of the next are 2L in a very short span.

**Sliding log.** Keep the timestamp of every accepted request. To decide, drop timestamps older than W and compare the count with L. Exact for any span of length W, but memory grows with L per client: a limit of 10,000 an hour stores up to 10,000 timestamps per client.

**Sliding window counter.** Keep only two counters: the current and the previous fixed window. Estimate the count in the last W seconds by weighting the previous window by how much of it still overlaps:

```latex
\text{estimate} = \text{previous} \times (1 - f) + \text{current}
```

where f is how far we are into the current window (0 to 1). It assumes the previous window's requests were spread evenly. Cloudflare reported that with this approximation on its real traffic, only 0.003% of requests were wrongly allowed or limited, at the memory cost of two integers.

**Token bucket.** A bucket holds up to B tokens and refills at L/W tokens per second. Each request takes one token; with no token, it is rejected. A full bucket allows a burst of B at once, then the long-run rate settles at L/W. Storage is two numbers: tokens and the last refill time. AWS API Gateway, for example, throttles with a token bucket: its "rate" setting is the refill rate and its "burst" setting is the bucket's capacity.

**Leaky bucket.** Requests join a queue of size B that drains at a constant L/W per second. The queue absorbs bursts, and the backend sees a perfectly steady rate, at the cost of added delay for queued requests. With a queue of zero it becomes a strict spacer: at most one request every W/L seconds.

**Where limiters sit.** Usually in the API gateway (Chapter 25) or a shared store such as Redis, so every server sees the same counts. A limiter on each server separately allows L times the number of servers. Chapter 37 builds a distributed limiter.

**What the client sees.** HTTP 429 Too Many Requests with a `Retry-After` header. Well-behaved clients wait that long, with jitter (Chapter 11). Many APIs also send `RateLimit-Limit` and `RateLimit-Remaining` so clients can slow down before they hit the wall.

*Diagram: A token bucket allows bursts up to its capacity, then the refill rate (token bucket · refill, take, allow or reject)*

The bucket's capacity B sets the largest burst; the refill rate sets the long-run limit. Every other algorithm in this chapter answers the same question, "allow this request?", with different memory.

### 5.4 Worked example

Limit: 10 per second. Ten requests arrive at 0.95 s and ten more at 1.05 s.

| Algorithm | Accepted at 0.95 s | Accepted at 1.05 s | Why |
| --- | --- | --- | --- |
| Fixed window | 10 | 10 | 1.05 s is a new window; the count resets to 0 |
| Sliding log | 10 | 0 | All 10 earlier timestamps are within the last second |
| Sliding window counter | 10 | 1 | At 1.05 s, f = 0.05: estimate = 10 × 0.95 + 0 = 9.5, so one more fits |
| Token bucket (B = 10) | 10 | 1 | 0.1 s of refill at 10/s gives 1 token |
| Leaky bucket (queue 10) | 10 queued | 1 queued | One request has drained by 1.05 s, freeing one place |

Only the fixed window lets 20 requests through in 0.1 s. The other four stay at or near the limit.

### 5.5 Trade-offs in practice

| Algorithm | Memory per client | Accuracy at boundaries | Allows bursts | Adds delay |
| --- | --- | --- | --- | --- |
| Fixed window | 1 counter | Poor: up to 2L | Yes, at boundaries | No |
| Sliding log | Up to L timestamps | Exact | No | No |
| Sliding window counter | 2 counters | Close | Slightly | No |
| Token bucket | 2 numbers | Good | Yes, up to B, by design | No |
| Leaky bucket | Queue of B | Exact output rate | Absorbed in the queue | Yes |

- **Token bucket** is the usual default for public APIs: cheap, and it allows short bursts that real clients produce.
- **Sliding window counter** suits per-minute or per-hour quotas where a sliding log would hold too many timestamps.
- **Leaky bucket** fits when the downstream needs a steady rate, such as handing messages to a mobile network's SMS centre that throttles you.
- **Fixed window** is acceptable only where a brief double rate is harmless, such as daily quotas.

### 5.6 Common mistakes

- **Per-server limits behind a load balancer.** Ten servers each allowing 10/s allow 100/s in total.
- **Read-then-increment races.** Two servers read the count 9 from Redis and both allow. Use an atomic increment or a Lua script (the lost update from Chapter 4 again).
- **Rejecting with 500 or 503.** Clients treat these as server faults and retry immediately. Send 429 with Retry-After.
- **Limiting by IP only.** Many users share one IP behind a corporate proxy or mobile carrier. Limit by API key or account where you can.

### 5.7 The lab: race five algorithms through a boundary burst

**Goal.** Implement the five algorithms, send each the same traffic (a burst across the 1-second boundary, then a steady 5 requests per second), and measure how many requests each accepts in its worst 1-second span.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch05_rate_limiting/rate_limit_lab.py` in the companion repository. Every limiter has one method, `allow(t)`, which takes a time in seconds and returns True or False.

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

**Steps.**

1. Run `python -m labs.ch05_rate_limiting.rate_limit_lab`.
2. Confirm that only the fixed window exceeds 10 in any 1-second span, and by how much.
3. Explain why the token bucket accepted 11 of the burst, not 10.
4. Give both buckets a capacity of 20: add `--bucket-capacity 20`. What is the token bucket's worst 1-second span now, and is that acceptable? Why does the leaky bucket still deliver at most 10 a second?
5. See how long messages wait in the leaky bucket: add `--show-waits`. What is the longest wait?
6. Write your own traffic: 100 messages spread evenly over 10 seconds (exactly 10 per second). Which algorithms reject any of them, and why?

**Results to expect.**

| Algorithm | Accepted (of 60) | Accepted from the burst (of 20) | Most in any 1-second span |
| --- | --- | --- | --- |
| Fixed window | 60 | 20 | 20 |
| Sliding log | 50 | 10 | 10 |
| Sliding window counter | 51 | 11 | 11 |
| Token bucket | 51 | 11 | 11 |
| Leaky bucket | 51 | 11 | 10 (as seen by the backend) |

Every algorithm accepts all 40 steady requests. They differ only on the burst. The fixed window doubles the limit; the sliding log holds it exactly; the other three allow one extra request because of refill or overlap weighting, while the leaky bucket delivers it later so that the backend never sees more than 10 in a second.

**Check your work.**

- [ ] My table matches.
- [ ] I can explain the sliding window counter's 11th request using the formula in 5.3.
- [ ] In step 4 I found that a larger bucket raises the worst span to about 20.
- [ ] I can say which algorithm I would put in front of a payment API and why.

### 5.8 Exercises and review questions

**Recall**

1. A sliding log enforces 1,000 requests per hour. How many timestamps might it store per client?
2. What does a token bucket's capacity control, and what does its refill rate control?
3. Why should a rate-limited response be 429 rather than 503?

**Extend the lab**

4. Implement a distributed fixed window using a dictionary standing in for Redis, shared by 3 "servers" in threads. Show the race with a non-atomic read then write, then fix it with a lock.
5. Add per-client limits: 3 schools, one sending 50 messages a second. Show that the other two are unaffected.
6. Implement the Generic Cell Rate Algorithm (GCRA), which stores one timestamp per client. Compare it with the token bucket on the lab traffic.

**Interview question**

7. "Design rate limiting for an SMS gateway with 1 million sender accounts, a limit of 100 messages per minute per account, and 50 gateway servers. Where is the state, what algorithm, and what happens if the state store goes down?"

### 5.9 Summary and further reading

- Fixed windows are cheap but allow double the limit at boundaries.
- Sliding logs are exact but cost memory proportional to the limit.
- Sliding window counters approximate the log with two integers.
- Token buckets allow controlled bursts and are the common default; leaky buckets smooth output.
- Limit centrally, increment atomically, and answer with 429 and Retry-After.

Further reading: Cloudflare engineering blog, "How we built rate limiting capable of scaling to millions of domains", 2017. Stripe engineering blog, "Scaling your API with rate limiters", 2017. IETF draft "RateLimit header fields for HTTP".

## Chapter 6: API design

*Needs: Chapter 4 (atomicity). You should know what an HTTP request and response look like. Time: about 2 hours to read, 1.5 hours for the lab.*

### 6.1 The problem

A parent pays 50,000 shillings of school fees from a mobile app. The request reaches the server and her mobile-money wallet is debited, but the phone loses signal before the response arrives. The app sees a timeout and does what any sensible client does: it retries. She pays twice.

In the same app, the school bursar scrolls through the fee-payment history, 10 at a time. While she reads page 1, three new payments arrive. Page 2 now starts three items earlier, and she sees three payments twice.

Both bugs come from API design, not from the code behind it. This chapter shows how to design an API that is safe to retry and stable to page through.

### 6.2 Learning goals

By the end of this chapter you will be able to:

- design resource URLs and choose HTTP methods and status codes correctly;
- explain which HTTP methods are idempotent, and why POST is the dangerous one;
- implement idempotency keys that make POST safe to retry;
- explain why offset pagination breaks under concurrent writes, and implement cursor pagination;
- build and test a real HTTP API with both features.

### 6.3 Core ideas

**Resources and methods.** A REST API names things (nouns) in URLs and uses HTTP methods as verbs: `GET /payments` lists, `POST /payments` creates, `GET /payments/42` reads one, `PATCH /payments/42` changes part of it, `DELETE /payments/42` removes it. Plural nouns and no verbs in paths (`/payments`, not `/createPayment`) keep an API predictable.

**Status codes carry meaning that clients act on.**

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

**Idempotency keys.** The client generates a unique key (a UUID) for each logical operation and sends it in a header, `Idempotency-Key`. The server stores the key with the response the first time. If the same key arrives again, the server returns the stored response without repeating the side effect. Three rules make it correct:

1. Check for the key and perform the side effect atomically, so that two concurrent retries cannot both charge.
2. If the same key arrives with a *different* body, reject it with 422: it is a client bug, not a retry.
3. Keep keys for long enough to cover retries (Stripe may remove keys once they are at least 24 hours old), then expire them.

**Pagination.** Offset pagination (`?offset=20&limit=10`) asks for "items 21 to 30 of the list as it is now". If items are inserted or deleted between pages, everything shifts and the client sees duplicates or misses items. It is also slow on deep pages, because the database must count past every skipped row.

**Cursor (keyset) pagination** asks for "the next 10 items after the last one I saw". The server returns an opaque `next_cursor` that encodes the last item's sort key, here its id. New inserts cannot shift a position that is defined by a key, not a count. The query is `WHERE id < :last_id ORDER BY id DESC LIMIT 10`, which an index answers in constant time at any depth.

*Diagram: An idempotency key turns a retry into a replay, not a second debit (POST with an idempotency key · three outcomes)*

Only a new key reaches the charge, and the charge and the stored key commit together, so a crash cannot leave one without the other.

### 6.4 Worked example

There are 25 payments, newest first (ids 25 down to 1). A client reads 10 per page. After page 1, three new payments (26, 27, 28) arrive.

|  | Offset pagination | Cursor pagination |
| --- | --- | --- |
| Page 1 | ids 25 to 16 | ids 25 to 16; cursor = "after 16" |
| 3 inserts | the list is now 28 to 1 | no effect on the cursor |
| Page 2 | offset 10 of the new list: ids 18 to 9 | ids below 16: 15 to 6 |
| Duplicates | 18, 17, 16 seen twice | none |

The offset client sees three items twice. If three items had been *deleted* instead, it would have skipped three items it never saw, which is worse because nothing looks wrong.

### 6.5 Trade-offs in practice

- **Cursors cannot jump to page 50.** If users need "go to page N", offset is the only simple option. Feeds, logs and APIs rarely need it.
- **Cursors must be opaque.** Encode them (base64 JSON, or signed) so that clients do not build them by hand and you can change what they contain later.
- **The idempotency store is a new dependency.** It must be as durable as the side effect it guards; keep it in the same database transaction as the payment when you can.
- **Version the API from day one.** A path prefix (`/v1/`) or a date header lets you change response shapes without breaking old clients.
- **Errors should be machine-readable.** A consistent error body (RFC 9457, "problem details") with a stable error code lets clients act without parsing English.

### 6.6 Common mistakes

- **Using 200 for errors** with `{"success": false}` in the body. Proxies, retries and monitoring all rely on the status code.
- **Retrying POST without a key.** Every retry layer (the app, a proxy, a gateway) multiplies the risk of a double charge.
- **Storing the key after the side effect, outside a transaction.** A crash between the two leaves the charge done and the key missing, so the retry charges again.
- **Exposing database offsets or ids as cursors** that clients can tamper with.

### 6.7 The lab: build a real HTTP API with idempotency keys and cursors

**Goal.** Run a real HTTP server on your machine, show that retries with the same idempotency key charge once, then page through a list while new items arrive, with offsets and with cursors.

**Setup.** Python 3.11 or later, standard library only (`http.server`, `urllib`). The full file is `labs/ch06_api_design/api_lab.py` in the companion repository. The server listens on a free local port and runs in a background thread; the lab talks to it over real HTTP.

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

**Steps.**

1. Run `python -m labs.ch06_api_design.api_lab`.
2. In Part A, check that the retry returned the same payment id and the header `Idempotent-Replayed: true`, and that the wallet was debited once.
3. In Part B, compare the duplicates for offset and cursor paging, and match them to the worked example.
4. Run with `--serve`: the server starts, prints its address and two example `curl` commands, and waits until you press Enter. From another terminal, try a POST with no key, with a key, and with a reused key and a new amount.
5. Run `python -m labs.ch06_api_design.api_lab --race 20`. Part C sends the same key from 20 clients at once, first to the server above and then to a broken copy that checks the key, waits 200 ms (as if calling a slow wallet service) and only then charges. How many debits happen on each?
6. Run with `--change delete`: Part B now deletes the three newest payments after page 1. What does each paging method miss?

**Results to expect.**

| Part A request | Status | Response |
| --- | --- | --- |
| First request, key k-1, UGX 50,000 | 201 | payment id 1 |
| Retry, same key, same body | 201 | payment id 1, replayed |
| Same key, UGX 90,000 | 422 | key reused with a different body |
| No key | 400 | Idempotency-Key header required |

Wallets debited: 1.

| Part B | Items read | Duplicates | Missed from the original 25 |
| --- | --- | --- | --- |
| Offset | 28 | 3 | none |
| Cursor | 25 | 0 | none |

| Option run | Result |
| --- | --- |
| `--race 20` | with the lock: wallet debited 1 time; check, then charge: 20 times |
| `--change delete` | offset: read 22 items, missed payments 13, 14 and 15; cursor: missed none |

**Check your work.**

- [ ] The wallet was debited exactly once in Part A.
- [ ] Offset paging read 3 duplicates and cursor paging read none.
- [ ] In step 5, the broken server debited the wallet 20 times and the locked one once.
- [ ] I can explain why the key must be stored in the same atomic step as the charge.

### 6.8 Exercises and review questions

**Recall**

1. Which of GET, POST, PUT, PATCH and DELETE are idempotent by definition?
2. Why can a client not tell a lost request from a lost response?
3. Why is offset pagination slow on page 10,000?

**Extend the lab**

4. Add expiry: forget idempotency keys after 24 hours (use a fake clock). What should happen to a retry that arrives after expiry?
5. Store payments and keys in SQLite (Chapter 4) in one transaction, and show that a crash between the charge and the key write cannot cause a double charge.
6. Add `GET /payments?created_after=...` with cursor paging sorted by (created\_at, id). Why does the cursor need both fields?

**Interview question**

7. "Design the API for a boda-boda app's 'request a ride' endpoint. Mobile networks are unreliable and users tap the button repeatedly. How do you make sure each tap sequence creates at most one ride?"

### 6.9 Summary and further reading

- Status codes tell clients whether to retry; use them precisely.
- GET, PUT and DELETE are idempotent; POST needs idempotency keys.
- Check the key and perform the side effect atomically; reject a reused key with a different body.
- Offset pagination shifts under concurrent writes; cursors anchored on a key do not.
- Make cursors opaque, version the API, and return machine-readable errors.

Further reading: Stripe API documentation, "Idempotent requests". RFC 9110, *HTTP Semantics*, sections on methods and status codes. RFC 9457, *Problem Details for HTTP APIs*.

## Chapter 7: Strong vs eventual consistency

*Needs: Chapter 3. Time: about 2 hours to read, 1 hour for the lab.*

### 7.1 The problem

A trader updates the price of a 100 kg bag of maize in a market-price app. The app says "saved", and the page reloads showing the old price. She saves again. Same result. A few seconds later the new price appears.

The write went to one replica of the price store and was copied to the others in the background. The reload read from a replica that had not caught up yet. Nothing was broken: the system was *eventually* consistent, and the user read during the gap. This chapter measures that gap and shows how quorums close it.

### 7.2 Learning goals

By the end of this chapter you will be able to:

- define strong consistency (linearisability), eventual consistency and the session guarantees between them;
- explain replication lag and why it causes stale reads;
- choose N, R and W for a quorum system, and explain why R + W > N prevents stale reads;
- explain how gossip spreads updates and why it takes about log N rounds;
- measure stale-read rates and write latency for different quorum settings.

### 7.3 Core ideas

**A spectrum, not a switch.**

- **Strong consistency (linearisability).** Once a write is acknowledged, every later read sees it, as if there were one copy.
- **Eventual consistency.** If writes stop, all replicas eventually hold the same value. Until then, reads may return old values. It promises nothing about *when*.
- **Session guarantees** sit between them. *Read-your-writes*: a user always sees her own writes. *Monotonic reads*: a user never sees time go backwards (a newer value, then an older one). These cover most user-facing complaints at far lower cost than strong consistency.

**Replication lag.** In leader-follower or leaderless replication, a write reaches replicas at different times. The lag is usually milliseconds but grows to seconds or minutes under load, during network trouble, or after a replica restarts. A read that lands on a lagging replica is *stale*.

**Quorums.** Leaderless stores (Dynamo, Cassandra, Riak) keep N copies of each key. A write is acknowledged once W replicas have stored it; a read asks R replicas and returns the newest version among their answers.

```latex
R + W > N \implies \text{every read set overlaps every acknowledged write set}
```

If any R replicas and any W replicas must share at least one member, the read always reaches at least one replica holding the latest acknowledged write. With N = 3, the common choice is W = 2 and R = 2.

Quorums trade latency for freshness. A write must wait for the W-th fastest replica, and a read for the R-th fastest. W = 1 and R = 1 is fastest and stalest.

**Limits of quorums.** R + W > N closes the gap in the simple model this chapter uses. Real systems have edge cases: a write that fails after reaching fewer than W replicas may still be visible on some, and "sloppy quorums" during failures (Chapter 41) write to stand-in nodes outside the usual N. Linearisable reads need extra mechanisms such as read repair before returning, or a consensus protocol.

**Gossip.** How do replicas, or the nodes of a large cluster, learn about changes without a central coordinator? In each round, every node that knows an update tells one random other node. The number of informed nodes roughly doubles each round until most know, then the last few are found slowly. The expected number of rounds to reach all N nodes is about:

```latex
\log_2 N + \ln N
```

That is about 23 rounds for 10,000 nodes. Cassandra and Consul use gossip for membership and failure detection.

*Diagram: With R + W > N, every read set shares a replica with every write set (N = 3, W = 2, R = 2 · one example of the overlap)*

This is one pair of sets. Try any other two replicas for the write and any two for the read: they always share one, and that replica returns the latest acknowledged version.

### 7.4 Worked example

N = 3 replicas, mean replication delay 50 ms, a new version every 10 ms.

| Setting | Overlap guaranteed? | Effect |
| --- | --- | --- |
| W = 1, R = 1 | No (1 + 1 = 2, not > 3) | Fast writes, many stale reads |
| W = 2, R = 1 | No (3, not > 3) | Writes wait for 2; a read of 1 replica can still miss |
| W = 2, R = 2 | Yes (4 > 3) | Every read finds the latest acknowledged version |
| W = 3, R = 1 | Yes | Slow writes (wait for the slowest replica); fast reads |
| W = 1, R = 3 | Yes | Fast writes; slow reads |

With exponential delays of mean 50 ms, the expected wait for the fastest of 3 replicas is 50/3 ≈ 17 ms, for the second fastest 17 + 25 = 42 ms, and for the slowest 42 + 50 = 92 ms. Those are means; the lab measures the medians.

### 7.5 Trade-offs in practice

- **Choose per operation.** Cassandra and DynamoDB let you choose the consistency level per request. Use quorum (or strongly consistent) reads where staleness causes harm (balances, permissions), and fast reads elsewhere (feeds, view counts).
- **Read-your-writes cheaply.** Route a user's reads to the leader for a few seconds after she writes, or carry the version she wrote in her session and wait for a replica that has it.
- **Geography multiplies latency.** A quorum across three regions waits for a cross-region round trip of 50 to 150 ms. Many systems keep quorums inside one region and replicate between regions asynchronously.
- **Gossip is slow but robust.** It needs no coordinator and survives node failures, at the cost of seconds of propagation in large clusters.

### 7.6 Common mistakes

- **Reading from replicas behind a load balancer without thinking.** Two requests from one user can hit replicas at different lags and see time go backwards.
- **W = N for safety.** One slow or dead replica then blocks every write.
- **Treating R + W > N as linearisability.** It prevents stale reads in the simple case, not every anomaly.
- **Measuring lag only on average.** The tail of replication lag (p99) decides how many users see stale data.

### 7.7 The lab: measure stale reads, quorums and gossip

**Goal.** Simulate three replicas receiving a stream of writes with random replication delays, measure the stale-read rate and write latency for six (R, W) settings, then measure how many gossip rounds it takes to reach every node.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch07_consistency/consistency_lab.py` in the companion repository. Version k is written at time k × 10 ms and reaches each replica after its own random delay (exponential, mean 50 ms). A replica always keeps the highest version it has received. A write is acknowledged when W replicas have it. A read at a random time picks R replicas at random and returns the newest version among them. It is stale if that version is older than the newest acknowledged write.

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

**Steps.**

1. Run `python -m labs.ch07_consistency.consistency_lab`.
2. Check that every row with R + W > N shows 0.00% stale reads.
3. Compare (W = 2, R = 1) with (W = 1, R = 2): both touch more than one replica, so why does one leave fewer stale reads than the other?
4. Compare the write medians with the expected means in 7.4. Why are medians a little lower than means?
5. Make replication four times slower: add `--mean-lag-ms 200`. Which rows change, and which stay at zero?
6. In Part B, check how close the gossip rounds are to log₂ N + ln N.

**Results to expect.**

| R | W | R + W > N | Stale reads | Write latency p50 (ms) |
| --- | --- | --- | --- | --- |
| 1 | 1 | No | 55.41% | 11.9 |
| 1 | 2 | No | 18.05% | 34.4 |
| 2 | 1 | No | 23.63% | 11.9 |
| 2 | 2 | Yes | 0.00% | 34.4 |
| 1 | 3 | Yes | 0.00% | 79.8 |
| 3 | 1 | Yes | 0.00% | 11.9 |

| Nodes | Gossip rounds (mean of 20) | log₂ N + ln N |
| --- | --- | --- |
| 10 | 6.5 | 5.6 |
| 100 | 12.8 | 11.2 |
| 1,000 | 18.0 | 16.9 |
| 10,000 | 23.1 | 22.5 |

With writes every 10 ms and 50 ms of lag, reading one replica after a one-replica write is stale more than half the time. Every overlapping setting removes stale reads entirely; they differ only in who pays the latency. The gossip rounds track the formula closely and grow by only about 5 rounds for each tenfold increase in cluster size.

**Check your work.**

- [ ] All three overlapping rows show 0.00% stale reads.
- [ ] I can explain why W = 3 has a much higher write latency than W = 2.
- [ ] In step 5, the overlapping rows stayed at zero stale reads while their write latency roughly quadrupled, and I can explain why one non-overlapping row (R = 1, W = 2) got slightly better rather than worse.
- [ ] My gossip rounds for 10,000 nodes are between 21 and 26.

### 7.8 Exercises and review questions

**Recall**

1. With N = 5, list every (R, W) pair with R + W > N and W ≤ 3.
2. What is the difference between read-your-writes and linearisability?
3. Why does gossip slow down at the end, when almost every node is informed?

**Extend the lab**

4. Add read repair: when a quorum read sees an older version on one replica, write the newest version back to it. Measure how this changes staleness for later R = 1 reads.
5. Implement read-your-writes for R = 1: a client remembers the version it last wrote and retries the read on another replica if it gets an older one. Measure the extra read latency.
6. Implement push-pull gossip (informed nodes push, uninformed nodes also ask a random node). Compare the rounds needed with push only.

**Interview question**

7. "A market-price app shows how many traders viewed each price, and lets each trader choose who may see her phone number. Both are stored in a replicated store with N = 3. What R and W would you choose for each, and why?"

### 7.9 Summary and further reading

- Eventual consistency promises convergence, not freshness; replication lag causes stale reads.
- Session guarantees such as read-your-writes fix most user-facing staleness cheaply.
- With N replicas, R + W > N makes every read overlap every acknowledged write.
- Quorums move latency between reads and writes; W = N makes one slow replica block all writes.
- Gossip reaches N nodes in about log₂ N + ln N rounds without any coordinator.

Further reading: Giuseppe DeCandia et al., "Dynamo: Amazon's highly available key-value store", SOSP, 2007. Werner Vogels, "Eventually consistent", *Communications of the ACM*, 2009. Alan Demers et al., "Epidemic algorithms for replicated database maintenance", PODC, 1987.

## Chapter 8: Distributed tracing

*Needs: Chapter 2. Time: about 1.5 hours to read, 1 hour for the lab.*

### 8.1 The problem

Buying a prepaid electricity token with mobile money takes 412 ms, and the target is 250 ms. Five teams own the five services a purchase touches: login, the meter lookup, the tariff, payment and fraud checks. Each team's dashboard shows its own service as fast. Each team suspects another.

Logs do not settle it: each service logs its own work, with its own clock, and nothing ties one request's log lines together across services. Distributed tracing does. It records the path of one request through every service, with timings, so that you can see where the 412 ms went.

### 8.2 Learning goals

By the end of this chapter you will be able to:

- explain traces, spans, parent-child links and context propagation;
- read a trace waterfall and tell sequential work from parallel work;
- find the critical path of a request and the span that dominates it;
- compute a span's self time and explain why total time misleads;
- compare head-based and tail-based sampling and choose between them.

### 8.3 Core ideas

**Traces and spans.** A **trace** is the record of one request. It is made of **spans**: one span per unit of work (an HTTP handler, a database query, a call to another service), each with a name, a start time, an end time and a parent. The spans form a tree whose root is the first service the request reached.

**Context propagation.** When service A calls service B, it passes the trace id and its own span id in a header. The W3C standard header is `traceparent`. B creates its spans as children of A's span. If any service in the chain drops the header, the trace breaks into pieces. OpenTelemetry is the common open-source toolkit that does this for most languages and frameworks.

**The waterfall.** Drawing each span as a bar on a shared time axis, indented under its parent, gives a waterfall. Bars that overlap ran in parallel; bars that follow each other ran in sequence.

**Total time and self time.** A span's *total* time includes its children. Its *self* time is the part not covered by any child: the work the span did itself, or time it spent waiting on something that was not traced. A gateway span with a total of 412 ms may have a self time of only 15 ms.

**The critical path.** A parent finishes only after the children it waits for. To find them, walk back from the parent's end: take the child that finished last, then the child that finished last *before that one started*, and so on. Children that overlap a chosen child ran alongside it and are skipped. Repeat inside every chosen child. The spans you collect are the **critical path**: the spans that set the request's latency. Speeding up a span *off* the critical path does not make the request faster; speeding up one *on* it does. The rule assumes each parent waits on its children; a parent's own work between and after them shows up as its self time.

**Sampling.** Tracing every request is expensive at scale: storage, network and CPU. Systems keep only some traces.

- **Head-based sampling** decides at the first span, before anything is known about the request: "keep 1% of traces". It is cheap and simple, and it throws away most of the rare, interesting traces: errors and slow requests.
- **Tail-based sampling** buffers each trace until it completes, then decides: keep every error, every trace slower than a threshold, and a small random share of the rest. It keeps what you need for debugging but needs a collector that holds whole traces in memory for a few seconds.

*Diagram: Only auth is off the critical path: the other spans ran one after another (token-purchase trace as a tree · critical path highlighted)*

The same spans as the table in 8.4, drawn as a tree. The meter lookup, the tariff quote and payment ran one after another, and inside payment, the fraud score then the mobile-money debit; auth ran alongside the meter lookup and finished first, so it is the only span the request did not wait for.

### 8.4 Worked example

The token-purchase trace in the lab:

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

### 8.5 Trade-offs in practice

- **Sampling rate vs cost.** At 10,000 requests a second with 20 spans each, tracing everything means 200,000 spans a second to store. Tail sampling keeps cost close to a 1-2% head sample while keeping all errors.
- **Tail sampling needs whole traces in one place.** All spans of a trace must reach the same collector, which needs routing by trace id and enough memory to buffer recent traces.
- **Instrumentation depth.** Auto-instrumentation covers HTTP, gRPC and database clients. Business steps ("apply promotions") need manual spans, or they show up only as unexplained self time.
- **Traces, metrics and logs work together.** Metrics tell you *that* p99 rose; traces tell you *where*; logs tell you *why*. Link them by trace id.

### 8.6 Common mistakes

- **Optimising the biggest span instead of the critical path.** A big span that runs in parallel with a bigger one is free.
- **Reading total time as self time.** The gateway is not slow because its span is 412 ms long.
- **Dropping context at an async boundary.** Messages on a queue (Chapter 9) need the trace context in their headers, or the trace stops at the producer.
- **Head sampling at 1% and expecting to debug rare errors.** At 0.5% errors and 1% sampling, you keep one error trace in about every 20,000 requests.

### 8.7 The lab: build a waterfall, find the bottleneck, compare sampling

**Goal.** Build a trace from spans, draw it as a text waterfall, compute self times and the critical path, then sample 10,000 synthetic traces three ways and count the errors and slow requests each keeps.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch08_distributed_tracing/tracing_lab.py` in the companion repository.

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

**Steps.**

1. Run `python -m labs.ch08_distributed_tracing.tracing_lab`.
2. In the waterfall, identify which spans ran in parallel and which in sequence.
3. Check the critical path and self times against the worked example.
4. Move `mobile_money.debit` to finish at 300 ms (and payment.collect at 304) in the code. Rerun. Is it still the bottleneck? What is the new request latency?
5. Add a span to `meter.lookup` that runs from 20 to 100 ms. What happens to the tariff quote's start time in a real system, and how much longer would the whole request take?
6. In Part C, find the head-based rate that keeps at least 50 of the 57 errors: try `--head-rate 0.5`, then higher. How many traces does it keep in total, compared with tail sampling?

**Results to expect.** The waterfall shows auth and the meter lookup overlapping at the start, then the tariff quote, then payment, which covers most of the request.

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

There are 10,000 traces, 57 of them errors; 99 are slower than the p99 of 538 ms.

| Sampling strategy | Traces kept | Errors kept (of 57) | Slow kept (of 99) |
| --- | --- | --- | --- |
| Head-based 1% | 119 | 0 | 2 |
| Head-based 10% | 1,080 | 2 | 8 |
| Tail: errors + slow + 1% | 232 | 57 | 99 |

The 1% head sample kept 119 traces and not one error. Tail sampling stored only twice as many traces and kept every error and every slow request.

**Check your work.**

- [ ] My critical path has nine spans and leaves out only auth.verify\_token.
- [ ] I can explain why the gateway's self time is 15 ms (the gaps between its children).
- [ ] In step 4, I found the new latency and whether the bottleneck moved.
- [ ] I can explain why head sampling misses errors even at 10%.

### 8.8 Exercises and review questions

**Recall**

1. What does a service need to pass to the next service so that its spans join the same trace?
2. A span has a total of 300 ms and two children of 100 ms each that ran in parallel. What is its self time?
3. Name one cost of tail-based sampling that head-based sampling does not have.

**Extend the lab**

4. Write a function that, given a trace, prints the top three spans by self time on the critical path. Test it on a trace where the slowest span is *not* on the critical path.
5. Generate traces as JSON in the OpenTelemetry format (trace id, span id, parent span id, start and end in nanoseconds) and rebuild the tree from a flat list of spans.
6. Add a "slow-endpoint" rule to tail sampling: keep 100% of traces for an endpoint whose p99 exceeds its SLO. Measure how many extra traces it keeps.

**Interview question**

7. "Our p99 token-purchase latency doubled after a release, but no service's own p99 changed much. How would you find the cause using traces?"

### 8.9 Summary and further reading

- A trace is a tree of spans joined by context passed between services.
- Self time, not total time, shows where work happens.
- The critical path, found by walking back from the end through the children each span waited for, is what sets latency.
- Head-based sampling is cheap and misses rare events; tail-based sampling keeps errors and slow traces.
- Link traces with metrics and logs by trace id.

Further reading: Benjamin Sigelman et al., "Dapper, a large-scale distributed systems tracing infrastructure", Google technical report, 2010. The W3C Trace Context recommendation. The OpenTelemetry documentation on sampling.

## Chapter 9: Synchronous vs asynchronous communication

*Needs: Chapter 2. Time: about 1.5 hours to read, 1 hour for the lab.*

### 9.1 The problem

A bus company's booking service calls an SMS provider to send the ticket before it tells the passenger "booked". One evening the SMS provider goes down for five minutes. For those five minutes, every booking fails. The company loses 600 bookings because a ticket message could not be sent at that moment.

The booking did not need the SMS to go out *now*. It needed the SMS to go out *eventually*. That difference is the difference between synchronous and asynchronous communication.

### 9.2 Learning goals

By the end of this chapter you will be able to:

- explain temporal coupling and how synchronous calls multiply failure;
- compute the availability of a chain of synchronous dependencies;
- explain how a queue decouples a producer from a consumer in time;
- size a queue for an outage and compute how long it takes to drain;
- decide which steps of a workflow should be synchronous and which asynchronous.

### 9.3 Core ideas

**Synchronous communication.** The caller sends a request and waits for the response before continuing (HTTP, gRPC). It is simple, gives an immediate answer, and couples the caller to the callee in time: if the callee is slow, the caller is slow; if the callee is down, the caller fails.

**Availability multiplies.** If a request needs services A, B and C to all succeed, synchronously, its availability is the product of theirs:

```latex
A_{\text{request}} = A_1 \times A_2 \times \dots \times A_n
```

Three services at 99.9% each give 99.7%: three times the downtime of any one. Ten give 99.0%, about 7 hours a month.

**Asynchronous communication.** The caller hands a message to an intermediary, usually a **message queue** (Chapter 26) or a log (Chapter 34), and continues at once. A consumer processes the message later. The producer needs only the queue to be up, not the consumer.

**What a queue buys.**

- **Outage absorption.** Messages wait while the consumer is down and are processed when it recovers.
- **Load levelling.** A burst of 1,000 messages does not hit the consumer at once; it drains at the consumer's pace.
- **Independent scaling.** Add consumers to drain faster, without touching the producer.

**What a queue costs.**

- **No immediate answer.** The passenger is told "booked, your ticket is on its way", not "ticket delivered".
- **Delivery semantics.** Most queues deliver *at least once*: after a consumer crash, a message may be delivered again. Consumers must be idempotent (Chapter 6).
- **A new thing to run and watch.** The queue's depth and the age of its oldest message become key metrics.

**Sizing and draining.** During an outage of length T with arrivals at rate λ, the backlog grows to λT. After recovery, a consumer with capacity μ drains it while new messages keep arriving, so:

```latex
t_{\text{drain}} = \frac{\lambda T}{\mu - \lambda}
```

If μ is barely above λ, draining takes a very long time: the same 1/(1 − ρ) effect as Chapter 2. A bounded queue that fills up must either block the producer (back-pressure) or drop messages.

*Diagram: A queue keeps bookings succeeding while the SMS provider is down (the same outage, with and without a queue)*

The queue moves the failure from the passenger to the backlog: nothing is lost, and the cost is delay.

### 9.4 Worked example

Bookings arrive at λ = 2 per second. The SMS provider sends up to μ = 5 per second and is down for T = 300 s.

|  | Synchronous | Asynchronous (queue) |
| --- | --- | --- |
| Bookings failed during the outage | 2 × 300 = 600 | 0 |
| Backlog at the end of the outage | none | 2 × 300 = 600 SMS tickets |
| Time to drain after recovery | none | 600 / (5 − 2) = 200 s |
| Oldest ticket's delay | n/a | about 300 s |

The asynchronous design turns 600 lost bookings into 600 late tickets. If the SMS provider could send only 2.5 per second, the drain would take 600 / 0.5 = 1,200 s: twenty minutes of late tickets after a five-minute outage.

### 9.5 Trade-offs in practice

- **Keep synchronous what the passenger is waiting for.** Collecting the fare must succeed before "booked": the passenger needs the answer. The SMS ticket, the analytics event and the conductor's manifest update can all be asynchronous.
- **Bound every queue, deliberately.** An unbounded queue hides problems until memory runs out. Choose the bound from the longest outage you want to absorb, and decide what happens when it is full.
- **Watch age, not only depth.** A queue of 600 is fine if it drains in minutes, and alarming if it is growing.
- **Timeouts make synchronous calls safer.** If you must call synchronously, set a timeout shorter than the caller's own deadline and decide what to do on timeout. Chapter 11 adds retries and circuit breakers.

### 9.6 Common mistakes

- **Calling non-essential services synchronously.** Every synchronous dependency lowers your availability.
- **Assuming exactly-once delivery.** Duplicate tickets follow when consumers are not idempotent.
- **Ignoring the drain.** A queue that absorbs an outage but drains at a rate barely above arrivals leaves users waiting long after the incident is over.
- **Writing to the database and the queue separately.** A crash between the two loses the message or sends one for a booking that does not exist. The outbox pattern (Chapter 44) fixes this.

### 9.7 The lab: survive a 5-minute outage with a queue

**Goal.** Simulate 15 minutes of bookings with a 5-minute SMS-provider outage, first with a synchronous call, then with an unbounded queue, then with a queue that holds only 300 messages, and compare failures, backlog, delay and recovery time.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch09_sync_vs_async/outage_lab.py` in the companion repository. Time moves in 1-second steps. Each second, 2 bookings arrive; when the SMS provider is up, it sends up to 5 messages.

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
        made += 1                            # the booking always succeeds
        if queue_capacity is not None and len(q) >= queue_capacity:
            dropped += 1                     # queue full: this SMS is lost
        else:
            q.append(t)
    if sms_up(t):
        for _ in range(min(SMS_CAPACITY, len(q))):
            max_delay = max(max_delay, t - q.popleft())
            sent += 1
```

**Steps.**

1. Run `python -m labs.ch09_sync_vs_async.outage_lab`.
2. Check the synchronous failures and the queue's peak depth against the worked example.
3. Check the measured drain time against the formula in 9.3.
4. Make the SMS provider slower: add `--sms-capacity 3 --duration 1200` (the run must be long enough to see the drain). Predict the drain time first.
5. For the bounded queue, replace dropping with back-pressure in the code: when the queue is full, fail the booking instead. Which is better for this bus company, a lost SMS or a failed booking?
6. Add a second SMS worker (double the capacity) only while the queue holds more than 100 messages. How much faster is the recovery?

**Results to expect.**

|  | Synchronous | Queue, unbounded | Queue, capacity 300 |
| --- | --- | --- | --- |
| Bookings made | 1,200 | 1,800 | 1,800 |
| Bookings failed | 600 | 0 | 0 |
| SMS sent | n/a | 1,800 | 1,498 |
| SMS dropped | n/a | 0 | 302 |
| Peak queue depth | n/a | 600 | 300 |
| Worst SMS delay | n/a | 300 s | 300 s |
| Back to normal after the outage | immediately | 199 s | 98 s |

The synchronous design lost a third of the evening's bookings. The unbounded queue lost nothing and recovered in 199 s, matching 600 / (5 − 2) = 200 s. The 300-message queue recovered faster because it had less to drain, but it dropped 302 tickets: the 300 that did not fit during the outage, and 2 more in the first second after it, because that second's bookings arrived before the worker began draining.

**Check your work.**

- [ ] My synchronous run failed 600 bookings and the unbounded queue failed none.
- [ ] My drain time is within 2 seconds of the formula.
- [ ] In step 4 I predicted the new drain time before running it.
- [ ] I can argue for one choice in step 5.

### 9.8 Exercises and review questions

**Recall**

1. A request synchronously depends on 5 services, each 99.95% available. What is its availability?
2. Why must queue consumers be idempotent?
3. An outage lasts 10 minutes, messages arrive at 50 per second, and consumers handle 60 per second. How long does draining take?

**Extend the lab**

4. Add consumer crashes: each sent SMS has a 1% chance that the worker crashes before acknowledging it, so it is delivered again. Count duplicates, then deduplicate them with a booking id.
5. Make arrivals random (Poisson, mean 2 per second) instead of exactly 2. How much larger must the queue be to drop nothing in 99 of 100 runs?
6. Add a dead-letter queue: an SMS that fails 3 times moves aside instead of blocking the queue.

**Interview question**

7. "Walk me through what happens, end to end, when a passenger books a bus seat in your design. Which steps are synchronous, which are asynchronous, and what does the user see if the mobile-money operator, the conductor's manifest system or the SMS provider is down?"

### 9.9 Summary and further reading

- Synchronous calls couple services in time; availability multiplies along the chain.
- A queue lets the producer succeed while the consumer is down, at the price of delay.
- Backlog after an outage is λT; draining takes λT / (μ − λ).
- Bound queues deliberately and decide between back-pressure and dropping.
- Consumers must be idempotent, because delivery is at least once.

Further reading: Gregor Hohpe and Bobby Woolf, *Enterprise Integration Patterns*, Addison-Wesley, 2003. Martin Kleppmann, *Designing Data-Intensive Applications*, O'Reilly, 2017, the chapter on stream processing.

## Chapter 10: Batch vs stream processing

*Needs: Chapter 9. Time: about 2 hours to read, 1 hour for the lab.*

### 10.1 The problem

A boda-boda ride app shows dispatchers "trips started in the last 10 seconds" for each area of the city, counted from events sent by riders' phones. Some phones are on slow networks; a few lose coverage and send their events a minute later. The dashboard must decide, for each 10-second window, when to stop waiting and publish the count.

Publish too early and late events are missed, so counts are wrong. Wait too long and the "live" dashboard is a minute behind. A nightly batch job would count every event exactly, a day late. This chapter is about that trade-off between completeness and freshness, and the tool stream processors use to manage it: the watermark.

### 10.2 Learning goals

By the end of this chapter you will be able to:

- compare batch and stream processing on latency, completeness and cost;
- distinguish event time from processing time;
- define tumbling, sliding and session windows;
- explain watermarks and allowed lateness, and what happens to events that arrive after the watermark;
- tune allowed lateness by measuring dropped events against result delay.

### 10.3 Core ideas

**Batch processing** runs over a bounded set of data that has already been collected (yesterday's logs, a full table) and produces a result once. It is simple, cheap per record and exact, because by the time it runs, everything has arrived. Its latency is the batch interval: hours or a day. MapReduce and Spark batch jobs are the classic tools.

**Stream processing** runs continuously over an unbounded flow of events and updates results as events arrive. Latency is seconds or less. The difficulty is that it must produce answers before it can know that all the data is in. Apache Flink, Kafka Streams and Spark Structured Streaming are common tools.

**Event time and processing time.** *Event time* is when something happened (the rider started the trip). *Processing time* is when the system sees the event. Network delays, retries, offline phones and queue backlogs (Chapter 9) put gaps between them, often milliseconds, sometimes hours, and events arrive out of order. Counting by processing time is easy and wrong; counting by event time is correct and needs a way to decide when a window is complete.

**Windows.**

- **Tumbling windows:** fixed, non-overlapping intervals (every 10 seconds).
- **Sliding windows:** fixed length, overlapping (the last 60 seconds, updated every 10).
- **Session windows:** a burst of activity per user, closed after a gap of inactivity.

**Watermarks.** A watermark is the system's statement "I believe I have now seen all events with event time up to W". A simple and common heuristic:

```latex
\text{watermark} = \max(\text{event time seen so far}) - \text{allowed lateness}
```

When the watermark passes the end of a window, the window is emitted. An event that arrives for a window already emitted is **late**. The system can drop it, send it to a side output for correction, or update the result and emit a correction (which downstream consumers must handle).

**The trade-off.** Allowed lateness is a dial. Higher lateness waits for more stragglers: fewer dropped events, more exact windows, and results published later. The right setting depends on how late your events really are, so you measure the delay distribution and choose.

**Lambda and Kappa.** The *Lambda architecture* runs both a fast, approximate stream job and a slow, exact batch job, and merges their outputs. The *Kappa architecture* uses only a stream processor, and recomputes by replaying the event log (Chapter 34) when logic changes. Kappa avoids keeping two implementations in step; Lambda keeps batch's simplicity for the exact numbers.

*Diagram: A window closes when the watermark passes its end; later events are late (what a stream processor does with each event)*

Every event runs through this loop. Allowed lateness is the one dial: it decides how far the watermark trails the newest event, and so how many events take the "late" branch.

### 10.4 Worked example

Windows are 10 s long and allowed lateness is 5 s. Consider the window \[20 s, 30 s).

| Arrival order | Event time | Max event time seen | Watermark | What happens |
| --- | --- | --- | --- | --- |
| 1 | 24.0 | 24.0 | 19.0 | counted in \[20, 30) |
| 2 | 29.5 | 29.5 | 24.5 | counted in \[20, 30) |
| 3 | 35.2 | 35.2 | 30.2 | watermark passes 30: \[20, 30) is emitted with 2 events |
| 4 | 27.1 | 35.2 | 30.2 | late: \[20, 30) is already out; dropped |

With allowed lateness 10 s, the window would stay open until an event with event time of at least 40 arrived, and event 4 would be counted. The result would be published about 5 seconds later.

### 10.5 Trade-offs in practice

- **Choose lateness from the delay distribution.** If 99% of events arrive within 5 s, lateness of 5 s drops about 1% and costs 5 s of freshness.
- **Late data has to go somewhere.** Dropping is simplest. Billing and reporting usually send late events to a correction path, so that daily totals still balance.
- **Batch is still the right tool for exact history.** Invoices, payroll and monthly reports do not need second-by-second freshness.
- **State costs memory.** Every open window is state held by the stream processor. Long lateness on many keys needs much more memory.

### 10.6 Common mistakes

- **Windowing by processing time** when the question is about event time. A backlog after an outage then appears as a traffic spike.
- **Trusting device clocks blindly.** Phones' clocks are wrong by minutes or more. Correct with server receive time, or reject event times too far in the future.
- **One watermark for very different sources.** A slow source holds back the watermark for all, or its events are all dropped. Track watermarks per source and take the minimum.
- **Assuming streams are exact.** A stream result with lateness is an estimate; label it so.

### 10.7 The lab: tune watermarks and late events

**Goal.** Count 6,000 events in 10-second event-time windows as they arrive late and out of order, with allowed lateness from 0 to 120 seconds, and measure dropped events, exact windows and how long results take to publish.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch10_batch_vs_stream/watermark_lab.py` in the companion repository. Events happen uniformly over 10 minutes. Their delay is random: 90% average 1 second late, 9% average 5 seconds, and 1% average 60 seconds (phones that were offline). The stream delivers events in arrival order.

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

**Steps.**

1. Run `python -m labs.ch10_batch_vs_stream.watermark_lab`.
2. Explain why lateness 0 drops about 10% of events even though 90% of events are only about a second late.
3. Find the lateness that gives at least 99% of events counted. What does it cost in result delay?
4. Explain why few windows are exact even at 30 s of lateness. (Look at the 1% of events that are a minute late.)
5. Use 60-second windows: add `--window 60`. Do the dropped percentages go up or down, and why?
6. Instead of dropping late events, count them into a correction table, and show that windows plus corrections equal the true counts.

**Results to expect.**

| Allowed lateness | Events dropped | Exact windows | Result delay (median) |
| --- | --- | --- | --- |
| 0 s | 10.00% | 2% | 0.4 s |
| 2 s | 3.95% | 2% | 2.4 s |
| 5 s | 2.10% | 8% | 5.5 s |
| 10 s | 1.22% | 25% | 10.4 s |
| 30 s | 0.55% | 63% | 30.4 s |
| 120 s | 0.05% | 95% | 120.5 s |

A batch job run once after the last event arrived would drop nothing and get every window exact, but only after waiting for the whole data set.

Each step up in lateness buys fewer dropped events with a matching delay: result delay is almost exactly the lateness. Exact windows stay rare until lateness covers the minute-late stragglers, because one missing event makes a window inexact. For a live dashboard, 5 to 10 s is reasonable; for anything that must balance, add a correction path or a batch job.

**Check your work.**

- [ ] My table matches.
- [ ] I can explain why result delay tracks allowed lateness so closely.
- [ ] In step 3 I chose a lateness and stated its cost in seconds.
- [ ] My correction table in step 6 makes every window exact.

### 10.8 Exercises and review questions

**Recall**

1. What is the difference between event time and processing time? Give a cause of the gap.
2. What happens to an event that arrives after the watermark has passed its window?
3. Name one advantage of the Kappa architecture over Lambda.

**Extend the lab**

4. Implement sliding windows of 60 s every 10 s. How many windows does each event belong to?
5. Implement session windows per rider with a 30 s gap, using a rider id added to each event.
6. Make the 1% of very late events come from one "source" and track a watermark per source (the minimum across sources). How does that change drops and delay?

**Interview question**

7. "Design the pipeline that computes 'the busiest pickup areas in the last 5 minutes' for a ride app with 50,000 events a second. How do you handle late events, and how would you check the numbers against an exact daily count?"

### 10.9 Summary and further reading

- Batch is exact and late; streams are fresh and must decide when to stop waiting.
- Count by event time; processing time mixes up when things happened with when you heard.
- A watermark says "all events up to here have arrived"; allowed lateness sets how much to wait.
- More lateness means fewer dropped events and later results, almost second for second.
- Late events need a policy: drop, correct, or reconcile with batch.

Further reading: Tyler Akidau et al., "The Dataflow Model", *Proceedings of the VLDB Endowment*, 2015. Tyler Akidau, Slava Chernyak and Reuven Lax, *Streaming Systems*, O'Reilly, 2018. Jay Kreps, "Questioning the Lambda Architecture", O'Reilly Radar, 2014.

## Chapter 11: Fault tolerance

*Needs: Chapters 2 and 9. Time: about 2 hours to read, 1.5 hours for the lab.*

### 11.1 The problem

The ledger database behind a mobile-money agent app fails over to its standby, and for three seconds every query fails. Every agent's app was written to be resilient: on error, retry. Within a second the database, now back, is receiving four times its normal traffic: every original request plus three retries. It slows down, more requests time out, and those retry too. A three-second blip has become an outage that lasts long after the database is healthy again.

Retries are the most common fault-tolerance tool, and the most common way to turn a small failure into a large one. This chapter compares retry strategies, circuit breakers and redundancy, and shows the cost of each.

### 11.2 Learning goals

By the end of this chapter you will be able to:

- explain how retries amplify load, and how they can keep a recovered system overloaded;
- implement exponential backoff with jitter, and explain what jitter is for;
- implement a circuit breaker with closed, open and half-open states;
- compute the availability of redundant replicas, and explain why shared failures cap it;
- measure load, lost requests and recovery time for five retry policies.

### 11.3 Core ideas

**Faults and failures.** A *fault* is one component misbehaving: a crashed process, a dropped packet, a slow disk. A *failure* is the system as a whole not doing its job. Fault tolerance keeps faults from becoming failures, by retrying, isolating, or having a spare.

**Retries amplify load.** If each request is retried up to r times and the dependency fails every attempt, the dependency receives up to (r + 1) times its normal traffic, exactly when it is least able to cope. Retries at several layers multiply: 3 retries in the app, 3 in a library and 3 in a proxy can turn 1 request into 64 attempts.

**Exponential backoff.** Wait before each retry, and double the wait each time: 0.5 s, 1 s, 2 s. Spreading retries over time gives a struggling dependency room to recover, and gives a short outage time to end before the last retry.

**Jitter.** If many clients fail at the same moment (a restart, a network blip), plain backoff makes them all retry at the same moment too, in waves. *Full jitter* picks a random wait between 0 and the backoff value, so that retries spread out instead of arriving together.

**Retry only what is safe.** Retry timeouts and 503s on idempotent operations (Chapter 6). Do not retry 400s or 422s; they will fail again. Honour 429's Retry-After (Chapter 5).

**Circuit breakers.** A breaker wraps calls to a dependency and watches their outcomes. It has three states:

- **Closed:** calls pass through. If too many fail recently (say over half of at least 20 calls in the last second), the breaker *trips*.
- **Open:** every call fails immediately, without touching the dependency, for a cool-down period (2 s here). Users get a fast error or a fallback instead of a slow one, and the dependency gets a rest.
- **Half-open:** after the cool-down, one probe call goes through. If it succeeds, the breaker closes; if it fails, it opens again.

A call refused by an open breaker must not be retried by the client. Otherwise the retries pile up and hit the dependency the moment the breaker closes, trip it again, and the cycle never ends. The lab first got this wrong and never recovered; section 11.7 shows the fix.

**Redundancy.** If one replica is down a fraction p of the time, independently, then n replicas are all down a fraction pⁿ of the time:

```latex
A_n = 1 - p^n
```

The word *independently* carries the weight. Replicas that share a power supply, a network, a region or a deploy pipeline can fail together. If a shared fault takes everything down a fraction s of the time, availability can never exceed 1 − s, however many replicas you add.

*Diagram: A breaker fails fast while open and lets one probe test recovery (circuit breaker states and transitions, as in the lab)*

The thresholds shown are the lab's: trip when over half of at least 20 calls in the last second failed, stay open for 2 seconds, then send one probe.

### 11.4 Worked example

Each replica is down 2% of the time.

| Replicas | Independent failures only | With a 0.5% shared failure |
| --- | --- | --- |
| 1 | 98.0% | about 97.5% |
| 2 | 1 − 0.02² = 99.96% | about 99.46% |
| 3 | 1 − 0.02³ = 99.9992% | about 99.50% |

Going from 2 to 3 replicas buys almost nothing once the shared failure dominates. The next gain comes from removing the shared failure (separate regions, staged deploys), not from more copies.

**Retry amplification.** New traffic is 80 requests a second and the database fails for 3 seconds. With 3 immediate retries, every new request makes 4 attempts during the outage: up to 320 attempts a second on a server built for 100.

### 11.5 Trade-offs in practice

- **Retries trade load for success.** Backoff with jitter wins back requests that would otherwise be lost, and pays for it with extra load after the outage. Cap the extra load with a *retry budget*: retries may add at most 10% to normal traffic.
- **Breakers trade errors for protection.** An open breaker gives users fast errors, so more requests fail outright, but it keeps a struggling dependency from being buried. Pair it with a fallback (a cached result, a default) where one exists.
- **Timeouts come first.** Without a timeout, a slow dependency holds your threads until you run out. Every network call needs one, shorter than the caller's own deadline.
- **Redundancy needs independence.** Spread replicas across failure domains: racks, zones, regions. Each step costs more and protects against a rarer, larger fault.

### 11.6 Common mistakes

- **Retrying at every layer.** Pick one layer to retry, usually the one closest to the user, and make the others fail fast.
- **Backoff without jitter** for clients that fail together.
- **Retrying fast failures** from an open breaker.
- **Counting replicas instead of failure domains.** Three replicas in one rack are one replica during a rack power failure.
- **No retry limit.** Infinite retries turn every outage into a permanent overload.

### 11.7 The lab: compare retry storms, jitter, circuit breakers and redundancy

**Goal.** Simulate a 3-second database outage under five client policies (no retry, immediate retry, exponential backoff, backoff with jitter, and a circuit breaker) and measure peak load, calls that reached the failing database, lost requests and recovery time. Then measure the availability of redundant replicas with and without a shared failure.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch11_fault_tolerance/retry_lab.py` in the companion repository. Time moves in 0.1-second steps. The server processes up to 100 requests a second; clients send 80 new requests a second; every call between t = 10 s and t = 13 s fails. Each request may be retried up to 3 times. A request is "lost" when its last attempt fails.

The retry delays:

```python
def policy_delay(name, attempt, rng):
    if name == "immediate":
        return TICK
    base = 0.5 * 2 ** (attempt - 1)          # 0.5 s, 1 s, 2 s
    if name == "backoff":
        return base
    if name in ("backoff+jitter", "breaker"):
        return rng.uniform(0, base * 2)      # "full jitter"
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

*A note from writing this lab.* The first version did retry fast failures. Its breaker tripped at 10.4 s and then reopened every 2 seconds until the end of the run, long after the database had recovered: each time it closed, the retries it had held back arrived together, overloaded the server and tripped it again. Delete `and not fast_fail` to see it for yourself.

**Steps.**

1. Run `python -m labs.ch11_fault_tolerance.retry_lab`.
2. Explain why immediate retries reach a peak of exactly 320 a second, and why they save almost no requests.
3. Compare backoff with and without jitter. Which loses fewer requests? Did jitter lower the peak? Explain why not in this scenario (look at when each client's first failure happens).
4. Make the failures synchronised: add `--burst 300`, so that 300 extra requests arrive and fail together at t = 10 s (a connection-pool reset). Compare the busiest 0.1-second tick after the burst with and without jitter.
5. Delete `and not fast_fail` in the code and rerun the breaker. Describe what happens and why.
6. Make the outage 30 seconds: add `--outage 30`. Which policy now loses the fewest requests, and which protects the database best?

**Results to expect.**

| Policy | Peak load (per second) | Calls during the outage | Requests lost | Recovered after |
| --- | --- | --- | --- | --- |
| No retry | 80 | 240 | 240 | 0 s |
| Immediate retry | 320 | 912 | 234 | 1 s |
| Backoff | 240 | 560 | 170 | 4 s |
| Backoff with jitter | 246 | 575 | 140 | 5 s |
| Circuit breaker | 80 | 42 | 352 | 2 s |

The server's capacity is 100 a second and new traffic is 80 a second, 4,800 requests in total. "Recovered after" is the first full second after the outage in which 99% of calls succeed.

| Replicas (each down 2%) | Independent | With 0.5% shared failure |
| --- | --- | --- |
| 1 | 98.03% | 97.52% |
| 2 | 99.96% | 99.46% |
| 3 | 99.9995% | 99.50% |

Immediate retries quadrupled the load and saved only 6 requests, because all three retries fell inside the 3-second outage. Backoff saved more by retrying after the outage ended, but its delayed retries landed on a server already busy with new traffic, pushing load above capacity and delaying full recovery to 4 to 5 seconds. Jitter saved a further 30 requests. The breaker sent only 42 calls to the failing database instead of 240 to 912, and recovered in 2 seconds, at the cost of the most lost requests: users got fast errors. No single policy wins every column. Production systems combine them: jittered backoff with a retry budget, behind a breaker.

**Check your work.**

- [ ] My table matches.
- [ ] I can explain each policy's "requests lost" in one sentence.
- [ ] In step 4 I saw plain backoff send its retries back as one wave of over 300 calls in a single tick, and jitter spread them to under 70 per tick.
- [ ] In step 5 I reproduced the breaker that never recovers.
- [ ] My redundancy numbers stop improving after 2 replicas when the shared failure is on.

### 11.8 Exercises and review questions

**Recall**

1. A request passes through 3 layers, each retrying up to 2 times. In the worst case, how many attempts reach the bottom service?
2. What problem does jitter solve that backoff alone does not?
3. Why must a half-open breaker allow only a few probe calls?

**Extend the lab**

4. Add a retry budget: retries may not exceed 10% of new requests in the last second. Compare load and lost requests with plain backoff with jitter.
5. Add a fallback to the breaker: when open, serve a cached answer that is good enough for 70% of requests. How many requests are lost now?
6. Model a dependency that slows down under load instead of failing: latency grows as in Chapter 2, and calls time out after 200 ms. Show a retry storm keeping it overloaded after the trigger is gone (a metastable failure).

**Interview question**

7. "Our prepaid-electricity service calls a mobile-money operator's API that occasionally has 30-second outages. Design the client side: timeouts, retries, circuit breaking and what the user sees. How do you avoid debiting a customer twice?"

### 11.9 Summary and further reading

- Retries multiply load on a failing dependency; limit them, back off, and add jitter.
- Retry only idempotent operations and only retryable errors.
- Circuit breakers fail fast to protect a dependency; fast failures must not be retried.
- Redundancy multiplies availability only for independent failures; shared failures set the ceiling.
- Measure the trade-offs: requests saved, load added and recovery time pull in different directions.

Further reading: Marc Brooker, "Exponential Backoff and Jitter", AWS Architecture Blog, 2015. Michael Nygard, *Release It!*, second edition, Pragmatic Bookshelf, 2018. Nathan Bronson et al., "Metastable Failures in Distributed Systems", HotOS, 2021.
# Part 2: Building blocks

Chapters 12 to 26 take the vocabulary of Part 1 and apply it to the parts every system is built from: databases, caches, load balancers, replicas, shards, proxies, gateways and queues. Read Chapters 12 to 14 in order; the rest can follow your interest.

## Chapter 12: Databases

*Needs: Chapters 2 and 4. Time: about 2 hours to read, 1 hour for the lab.*

### 12.1 The problem

A district land registry keeps 200,000 parcel records. Banks check a parcel's owner before every land-backed loan: one record at a time, hundreds of times an hour. At the end of each month, the planning office asks for the total registered area in each district: every record, but only two of its six fields.

The same table serves both jobs badly. Each loan check reads the whole table to find one parcel, and the monthly report reads every field of every record when it needs only two. This chapter explains how a database finds data, and why one storage layout cannot be best for both kinds of question.

### 12.2 Learning goals

By the end of this chapter you will be able to:

- explain how a storage engine keeps rows on disk in pages, and what a B-tree index adds;
- read a query plan and tell a full scan from an index search;
- estimate the cost of a lookup and a scan in pages or bytes read;
- explain the difference between transactional (OLTP) and analytical (OLAP) workloads;
- compare row and column layouts for the same question, and choose between them.

### 12.3 Core ideas

**Pages.** A database stores a table in fixed-size pages, typically 4 to 16 KB, each holding many rows. Disk and memory move whole pages, so the cost of a query is roughly the number of pages it touches.

**Full table scan.** Without help, finding the row with parcel number P0166703 means reading every page and checking every row. The cost grows with the size of the table.

**B-tree index.** An index is a second structure, sorted by the indexed column, that maps each value to where its row lives. A B-tree keeps the sorted keys in pages arranged as a shallow tree: a root page points to hundreds of child pages, and each of those to hundreds more. With a fan-out of about 200, three levels cover 8 million keys. A lookup reads one page per level plus the row's page:

```latex
\text{pages read} \approx \lceil \log_{f} N \rceil + 1
```

where N is the number of rows and f the fan-out. Chapter 22 builds a B-tree and times it.

**The query planner.** You write what you want (SQL); the planner decides how to get it. It considers available indexes and its statistics about the data, and picks the plan it estimates to be cheapest. `EXPLAIN QUERY PLAN` (SQLite) or `EXPLAIN` (PostgreSQL, MySQL) shows the plan. The words to look for: SCAN reads everything; SEARCH ... USING INDEX jumps to the rows it needs.

**Selectivity.** An index helps when a query selects a small fraction of rows. Looking up one parcel among 200,000 is highly selective. "All parcels in Kampala", about one row in twelve, may be faster as a scan, because following the index for 17,000 scattered rows costs more page reads than reading the table straight through.

**Two kinds of workload.** Transactional work (OLTP) reads and writes a few rows at a time, many times a second: loan checks, payments, bookings. Analytical work (OLAP) reads many rows but few columns, less often: monthly reports, dashboards.

**Row and column layouts.** A row store keeps all of a row's fields together. It is ideal for OLTP: one page read gives you the whole record. A column store keeps each column together, in its own file or block. A report that needs two columns of six reads a third of the data or less, and columns of similar values compress well: twelve district names can be stored as one-byte codes (dictionary encoding). Updating one row in a column store means touching every column file, which is slow.

*Diagram: A district report needs two of six columns; a column store reads only those (the same records in two layouts · what the district report reads)*

The report needs district and area. In a row store those fields sit between four others in every record, so the whole record is read; in a column store they are read on their own, and districts shrink to one-byte codes.

### 12.4 Worked example

The registry has N = 200,000 parcels, and each row takes about 48 bytes (parcel number 8, district 12, owner 8, area 8, value 8, year 4).

| Question | Plan | What it reads |
| --- | --- | --- |
| Owner of parcel P0166703, no index | Scan | all 200,000 rows, about 9.6 MB |
| Same, with a B-tree index (fan-out about 200) | Index search | about 3 index pages plus 1 data page |
| Area by district, row store | Scan | every field of every row: 48 × 200,000 = 9.6 MB |
| Area by district, column store | Scan of 2 columns | district code (1 byte) + area (8 bytes) per row: 1.8 MB |

The index turns a full scan into four page reads. The column layout cuts the report's reading by a factor of 9.6 / 1.8 = 5.3. Neither helps the other's question: an index does nothing for a report that needs every row, and a column store makes single-row updates slower.

### 12.5 Trade-offs in practice

- **Indexes are not free.** Each index adds a write to every insert and update, and takes space. Index the columns your frequent queries filter or join on, not every column.
- **Separate the workloads.** Many systems run OLTP on a row store and copy data to a column store (a data warehouse) for reports, so a monthly report cannot slow down loan checks. Chapter 19 covers the copying.
- **Know your access patterns first.** The right indexes and layout follow from the questions the system must answer, how often, and how fast.
- **Trust, then verify the planner.** Planners use statistics that can go stale after big data changes. When a query is slow, read its plan before adding hardware.

### 12.6 Common mistakes

- **Never reading the plan.** A missing index looks exactly like a slow server until you run EXPLAIN.
- **Indexing a low-selectivity column alone.** An index on a yes/no column rarely helps.
- **Running reports on the transactional database at peak time.** One large scan can push hot pages out of memory and slow every small query.
- **Choosing a column store for a workload of single-row updates.** Writes become many times slower.

### 12.7 The lab: read query plans, and race row and column storage

**Goal.** Load 200,000 land parcels into SQLite, read the plan and time of a parcel lookup before and after adding an index, then answer the district report from a row layout and a column layout and compare the bytes each reads.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch12_databases/registry_lab.py` in the companion repository. The parcels are generated with a fixed seed, so every run creates the same registry.

Part A asks SQLite for its plan, times the lookup, then adds an index and asks again:

```python
def part_a(db, parcel_no):
    lookup = "SELECT owner_id, area_ha FROM parcels WHERE parcel_no = ?"
    results = {"before": (plan(db, lookup, (parcel_no,)), timed(db, lookup, (parcel_no,)))}
    db.execute("CREATE INDEX idx_parcel_no ON parcels(parcel_no)")
    results["after"] = (plan(db, lookup, (parcel_no,)), timed(db, lookup, (parcel_no,)))
    report = "SELECT district, SUM(area_ha) FROM parcels GROUP BY district"
    results["report"] = (plan(db, report), timed(db, report, repeat=3))
    return results
```

Part B keeps two columns as typed arrays, with districts dictionary-encoded as one-byte codes, and adds up area per district from those arrays alone:

```python
def report_columns(cols):
    totals = [0.0] * len(DISTRICTS)
    for d, a in zip(cols["district"], cols["area_ha"]):   # only two columns read
        totals[d] += a
    return {DISTRICTS[i]: t for i, t in enumerate(totals)}
```

**Steps.**

1. Run `python -m labs.ch12_databases.registry_lab`.
2. Read the two plans in Part A. Which word tells you the first query reads the whole table?
3. Compare the lookup times. How many times faster is the indexed lookup on your machine?
4. Read the district report's plan. Why can the parcel-number index not help it?
5. In Part B, check the bytes read by each layout against the worked example, and confirm that both layouts give the same totals.
6. Grow the registry tenfold: add `--parcels 2000000`. How do the scan time, the indexed lookup time and the bytes read change? (This takes about 15 seconds.)

**Results to expect.** Plans and byte counts are exact; times depend on your machine, so yours will differ from these.

| Part A | Plan | Time per query |
| --- | --- | --- |
| Lookup, no index | SCAN parcels | about 8.5 ms |
| Lookup, with index | SEARCH parcels USING INDEX idx\_parcel\_no (parcel\_no=?) | about 0.006 ms |
| District report | SCAN parcels / USE TEMP B-TREE FOR GROUP BY | about 66 ms |

| Part B | Bytes read | Time on the test machine |
| --- | --- | --- |
| Row store | 9,600,000 | about 47 ms |
| Column store | 1,800,000 (5.3× less) | about 8 ms |

The index made the lookup over a thousand times faster by replacing a scan of 200,000 rows with a few page reads. The report still scans, because it needs every row. Reading two columns instead of six cut the bytes by 5.3 times.

**Check your work.**

- [ ] My plans say SCAN before the index and SEARCH ... USING INDEX after it.
- [ ] My indexed lookup is at least 100 times faster than the scan.
- [ ] My byte counts match the table exactly, and both layouts give the same totals.
- [ ] I can explain why the report's plan is still a scan.

### 12.8 Exercises and review questions

**Recall**

1. A B-tree has a fan-out of 100. How many levels does it need for 50 million keys?
2. Why might an index on `district` not be used for "all parcels in Kampala"?
3. Give one OLTP and one OLAP question about a mobile-money platform.

**Extend the lab**

4. Add an index on `district` and read the plan for `SELECT COUNT(*) FROM parcels WHERE district = 'Gulu'`. Then time it with and without the index.
5. Create a covering index on `(district, area_ha)` and read the district report's plan again. What changed, and why?
6. Measure how much slower 10,000 inserts become with zero, one and three indexes on the table.

**Interview question**

7. "A national land registry must answer title checks for banks within 50 ms and produce district statistics for the planning ministry every night. Design the storage."

### 12.9 Summary and further reading

- Databases read and write whole pages; query cost is roughly pages touched.
- A B-tree index turns a scan into a few page reads for selective lookups.
- Read the plan: SCAN means every row, SEARCH USING INDEX means a jump.
- OLTP wants rows together; OLAP wants columns together.
- Indexes and layouts are chosen from the access patterns, and each has a write cost.

Further reading: Patricia Selinger et al., "Access Path Selection in a Relational Database Management System", SIGMOD, 1979. Daniel Abadi, Samuel Madden and Nabil Hachem, "Column-Stores vs. Row-Stores: How Different Are They Really?", SIGMOD, 2008. The SQLite documentation on EXPLAIN QUERY PLAN.

## Chapter 13: Horizontal vs vertical scaling

*Needs: Chapters 1 and 2. Time: about 1.5 hours to read, 1 hour for the lab.*

### 13.1 The problem

A mobile-money platform handles about 300 transactions a second at night and 1,500 through a normal afternoon. On salary day, at 17:00, employers' payroll runs land in millions of wallets at once, and load doubles to 3,000 a second within a minute.

The team has three options. Buy one machine big enough for 17:00 and let it idle the rest of the day. Run a fleet of small machines sized for the peak. Or run a fleet that grows and shrinks with the load. Each costs a different amount, survives failures differently, and copes differently with a sudden spike. This chapter measures all three.

### 13.2 Learning goals

By the end of this chapter you will be able to:

- define vertical and horizontal scaling and name the limits of each;
- explain why larger machines usually cost more per unit of capacity;
- define blast radius and compute it for a fleet;
- size a fleet for a peak with a utilisation target and N + 1 spare capacity;
- explain how a reactive autoscaler works and why boot time matters;
- compare cost, overload and failure impact for the three designs.

### 13.3 Core ideas

**Vertical scaling (scale up)** means a bigger machine: more cores, memory and disk. It needs no change to the software, and it avoids the coordination costs of Chapter 1. Its limits: the biggest machine on sale, a price that rises faster than capacity near the top of the range, and a single machine whose failure takes everything down.

**Horizontal scaling (scale out)** means more machines behind a load balancer (Chapter 16). Capacity grows in small steps and the failure of one machine removes only a slice. It works best when servers are stateless: any server can handle any request because the state lives in a shared database or cache.

**Blast radius** is the share of capacity or users affected when one component fails. One machine: 100%. A fleet of n identical machines: 1/n.

**Sizing a fleet.** Chapter 2 showed that latency rises steeply as utilisation approaches 100%, so fleets are sized to run below a target utilisation u at peak. With peak load L, per-machine capacity c and one spare (N + 1):

```latex
n = \left\lceil \frac{L}{c \, u} \right\rceil + 1
```

**Autoscaling.** A reactive autoscaler measures load every few minutes, computes the machines it needs with the same formula, and asks for more or releases some. Three delays stand between a spike and new capacity: the measurement interval, the decision, and the time a new machine takes to boot and pass health checks (often 2 to 10 minutes). During those minutes, the existing machines carry the spike alone.

**Predictable spikes need scheduled scaling.** Salary day at 17:00 is on the calendar. Adding machines at 16:45 avoids the gap that reactive scaling cannot.

*Diagram: A reactive autoscaler lags a step change by the boot time (reactive autoscaling loop, with the lab's settings)*

Each pass round the loop takes at least the measurement interval, and new capacity arrives only after the boot step. A load that doubles faster than that is carried by the machines already running.

### 13.4 Worked example

Peak L = 3,000 tx/s, small machines of c = 250 tx/s, target utilisation u = 0.75:

```latex
n = \left\lceil \frac{3000}{250 \times 0.75} \right\rceil + 1 = \lceil 16 \rceil + 1 = 17
```

The lab's illustrative prices are 1 unit per small machine per hour, 10 for a machine eight times larger (2,000 tx/s) and 24 for one sixteen times larger (4,000 tx/s). Running 17 small machines all day costs 17 × 24 = 408 units; the 16× machine costs 24 × 24 = 576 units, and its failure stops every transaction. The 8× machine is cheaper, at 240 units, but is overloaded from 17:00 for as long as load stays above 2,000 tx/s.

### 13.5 Trade-offs in practice

- **Scale up first, while it is cheap.** For small systems, one bigger database server is simpler than sharding (Chapter 21). Plan the move to horizontal before you reach the top of the price curve.
- **Keep the stateless tiers horizontal.** Web and API servers scale out easily; put session state in a shared store.
- **Autoscale for daily curves, schedule for known events.** Reactive scaling saves money on smooth daily curves; scheduled scaling covers salary days, school-fee deadlines and exam-results days.
- **Make machines boot fast.** Pre-built images and small start-up work shorten the overload window more than any tuning of thresholds.
- **Scale in slowly.** Removing machines too eagerly causes flapping: the fleet shrinks, load rises, the fleet grows again.

### 13.6 Common mistakes

- **Sizing for average load.** Average load says nothing about the salary-day peak.
- **Forgetting the spare.** A fleet sized exactly for peak is overloaded the moment one machine fails.
- **Counting on autoscaling for a step change.** Load can double faster than a machine can boot.
- **Scaling out a stateful tier as if it were stateless.** Adding database servers needs replication or sharding, not just more machines.

### 13.7 The lab: model cost, blast radius and autoscaling

**Goal.** Simulate salary day minute by minute and compare one big machine, a fixed fleet and an autoscaling fleet on cost, minutes overloaded and the share of capacity one failure removes.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch13_scaling/salary_day_lab.py` in the companion repository. Load follows an hourly profile, rising from 300 tx/s at night to 1,500 through the afternoon, then jumping to 3,000 at 17:00 and falling back through the evening. Prices are illustrative units, not any provider's price list.

The autoscaler decides every 5 minutes, and new machines start serving `boot_min` minutes after they are requested:

```python
for m in range(1440):
    running += sum(c for t, c in pending if t == m)
    pending = [(t, c) for t, c in pending if t > m]
    load = load_at(m)
    if m % every_min == 0:
        want = max(min_machines, math.ceil(load / (SMALL_CAPACITY * target_util)) + spare)
        coming = sum(c for _, c in pending)
        if want > running + coming:
            pending.append((m + boot_min, want - running - coming))
        elif want < running:
            running = want                    # scale in at once
    cap = running * SMALL_CAPACITY
    over += load > cap
    worst = max(worst, load / cap)
    machine_minutes += running + sum(c for _, c in pending)   # booting machines cost too
```

**Steps.**

1. Run `python -m labs.ch13_scaling.salary_day_lab`.
2. Check the fixed fleet's 17 machines and its cost against the worked example.
3. Explain why the autoscaling fleet is overloaded for exactly 10 minutes, and when.
4. Make machines boot faster: add `--boot-min 2`, then `--boot-min 5`. How do the overloaded minutes change?
5. Lower the autoscaler's target: add `--target-util 0.6`. Does running cooler at 16:59 prevent the overload? What does it cost?
6. Add scheduled scaling to the code: at 16:45, request enough machines for 3,000 tx/s. Rerun and compare cost and overload.

**Results to expect.**

| Design | Cost (units) | Overloaded | One failure removes |
| --- | --- | --- | --- |
| Vertical, one 8× machine | 240 | 180 min | 100% |
| Vertical, one 16× machine | 576 | 0 min | 100% |
| Horizontal, 17 small machines all day | 408 | 0 min | 6% |
| Horizontal, autoscaling | 194 | 10 min | one small machine |

The autoscaling fleet's worst utilisation is 133%: from 17:00 to 17:09, nine machines sized for 1,500 tx/s carry 3,000 while eight more boot. With `--boot-min 2` the overload lasts 2 minutes, and with `--boot-min 5` it lasts 5. With `--target-util 0.6` it still lasts 10 minutes and costs 235 units, because a cooler fleet sized for 1,500 tx/s is still far too small for 3,000.

**Check your work.**

- [ ] My table matches.
- [ ] I can say why the 8× machine is overloaded for 180 minutes (load is above 2,000 tx/s from 17:00 until 20:00).
- [ ] I can explain why a lower target utilisation does not fix a step change.
- [ ] My scheduled-scaling change in step 6 removes the overload for a small extra cost.

### 13.8 Exercises and review questions

**Recall**

1. A fleet of 25 machines loses one. What is the blast radius?
2. Peak load is 8,000 requests a second, each machine handles 400, and the target utilisation is 70%. How many machines do you need, with one spare?
3. Name two delays between a spike and new capacity in a reactive autoscaler.

**Extend the lab**

4. Make a random machine fail at 17:30 in the fixed fleet and in the autoscaling fleet. What happens to utilisation in each?
5. Add a cooldown: the autoscaler may not scale in within 15 minutes of scaling out. Does it reduce the number of scaling actions?
6. Model the database: it is one machine with a capacity of 2,500 tx/s, whatever the size of the fleet. What does that do to the fleet's usefulness at 17:00?

**Interview question**

7. "A school-fees payment platform sees ten times normal traffic in the first three days of each term. Design its capacity plan, including what happens if a machine fails on the first morning."

### 13.9 Summary and further reading

- Vertical scaling is simple but has a ceiling, a rising price and a 100% blast radius.
- Horizontal scaling needs stateless servers and gives small failure slices.
- Size fleets for the peak at a target utilisation, plus at least one spare.
- Reactive autoscaling saves money but lags step changes by the boot time; schedule known events.
- The stateful tier usually becomes the next bottleneck.

Further reading: Luiz André Barroso, Urs Hölzle and Parthasarathy Ranganathan, *The Datacenter as a Computer*, third edition, 2018. Betsy Beyer et al. (eds.), *Site Reliability Engineering*, O'Reilly, 2016, the chapters on load balancing and handling overload.

## Chapter 14: Caching

*Needs: Chapters 2 and 12. Time: about 2 hours to read, 1 hour for the lab.*

### 14.1 The problem

A bus-booking app shows the fare for every search: Kampala to Gulu, Mbarara to Kabale, and 2,000 other routes. Each fare lookup goes to the database and takes about 20 ms. Searches are far from even: a few dozen routes get most of them, and many routes are searched once a week.

Keeping recent fares in memory would answer most searches in about a millisecond. But memory is limited, so the cache must decide which fares to keep, and fares change, so it must decide how long to trust what it holds. This chapter measures both decisions.

### 14.2 Learning goals

By the end of this chapter you will be able to:

- compute average latency from a hit ratio;
- explain why skewed popularity makes small caches effective;
- implement and compare LRU, LFU, FIFO and random eviction against the best possible policy;
- explain why a one-off scan hurts LRU;
- choose a time-to-live (TTL) by measuring hit ratio against stale answers;
- describe the cache-aside pattern and the main ways to keep a cache fresh.

### 14.3 Core ideas

**Hit ratio and latency.** If a fraction h of lookups are hits taking t₁ and the rest go to the database taking t₂:

```latex
\bar{t} = h \, t_1 + (1 - h) \, t_2
```

Because t₂ is usually 10 to 100 times t₁, average latency is set almost entirely by the misses: raising the hit ratio from 50% to 63% matters far more than making the cache faster.

**Skew.** Real popularity is skewed. In a Zipf distribution, the k-th most popular item is requested in proportion to 1/k. With 2,000 routes, the top 100 receive about 63% of all searches, so a cache holding 5% of routes can answer well over half the lookups.

**Eviction policies.** When the cache is full, a new entry pushes an old one out.

- **LRU (least recently used)** evicts the entry unused for longest. Cheap and good for recency-driven traffic.
- **LFU (least frequently used)** evicts the entry used least often. Good when popularity is stable, slow to adapt when it changes.
- **FIFO** evicts the oldest entry, however often it is used.
- **Random** evicts any entry. Surprisingly close to FIFO and LRU on many workloads, and free to implement.
- **OPT (Belady's algorithm)** evicts the entry whose next use is furthest in the future. No real cache can see the future, but simulating OPT tells you the best hit ratio any policy could reach.

**Scans.** A report that reads 1,000 rarely used routes once each pushes 1,000 entries through an LRU cache and evicts the popular ones. LFU resists, because one-off entries never build up a count. Production caches often combine both ideas.

**Freshness.** A cache holds copies, and copies go stale when the source changes. Three ways to bound staleness:

- **TTL:** each entry expires a fixed time after it was fetched. Simple; staleness is at most the TTL.
- **Invalidation:** when a fare changes, the writer deletes or updates the cached entry. Fresh, but every writer must remember to do it.
- **Write-through:** writes go through the cache to the database, so the cache is updated with them.

**Cache-aside** is the most common pattern: on a lookup, read the cache; on a miss, read the database and store the result in the cache with a TTL.

*Diagram: Cache-aside: a miss reads the database and refills the cache (cache-aside lookup for one fare)*

The eviction policy decides which entry makes room in the last box; the TTL decides when the diamond answers no even though the fare is in the cache.

### 14.4 Worked example

Cache lookups take 1 ms and database lookups 20 ms.

| Policy (100 entries) | Hit ratio | Average latency |
| --- | --- | --- |
| No cache | 0% | 20.0 ms |
| FIFO | 45.3% | 0.453 × 1 + 0.547 × 20 = 11.4 ms |
| LRU | 50.6% | 0.506 × 1 + 0.494 × 20 = 10.4 ms |
| LFU | 63.2% | 0.632 × 1 + 0.368 × 20 = 8.0 ms |
| OPT (the limit) | 69.4% | 0.694 × 1 + 0.306 × 20 = 6.8 ms |

The hit ratios are the lab's. Moving from LRU to LFU cuts average latency by about a quarter without adding memory, and the database receives 25% fewer queries (from 49.4% of searches to 36.8%).

### 14.5 Trade-offs in practice

- **Size the cache from the hit-ratio curve.** Doubling the cache helps a lot while hits are rising steeply, and little once the popular set fits.
- **Pick the TTL from how stale an answer may be.** For a fare, a few minutes of staleness may be acceptable if the booking step re-checks the price; for a wallet balance, no cached answer is acceptable.
- **Invalidate where you can, use a TTL anyway.** Invalidation keeps data fresh; a TTL is a safety net for the invalidation you forgot.
- **Protect the database from the cache's failure.** If the cache empties (a restart), every lookup misses at once. Chapter 42 covers stampedes.

### 14.6 Common mistakes

- **Caching without measuring the hit ratio.** A cache with a 5% hit ratio adds a network hop and saves almost nothing.
- **Very long TTLs on data that changes.** The lab shows stale answers rising from 0.4% to 35% as the TTL goes from 5 minutes to a day.
- **Letting batch jobs share the cache with users.** A nightly scan can evict the entries users need in the morning.
- **Caching errors or empty results without a short TTL.** One failed lookup can be served for hours.

### 14.7 The lab: compare LRU, LFU, FIFO and random, and tune TTLs

**Goal.** Replay 200,000 fare searches over 2,000 routes with skewed popularity through five eviction policies, repeat with a nightly report mixed in, then measure hit ratio and stale answers for TTLs from 1 minute to a day while fares change.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch14_caching/fare_cache_lab.py` in the companion repository. Searches follow a Zipf distribution with a fixed seed. Each route's fare changes at random, on average every 6 hours.

LRU and FIFO differ by one line: LRU moves an entry to the back of the queue when it is used.

```python
for k in lookups:
    counts[k] += 1
    if k in cache:
        hits += 1
        if policy == "LRU":
            cache.move_to_end(k)
        continue
    if len(cache) >= capacity:
        if policy in ("LRU", "FIFO"):
            cache.popitem(last=False)     # LRU: least recent; FIFO: oldest insert
        elif policy == "LFU":
            del cache[min(cache, key=counts.__getitem__)]
        else:                             # Random
            del cache[rng.choice(list(cache))]
    cache[k] = True
```

In Part C, a hit is stale if the route's fare changed after the entry was fetched:

```python
if fetched is not None and now - fetched < ttl_s:
    hits += 1
    cache.move_to_end(k)
    ch = changes[k]
    if bisect.bisect_right(ch, now) > bisect.bisect_right(ch, fetched):
        stale += 1
    continue
```

**Steps.**

1. Run `python -m labs.ch14_caching.fare_cache_lab`.
2. Rank the policies in Part A, and compute each one's average latency with the formula in 14.3.
3. Compare Part A with Part B. Which policy loses the most to the nightly report, and why?
4. Double the cache: add `--capacity 200`. How much does each policy gain? Is it worth doubling the memory?
5. Make popularity less skewed: add `--zipf 0.6`. What happens to every hit ratio, and why?
6. In Part C, choose a TTL for fares if at most 1% of answers may be stale. What hit ratio does it give?

**Results to expect.**

| Policy (100 entries) | Part A: searches only | Part B: with nightly reports |
| --- | --- | --- |
| LRU | 50.6% | 46.1% |
| LFU | 63.2% | 58.1% |
| FIFO | 45.3% | 41.3% |
| Random | 45.2% | 41.1% |
| OPT (the limit) | 69.4% | 64.2% |

| TTL | Hit ratio | Stale answers |
| --- | --- | --- |
| 1 min | 41.9% | 0.05% |
| 5 min | 60.9% | 0.39% |
| 30 min | 71.0% | 2.19% |
| 2 hours | 72.0% | 7.16% |
| 1 day | 72.1% | 35.09% |

LFU comes within about 6 points of the best possible policy, because popularity in this workload is stable. Random is as good as FIFO. In Part B all policies lose ground, because the reports add 19,000 one-off lookups that rarely hit and push popular fares out. In Part C, the hit ratio stops improving after about 30 minutes while stale answers keep climbing: beyond that point, a longer TTL only makes the cache wrong more often.

**Check your work.**

- [ ] My hit ratios match both tables.
- [ ] I computed average latencies matching the worked example.
- [ ] I can explain why OPT is a limit and not a policy you can deploy.
- [ ] I chose a TTL in step 6 and can justify it with two numbers.

### 14.8 Exercises and review questions

**Recall**

1. Cache hits take 2 ms, database reads 40 ms, and the hit ratio is 80%. What is the average latency?
2. Why does a one-off scan hurt LRU more than LFU?
3. Name two ways to keep cached data fresh other than a TTL.

**Extend the lab**

4. Implement invalidation in Part C: when a fare changes, delete its cache entry. Measure the hit ratio and the stale answers with a 1-day TTL.
5. Change popularity halfway through the run: shuffle which routes are popular after 100,000 searches. How quickly does each policy recover?
6. Implement a simple scan-resistant policy: new entries enter a small probation area and move to the main cache only on their second hit. Compare it with LRU on Part B.

**Interview question**

7. "Our bus-booking app's database is at 90% CPU, mostly from fare lookups. Design a cache in front of it. How big, which eviction policy, what TTL, and what happens when a fare changes?"

### 14.9 Summary and further reading

- Average latency is set by the misses; raise the hit ratio before making the cache faster.
- Skewed popularity lets a small cache answer a large share of lookups.
- OPT shows the best possible hit ratio; LFU came closest here, and LRU is the usual default.
- One-off scans flush LRU caches; keep batch traffic away from user caches.
- Choose a TTL from the stale answers you can accept; past a point, longer TTLs only add staleness.

Further reading: László Bélády, "A study of replacement algorithms for a virtual-storage computer", *IBM Systems Journal*, 1966. Rajesh Nishtala et al., "Scaling Memcache at Facebook", NSDI, 2013.

## Chapter 15: Distributed caching

*Needs: Chapter 14. Time: about 1.5 hours to read, 1 hour for the lab.*

### 15.1 The problem

Every time a SIM card is used to open a mobile-money wallet, the operator checks its registration record. The records are cached across four cache servers, and each server holds a quarter of them. To decide which server holds a SIM's record, the code takes a hash of the SIM number and divides by four: the remainder picks the server.

Traffic grows, so the team adds a fifth cache server one evening. Within seconds, the registration database is flooded: almost every lookup misses. The new server did not take a fifth of the keys; four-fifths of all keys moved. This chapter shows why, and how consistent hashing moves only the keys it has to.

### 15.2 Learning goals

By the end of this chapter you will be able to:

- explain how keys are assigned to cache nodes by hashing;
- calculate the share of keys that move when a node is added under modulo hashing;
- explain how a hash ring assigns keys and why adding a node moves only its share;
- explain why virtual nodes are needed for an even spread;
- measure moved keys and load spread for both schemes.

### 15.3 Core ideas

**Partitioning a cache.** When one cache server is too small, keys are spread across several. Every client must agree, without asking anyone, which server holds a key. A hash function turns the key into a large number that looks random and is always the same for the same key.

**Modulo hashing.** Server = hash(key) mod N. It spreads keys evenly and is trivial to compute. The trouble is changing N: when N becomes N + 1, a key stays put only if hash mod N equals hash mod (N + 1), which happens for about 1 key in N + 1. So:

```latex
\text{moved share (modulo)} \approx \frac{N}{N + 1} \qquad \text{moved share (ideal)} = \frac{1}{N + 1}
```

Going from 4 to 5 servers moves about 80% of keys when only 20% had to move: the new server's fair share.

**Consistent hashing.** Place the nodes on a ring of hash values by hashing their names. A key belongs to the first node clockwise from the key's own hash. Adding a node inserts one point on the ring; it takes over only the keys between its point and the previous node's, and every other key stays where it was. Removing a node hands its keys to the next node clockwise.

**Virtual nodes.** With one point per node, the arcs between points are uneven: one node may own twice the average share, and a new node takes whatever arc it happens to land in. Giving each node many points (virtual nodes, often 100 to 200) averages out the arcs: each node owns many small arcs scattered round the ring, so load is close to even, and a new node takes a small slice from every other node.

**Uses.** Distributed caches, the key-value stores of Chapter 41, load balancers that keep a user on the same server (Chapter 16), and sharded databases (Chapter 21) all use this idea. Chapter 45 adds weights and bounded load.

*Diagram: On a ring, a new node takes only the keys just before it (four cache nodes on a ring, one added · one point per node)*

With one point per node, the new node takes whatever arc it lands in. Virtual nodes give each node many small arcs, so the arc taken is close to the fair share.

### 15.4 Worked example

Four cache nodes, one added.

| Scheme | Keys that move | Why |
| --- | --- | --- |
| Modulo | about 4/5 = 80% | a key stays only if hash mod 4 = hash mod 5 |
| Ideal | 1/5 = 20% | the new node's fair share, and nothing else |
| Ring, 1 point per node | whatever arc the new point lands in | could be 5% or 40% |
| Ring, 100 points per node | close to 20% | many small arcs average out |

With 10 nodes the gap widens: modulo moves about 10/11 = 91% of keys, the ideal is 1/11 = 9%.

### 15.5 Trade-offs in practice

- **Modulo is fine for a fixed number of nodes.** If the cluster never changes size, its perfect spread and simplicity win.
- **Use a ring when nodes come and go.** Autoscaling (Chapter 13) and failures both change the node count.
- **More virtual nodes cost memory and lookup time.** The ring has N × V points; a lookup is a binary search, so even 100,000 points are cheap.
- **Moving keys still costs misses.** Even 20% moved is a burst of misses for the database; add nodes at quiet times, or warm the new node first.

### 15.6 Common mistakes

- **Using the language's built-in hash.** Python's `hash()` of a string changes between runs; every client must compute the same hash. Use a stable one, such as MD5 or xxHash, truncated.
- **One point per node.** Load can be twice the average on one node.
- **Hashing on a value that changes.** Hash the stable key (the SIM number), not a mutable field.
- **Forgetting that a removed node's keys all move to one neighbour** when there are no virtual nodes, which can overload it.

### 15.7 The lab: add a node with modulo hashing, then with a ring

**Goal.** Place 100,000 SIM registration keys on four cache nodes, add a fifth, and count the keys that move under modulo hashing and under a ring with 1 and 100 points per node. Then measure how evenly each scheme spreads the load.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch15_distributed_caching/sim_cache_lab.py` in the companion repository. Keys are hashed with the first 8 bytes of MD5, so every run and every machine gets the same placement.

The ring keeps its points sorted and finds a key's owner with a binary search:

```python
class Ring:
    """Consistent hashing: each node owns the arc of the ring before each of its points."""

    def __init__(self, nodes, vnodes=1):
        self.points = sorted((h(f"{n}#{v}"), n) for n in nodes for v in range(vnodes))
        self.hashes = [p for p, _ in self.points]

    def owner(self, key_hash):
        i = bisect.bisect_right(self.hashes, key_hash) % len(self.points)
        return self.points[i][1]
```

**Steps.**

1. Run `python -m labs.ch15_distributed_caching.sim_cache_lab`.
2. Check the modulo result against the formula in 15.3.
3. Explain why the ring with one point per node moved almost twice the ideal share, while 100 points came close to it.
4. Find the fewest points per node that keep the largest node within 15% of the average: add `--points 10,20,30,50,70,100`. Does the spread fall steadily as points are added?
5. Start from ten nodes: add `--nodes 10`. How do the moved shares compare with the ideal 9.1% now?
6. Remove a node instead of adding one: `--remove cache-2` takes cache-2 out of the five-node ring. Under the ring with one point per node, where do the removed node's keys go? And with 100 points per node?

**Results to expect.**

| Adding a fifth node to four | Keys moved |
| --- | --- |
| Modulo hashing | 80.2% |
| Ring, 1 point per node | 38.9% |
| Ring, 100 points per node | 22.5% |
| Ideal | 20.0% |

| Five nodes | Largest node's load ÷ average |
| --- | --- |
| Modulo hashing | 1.01 |
| Ring, 1 point per node | 1.95 |
| Ring, 10 points | 1.46 |
| Ring, 100 points | 1.13 |
| Ring, 1,000 points | 1.07 |

Modulo hashing spreads load perfectly and moves four-fifths of the keys when a node is added. A ring with one point per node moves fewer keys but spreads them badly: one node holds almost twice its share, and the new node happened to land in a large arc. A hundred points per node gives both: close to the ideal number of moved keys, and the largest node within 13% of average. With `--nodes 10`, modulo moves 90.8% against an ideal of 9.1%.

With `--remove cache-2`, the ring with one point per node moves 16.6% of keys, all of them to cache-4; with 100 points per node it moves 18.1%, spread over the four remaining nodes (25%, 25%, 20% and 30%).

**Check your work.**

- [ ] My moved shares match the table.
- [ ] I can derive the modulo figure from N / (N + 1).
- [ ] I found the number of points per node that keeps load within 15% of average.
- [ ] In step 6, I saw all of the removed node's keys go to its clockwise neighbour.

### 15.8 Exercises and review questions

**Recall**

1. With modulo hashing, what share of keys moves when going from 9 nodes to 10?
2. Why does a ring with one point per node spread load unevenly?
3. Why must every client use the same hash function and the same list of nodes?

**Extend the lab**

4. Give one node twice the points of the others. What share of keys does it hold? (Chapter 45 calls this weighting.)
5. Make keys skewed: 1% of SIMs make half of all lookups. Measure the busiest node's share of lookups, not keys, with 100 points per node.
6. Implement rendezvous (highest random weight) hashing: each key goes to the node with the highest hash(node, key). Measure moved keys and spread.

**Interview question**

7. "A cache cluster for SIM registrations has 12 nodes and must survive one node failing at peak time without overloading the database. How do you assign keys, and what happens to the failed node's keys?"

### 15.9 Summary and further reading

- Modulo hashing spreads evenly but moves N/(N + 1) of keys when a node is added.
- Consistent hashing moves only the new node's share, about 1/(N + 1).
- Virtual nodes are what make a ring's load even; 100 or more per node is typical.
- Moved keys are cache misses, so add nodes at quiet times.
- Use a stable hash that every client computes the same way.

Further reading: David Karger et al., "Consistent Hashing and Random Trees: Distributed Caching Protocols for Relieving Hot Spots on the World Wide Web", STOC, 1997. David Thaler and Chinya Ravishankar, "Using Name-Based Mappings to Increase Hit Rates", *IEEE/ACM Transactions on Networking*, 1998.

## Chapter 16: Load balancing

*Needs: Chapters 2 and 13. Time: about 1.5 hours to read, 1 hour for the lab.*

### 16.1 The problem

Banks, SIM-card shops and mobile-money agents verify national ID numbers against a fleet of ten servers. A load balancer in front hands each check to a server, in turn. One morning a disk starts failing on one server, and it slows to half speed. Its dashboard still shows it as healthy. Within an hour, one check in ten takes over a minute, and agents queue customers out of the door.

The balancer was fair: every server got the same number of requests. That was the problem. This chapter compares four ways of choosing a server and shows which ones notice that a server is struggling.

### 16.2 Learning goals

By the end of this chapter you will be able to:

- explain what a load balancer does and where it sits;
- describe round robin, random, least connections and power of two choices;
- explain why balancing by count fails when servers differ in speed;
- explain why sampling two servers is almost as good as checking all of them;
- compare p50 and p99 latency for the four algorithms with a slow server in the fleet.

### 16.3 Core ideas

**What a load balancer does.** It accepts connections or requests and forwards each one to a server in a pool, so that clients see one address and the pool can grow, shrink and lose members. Layer 4 balancers forward TCP connections; layer 7 balancers read HTTP and can route by path or header (Chapter 25). Health checks remove dead servers; Chapter 39 builds one.

**Four ways to pick a server.**

- **Round robin:** servers in turn. Even counts, no knowledge of how busy each server is.
- **Random:** any server. Even on average, with random bunching.
- **Least connections (least outstanding requests):** the server with the fewest requests in progress. Adapts to slow servers, because a slow server holds on to its requests longer, so its count rises and it gets fewer new ones. It needs an up-to-date count for every server, which is hard when there are many balancers.
- **Power of two choices:** pick two servers at random and send the request to the less busy one. It needs only two counts per decision, and it works well with many independent balancers.

**Why counts are not enough.** Round robin sends each server 1/n of the requests. If one server runs at half speed, it receives the same share as the others with half the capacity. At 80% total load, a healthy server runs at 76/100 of capacity, but the slow one at 76/50: more than 100%. Its queue grows without limit, and every request sent to it waits behind all the earlier ones. That is Chapter 2's 1/(1 − ρ) with ρ > 1.

**The power of two choices.** Picking the less busy of two random servers sounds like a small improvement on random. It is a large one: in theory, the longest queue drops from about log n / log log n to about log log n. In practice, a slow server is quickly avoided, because whenever it is one of the two sampled, its long queue loses the comparison.

**Sticky routing.** Some requests must go to the same server each time (a session held in memory, a cache partition). Hashing the user or key to a server (Chapter 15) gives stickiness, at the cost of uneven load.

*Diagram: Power of two choices: sample two servers, send to the less busy one (power of two choices, one decision)*

Least connections compares all ten counts on every request; power of two compares two. Both read the same signal, requests in progress, which is what round robin ignores.

### 16.4 Worked example

Ten servers handle 100 checks a second each at full speed; one runs at half speed. Total capacity: 9 × 100 + 50 = 950 checks a second. At 80% load, 760 checks a second arrive.

| Algorithm | Checks/s sent to the slow server | Its utilisation |
| --- | --- | --- |
| Round robin or random | 760 / 10 = 76 | 76 / 50 = 152%: its queue grows without limit |
| Least connections, power of two | fewer, as its queue grows | settles below 100% |

With round robin, 10% of all checks land on a server that can never catch up. Their wait grows for as long as the overload lasts, so the fleet's p99 is set by how long the morning has been running, not by the servers.

### 16.5 Trade-offs in practice

- **Least connections when one balancer sees everything.** It is the best of the four, but needs exact counts.
- **Power of two with many balancers.** Each balancer keeps its own counts; sampling two copes with counts that are a little out of date.
- **Round robin only for identical servers and identical requests.** Any difference in speed or request size breaks it.
- **Weight by capacity when servers differ by design.** A server with twice the cores gets twice the weight, but weights do not fix a server that slows down unexpectedly.
- **Combine with health checks and outlier detection.** Remove servers whose error rate or latency is far above their peers'.

### 16.6 Common mistakes

- **Trusting "healthy" health checks.** A server that answers the health check can still be slow.
- **Round robin across servers of different sizes.** The smallest server sets the fleet's tail latency.
- **Counting connections when requests vary.** One connection may carry a heavy report, another a tiny check; count outstanding requests where you can.
- **Watching the average.** The p50 can look fine while the p99 is minutes long.

### 16.7 The lab: compare four algorithms at p99

**Goal.** Send 200,000 ID checks to ten servers, one of them at half speed, at 80% of total capacity, and compare the p50 and p99 latency of round robin, random, least connections and power of two choices.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch16_load_balancing/id_verify_lab.py` in the companion repository. Checks arrive at random (Poisson) and take 10 ms on average on a healthy server, 20 ms on the slow one. Each server works through its own queue in order.

The four choices differ only in how they pick `s`:

```python
if algorithm == "round robin":
    s = rr; rr = (rr + 1) % servers
elif algorithm == "random":
    s = rng.randrange(servers)
elif algorithm == "least connections":
    s = min(range(servers), key=lambda i: len(in_flight[i]))
elif algorithm == "power of two":
    a, b = rng.sample(range(servers), 2)
    s = a if len(in_flight[a]) <= len(in_flight[b]) else b
```

**Steps.**

1. Run `python -m labs.ch16_load_balancing.id_verify_lab`.
2. Explain why round robin's p50 looks reasonable while its p99 is about two minutes.
3. Make all servers healthy: add `--slow 0`. Which algorithms are still far apart, and why is random worse than round robin?
4. Lower the load: add `--load 0.5`. Does round robin recover? Compute the slow server's utilisation to explain.
5. Raise the load with healthy servers: add `--slow 0 --load 0.95`. How do the gaps between algorithms change?
6. Make the counts stale: change least connections to use counts from 50 ms ago. How much of its advantage does it keep?

**Results to expect.**

| Algorithm | p50 (ms) | p99 (ms) |
| --- | --- | --- |
| Round robin | 20.0 | 122,843.9 |
| Random | 32.4 | 123,447.5 |
| Least connections | 10.1 | 72.4 |
| Power of two | 17.4 | 99.9 |

With one slow server, round robin and random push 152% of its capacity at it, and the 1% of checks with the worst luck wait about two minutes, growing for as long as the run lasts. Least connections and power of two notice the slow server's growing queue and send it less. With `--slow 0`, round robin's p99 is 133.9 ms, random's 236.5 ms, least connections' 58.9 ms and power of two's 81.0 ms. At `--load 0.5` with the slow server, round robin's p99 is still 720.5 ms, because the slow server runs at 47.5/50 = 95% of its capacity.

**Check your work.**

- [ ] My table matches.
- [ ] I computed the slow server's utilisation under round robin at 80% and 50% load.
- [ ] I can explain why power of two is nearly as good as least connections with far less information.
- [ ] My stale-count experiment in step 6 shows how much least connections depends on fresh counts.

### 16.8 Exercises and review questions

**Recall**

1. Eight servers handle 200 requests a second each; one slows to 100. At 70% of total capacity, what is its utilisation under round robin?
2. Why does least connections send fewer requests to a slow server?
3. When would you choose power of two choices over least connections?

**Extend the lab**

4. Add weighted round robin with the slow server at weight 0.5. Compare it with least connections when the slow server unexpectedly recovers to full speed halfway through.
5. Run three independent balancers, each seeing only its own in-flight counts. Compare least connections and power of two.
6. Add outlier ejection: remove a server from rotation for 30 seconds when its recent mean latency is more than three times the fleet median, ejecting at most one server at a time. How close does round robin with ejection get to least connections?

**Interview question**

7. "Our ID verification API runs behind four load balancers in front of 40 servers. Occasionally one server becomes slow and our p99 jumps. Design the balancing and the health checking."

### 16.9 Summary and further reading

- Balancing by count ignores speed; a slow server under round robin can be overloaded while the rest are idle.
- Least connections adapts to slow servers but needs fresh counts for every server.
- Power of two choices gets most of that benefit from two samples.
- Watch p99, and pair balancing with health checks and outlier ejection.

Further reading: Michael Mitzenmacher, "The Power of Two Choices in Randomized Load Balancing", *IEEE Transactions on Parallel and Distributed Systems*, 2001. Betsy Beyer et al. (eds.), *Site Reliability Engineering*, O'Reilly, 2016, the chapters on load balancing in the datacenter.

## Chapter 17: SQL vs NoSQL

*Needs: Chapters 4 and 12. Time: about 1.5 hours to read, 1 hour for the lab.*

### 17.1 The problem

A produce marketplace lets farmers list maize, beans, coffee and matooke for buyers. Each farmer belongs to a cooperative, and each listing page shows the crop, the farmer and the cooperative's name and district. There are 40 cooperatives, 2,000 farmers and 8,000 listings.

The team argues about storage. One side wants tables joined on every page view. The other wants each listing stored as one document with everything the page needs, so a page is a single read. Both are right about the listing page. Then a cooperative changes its name, and the two designs stop looking alike.

### 17.2 Learning goals

By the end of this chapter you will be able to:

- describe the relational model and normalisation, and what a join costs;
- describe document, key-value, wide-column and graph stores, and what each is good at;
- explain denormalisation, and the update and consistency costs it creates;
- choose a model from access patterns, not from fashion;
- measure the work a page view and a rename take in each model, and what a crash does to each.

### 17.3 Core ideas

**The relational model** stores data in tables with a fixed set of columns and links rows by keys. Normalisation means storing each fact once: a cooperative's name lives in one row of `coops`, and listings refer to it by id. Reads that need related data join tables. Writes change one place. Transactions (Chapter 4) cover many rows and tables.

**NoSQL** names several families that relax parts of that model:

- **Document stores** keep self-contained documents (JSON), often with nested data. A listing document can embed its farmer and cooperative.
- **Key-value stores** map a key to an opaque value. Fastest and simplest; you can only look up by key (Chapter 41).
- **Wide-column stores** keep rows with many, sparse columns, partitioned by key, built for very high write rates.
- **Graph stores** keep nodes and edges for queries that follow relationships many steps deep.

**Denormalisation** copies data into the places that read it, so a read needs no join. The price is paid on writes: every copy must be updated when the fact changes, and if the update stops halfway, the copies disagree. Many document stores give transactions only within one document, so updating 200 documents is 200 separate writes.

**Schema.** Relational databases check a schema on write. Document stores usually accept any document, which makes change easy and pushes validation into the application: the schema still exists, in your code.

**Choosing.** Start from the access patterns (Chapter 12). Data read together as one unit, rarely shared and rarely changed in many places, suits documents. Data shared by many records, changed in one place, or queried in many different ways suits tables. Many systems use both.

*Diagram: Store the cooperative's name once, or in all 200 of its listings (Cooperative 07 in both models)*

Both models answer a listing page correctly. They differ in where the cooperative's name lives, and so in what a rename costs.

### 17.4 Worked example

Cooperative 07 has 50 farmers with 4 listings each: 200 listings.

| Operation | Relational (normalised) | Document (listing embeds its cooperative) |
| --- | --- | --- |
| Show one listing page | 1 query joining 3 tables | 1 read of 1 document |
| Rename the cooperative | update 1 row | rewrite 200 documents |
| Crash halfway through the rename | the 1-row transaction either happened or did not | some listings show the old name, some the new |
| Total kg of maize per district | one GROUP BY query | read every document, or keep a separate summary |

The join costs a little on every page view. Denormalisation costs on every change to shared data, and it can leave the data inconsistent.

### 17.5 Trade-offs in practice

- **Embed what belongs to one parent and changes with it.** A listing's photos and price history belong in the listing document.
- **Reference what is shared.** A cooperative is shared by 200 listings; store its id and look the name up, or accept a rename job.
- **If you denormalise, make the update job safe.** It must be resumable (skip documents already updated) and idempotent, and readers must tolerate a mix while it runs.
- **Relational databases scale further than their reputation.** With indexes, replicas and caching (Chapters 14 and 18), a relational database handles most products. Choose NoSQL for a specific need: very high write rates, flexible schemas, or key-value speed.

### 17.6 Common mistakes

- **Choosing a store before listing the queries.** The model follows the access patterns.
- **Embedding shared, changeable data without a rename plan.** Names, prices and addresses change.
- **Assuming multi-document updates are atomic.** In many document stores they are not; check before relying on it.
- **Joining in application code across many round trips.** If every page needs five lookups, either join in the database or embed.

### 17.7 The lab: compare a join with a document, then rename a cooperative in both

**Goal.** Load the same marketplace into a relational schema and a document schema, compare a listing page in each, rename a cooperative in each, then crash the document rename halfway and count the listings showing each name.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch17_sql_vs_nosql/marketplace_lab.py` in the companion repository. Both models live in SQLite: the document model stores each listing as a JSON text column and uses SQLite's JSON functions, which behave like a simple document store.

The relational listing page joins three tables:

```python
def listing_page_sql(db, lid):
    return db.execute("""SELECT l.crop, l.kg, l.price_ugx, f.name, c.name, c.district
                         FROM listings l JOIN farmers f ON f.id = l.farmer_id
                         JOIN coops c ON c.id = f.coop_id WHERE l.id = ?""", (lid,)).fetchone()
```

The document rename must find and rewrite every listing that embeds the cooperative, saving each document on its own, as a store without multi-document transactions would:

```python
def rename_docs(db, coop_id, new_name, crash_after=None):
    ids = [r[0] for r in db.execute(
        "SELECT id FROM docs WHERE json_extract(body, '$.coop.id') = ?", (coop_id,))]
    done = 0
    for i in ids:
        if crash_after is not None and done == crash_after:
            break
        db.execute("UPDATE docs SET body = json_set(body, '$.coop.name', ?) WHERE id = ?", (new_name, i))
        db.commit()                                    # each document saved on its own
        done += 1
    return done, len(ids)
```

**Steps.**

1. Run `python -m labs.ch17_sql_vs_nosql.marketplace_lab`.
2. In Part A, confirm that both models return the same listing page, and count the reads each needs.
3. In Part B, compare the work of the rename: rows updated against documents rewritten.
4. In Part C, explain what a buyer browsing Cooperative 07's listings sees after the crash. Then crash later: add `--crash-after 150`.
5. Make the document rename resumable: change it to skip documents that already show the new name, rerun it after the crash, and confirm every listing shows one name.
6. Add the query "total kg of maize offered per district" to both models. How many documents must the document model read?

**Results to expect.**

| Part | Relational | Document |
| --- | --- | --- |
| A: one listing page | 1 query joining 3 tables | 1 read of 1 document; same answer |
| B: rename Cooperative 07 | 1 row updated | 200 of 200 documents rewritten |
| C: rename crashes after 80 documents | (not affected) | 120 listings show "Cooperative 07", 80 show "Elgon Hills Growers" |

Both models answer the listing page identically, and the document model does it in one read. The rename shows the cost of that convenience: 200 writes instead of 1, and after a crash, one cooperative appears under two names on the same marketplace.

**Check your work.**

- [ ] My counts match the table.
- [ ] I can explain why the relational rename cannot leave a mix of names.
- [ ] With `--crash-after 150` I saw 50 old names and 150 new.
- [ ] My resumable rename in step 5 finishes with every listing showing the new name.

### 17.8 Exercises and review questions

**Recall**

1. What does normalisation mean, and what does it cost on reads?
2. Name the four NoSQL families and one good use for each.
3. Why is a denormalised rename risky in a store without multi-document transactions?

**Extend the lab**

4. Store a reference instead: listings keep only the cooperative's id, and the page makes a second lookup for the name. Count reads per page and writes per rename.
5. Add a "price history" of 20 entries to each listing. Which model makes "show a listing with its history" simpler?
6. Time 10,000 listing-page reads in each model. Is the join's cost noticeable at this size?

**Interview question**

7. "Design the data model for a produce marketplace where buyers browse listings, farmers update prices daily, and cooperatives occasionally rename or merge. Which data do you embed, which do you reference, and why?"

### 17.9 Summary and further reading

- Normalised tables store each fact once: cheap writes, joins on read.
- Documents embed related data: one read per page, many writes per shared change.
- Without multi-document transactions, a crashed update leaves copies disagreeing.
- Choose the model from the access patterns; many systems use both.

Further reading: E. F. Codd, "A Relational Model of Data for Large Shared Data Banks", *Communications of the ACM*, 1970. Martin Kleppmann, *Designing Data-Intensive Applications*, O'Reilly, 2017, the chapter on data models and query languages.

## Chapter 18: Database scaling

*Needs: Chapters 2, 12 and 14. Time: about 1.5 hours to read, 1 hour for the lab.*

### 18.1 The problem

A school-fees platform lets parents check what they owe and pay by mobile money. For most of the term it is quiet. On the first days of term, parents in every district check balances and pay at once: 2,400 balance checks and 300 payments a second at the peak, against one database that can serve 1,500 queries a second.

The obvious fix is more database machines. Writes, though, cannot simply be spread: every machine that answers balance questions must know about every payment. This chapter is about what each scaling technique buys, what it costs, and the bug that read replicas bring with them.

### 18.2 Learning goals

By the end of this chapter you will be able to:

- list the ways to scale a database and say which load each one relieves;
- size a tier of read replicas, counting the writes every replica must apply;
- explain replication lag and the stale reads it causes;
- apply read-your-writes routing and measure what it costs the primary;
- recognise a write-heavy load that replicas cannot fix.

### 18.3 Core ideas

**Do less work first.** Before adding machines, remove work: an index that turns a scan into a lookup (Chapter 12), a cache in front of hot reads (Chapter 14), a query that fetches only the columns it needs. These are cheap and often enough.

**Vertical scaling** moves the database to a bigger machine. It needs no change to the application and keeps one copy of the data, which is why it comes first. It stops at the largest machine you can buy, and that machine is a single point of failure.

**Connection pooling.** Each database connection costs memory and a process or thread on the server. Thousands of application workers each holding a connection can exhaust the server before any query runs. A pool keeps a bounded number of connections open and lends them to workers in turn.

**Read replicas.** The primary takes every write and ships a log of changes to one or more replicas, which serve reads. Every replica must apply every write, so its load is its share of the reads plus all of the writes:

```latex
\text{replica load} = \frac{R}{n} + W \qquad\qquad n \ge \frac{R}{C_r - W}
```

where R is the read rate, W the write rate, n the number of replicas and C\_r one replica's capacity. As W approaches C\_r, the number of replicas needed grows without limit: replicas divide reads, never writes.

**Replication lag** is the time between a write committing on the primary and appearing on a replica. It is usually under a second and grows under load. A parent who pays and then checks their balance on a replica may see the old balance and pay again.

**Read-your-writes** routing sends a user's reads to the primary for a short window after that user writes, so they always see their own change. It costs primary capacity, and it works only when the router can tell that the reader is the writer.

**Splitting the data.** When writes outgrow one primary, the data itself must be divided: by function (payments in one database, school records in another) or by key (Chapter 21, sharding).

*Diagram: Every replica applies every write, so replicas divide only the reads (database tier with three read replicas · term-start peak)*

With three replicas each carries 1,100 queries a second, under its 1,200 capacity. With two, each would carry 1,500: the 300 applied writes push them over, though the reads alone would just fit.

### 18.4 Worked example

R = 2,400 reads/s, W = 300 writes/s, C\_r = 1,200/s. The formula gives n ≥ 2,400 / (1,200 − 300) = 2.67, so three replicas; add a fourth as a spare and for headroom.

| Replicas | Primary load | Each replica's load | Replica mean response (M/M/1) |
| --- | --- | --- | --- |
| 0 | 2,700/s | (none) | overloaded |
| 2 | 300/s | 1,500/s | overloaded |
| 3 | 300/s | 1,100/s | 10.0 ms |
| 4 | 300/s | 900/s | 3.3 ms |

Now suppose payments rise to 1,300/s. Every replica applies 1,300 writes a second, more than its capacity, before serving one read. No number of replicas helps; the writes must be split.

### 18.5 Trade-offs in practice

- **Vertical first, replicas second.** A bigger machine is simplest. Replicas add capacity for reads and a standby for failover, at the price of lag.
- **Replicas are eventually consistent.** Decide, page by page, which reads may be a second old (a school's fee schedule) and which may not (a parent's balance just after paying).
- **Caching and replicas solve the same problem.** A cache is cheaper per read but staler and needs invalidation; replicas are fresher and keep full query power.
- **Writes need a different tool.** Batching, queueing (Chapter 9) and sharding (Chapter 21) reduce or divide writes; replicas do not.

### 18.6 Common mistakes

- **Sizing replicas on reads alone.** Every replica applies every write; leave room for it.
- **Reading your own write from a replica.** The user sees the old value and acts on it, here by paying twice.
- **No limit on connections.** Autoscaled application servers open more connections than the database can hold; pool them.
- **Ignoring lag until an incident.** Monitor it, and take a replica out of rotation when it falls too far behind.

### 18.7 The lab: size a replica tier, then catch a stale balance

**Goal.** Size a read-replica tier for the term-start peak, see why replicas cannot absorb a write-heavy load, then measure how often parents see an old balance after paying and what read-your-writes routing costs.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch18_database_scaling/fees_db_lab.py` in the companion repository. Part A uses the M/M/1 formula from Chapter 2 for mean response time; Part B simulates 20,000 parents paying and then checking their balance.

The load on each machine follows the formula in 18.3:

```python
def tier_load(replicas, read_rate=READ_RATE, write_rate=WRITE_RATE):
    """Queries per second on the primary and on each replica."""
    if replicas == 0:
        return read_rate + write_rate, None
    return write_rate, read_rate / replicas + write_rate      # replicas apply every write
```

Part B draws a replication lag and a think time for each parent. A read is stale if it reaches a replica before the payment does:

```python
    for _ in range(n):
        lag = 0.05 + rng.expovariate(1 / mean_lag_s)          # time until the replica has the payment
        think = rng.expovariate(1 / mean_think_s)             # time until the parent checks
        same_session = rng.random() >= other_device_share
        if same_session and think < ryw_window_s:
            to_primary += 1                                   # primary always has the payment
        elif think < lag:
            stale += 1
```

**Steps.**

1. Run `python -m labs.ch18_database_scaling.fees_db_lab`.
2. In Part A, read the primary's load with no replicas. Is it overloaded?
3. Two replicas each take 1,200 reads a second, exactly their capacity. Why are they overloaded? How many replicas does the peak need?
4. Make payments the heavy part: add `--write-rate 1300`. What happens at every replica count, and what does that tell you about the next step?
5. In Part B, record the share of parents who see their old balance with every read on a replica, and with read-your-writes for 5 seconds. How many extra reads a second does the primary take?
6. Some parents pay on one phone and check on another: add `--other-device-share 0.3`. Why does read-your-writes no longer protect them?
7. Make the replicas slower to catch up: add `--mean-lag-s 3`. What happens to both stale shares?

**Results to expect.**

| Part | Result |
| --- | --- |
| A: 0 replicas | primary 2,700/s, overloaded |
| A: 2 replicas | 1,500/s each, overloaded |
| A: 3 / 4 replicas | 1,100/s each, 10.0 ms / 900/s each, 3.3 ms |
| A: `--write-rate 1300`, 4 replicas | 1,900/s each, overloaded at every count |
| B: all reads to replicas | 22.4% see their old balance |
| B: read-your-writes, 5 s | 0.0% stale; 81.3% of these reads to the primary (+244 reads/s) |
| B: `--other-device-share 0.3` | 6.8% stale |

Replicas fix the read peak with three machines, but only because writes are a small share; at 1,300 writes a second they cannot. Replicas also add a bug that did not exist with one database, and read-your-writes removes it for 244 extra primary reads a second, as long as the router can see who wrote.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can explain why two replicas are overloaded when the reads alone would fit.
- [ ] I can say why `--write-rate 1300` defeats any number of replicas.
- [ ] I can explain the 6.8% left over with a second phone.

### 18.8 Exercises and review questions

**Recall**

1. Why do read replicas not increase write capacity?
2. What is replication lag, and what does a parent see because of it?
3. Name five ways to scale a database, cheapest first.

**Extend the lab**

4. Put a cache (Chapter 14) in front of balance checks that answers 60% of them. How many replicas does the peak need now, and what must read-your-writes also bypass?
5. Keep reads at 2,400 a second and raise writes: 300, 600, 900, 1,100, 1,200. How many replicas does each need, and at what mean response time?
6. Shorten the read-your-writes window to 1 second. What share of parents now see a stale balance, and how much primary load do you save?

**Interview question**

7. "Design the database tier for a school-fees platform whose load rises tenfold in the first three days of each term. Reads outnumber writes eight to one. What do you do first, how do you size it, and what do you watch?"

### 18.9 Summary and further reading

- Remove work first (indexes, caching), then scale up, then add replicas.
- Every replica applies every write: size replicas as R / (C\_r − W), and expect replicas to fail as writes approach a replica's capacity.
- Replication lag makes replicas eventually consistent; route a user's reads to the primary just after they write.
- When writes outgrow one primary, split the data (Chapter 21).

Further reading: Douglas Terry et al., "Session Guarantees for Weakly Consistent Replicated Data", Parallel and Distributed Information Systems (PDIS), 1994, which named read-your-writes. Martin Kleppmann, *Designing Data-Intensive Applications*, O'Reilly, 2017, the chapter on replication.

## Chapter 19: Data replication

*Needs: Chapters 3, 4 and 18. Time: about 1.5 hours to read, 1 hour for the lab.*

### 19.1 The problem

A savings and credit cooperative takes deposits and withdrawals at its branches. Each branch runs its own database so tellers keep working when the line to head office drops. The ledger must survive the loss of the branch server: a member who was handed a receipt must find that deposit in the books tomorrow.

So the branch copies its ledger to head office and to a second site. The question is when to tell the teller "done": as soon as the branch has written the deposit, or only once a copy exists somewhere else. The first is fast and can lose money that a member was told is safe. The second is slow and can stop the branch.

### 19.2 Learning goals

By the end of this chapter you will be able to:

- describe leader-follower replication through an ordered log;
- compare asynchronous, semi-synchronous and synchronous acknowledgement in latency, durability and availability;
- explain failover, why it promotes the most up-to-date follower, and what split brain is;
- name multi-leader and leaderless replication and the conflicts they bring;
- measure acknowledged-but-lost transactions in a crash.

### 19.3 Core ideas

**Leader and followers.** One node, the leader, accepts writes. It appends each change to a log and ships the log, in order, to followers, which apply it. Because entries arrive in order, each follower holds a prefix of the leader's log: everything up to some point, nothing after.

**When to acknowledge.**

- *Asynchronous*: acknowledge once the leader has written the entry. Fast; anything not yet shipped is lost if the leader dies.
- *Synchronous*: acknowledge once every follower confirms. Nothing acknowledged is lost, but every write waits for the slowest follower, and if one follower is unreachable, writes stop.
- *Semi-synchronous*: acknowledge once at least one follower confirms. Nothing acknowledged is lost provided failover picks the right follower, and one slow or dead follower does not stop writes.

**Failover.** When the leader dies, a follower is promoted. Choose the one with the longest log: since every follower holds a prefix, the longest prefix contains every entry any follower has, including every semi-synchronously acknowledged one. Clients must then be pointed at the new leader.

**Split brain.** If the old leader was only cut off, not dead, it may come back still believing it leads, and two ledgers diverge. Fencing prevents this: each leader gets a rising term number, and storage or clients refuse writes carrying an old term. Consensus protocols such as Raft (see further reading) make election and fencing rigorous.

**Other topologies.** *Multi-leader* replication lets each site accept writes and exchange them, which suits branches that must work offline but creates conflicts: two branches change the same account. *Leaderless* replication writes to several nodes and reads from several, using quorums (Chapter 7). Both trade conflicts for availability.

**Catch-up.** A follower that was down resumes from the last log position it applied. The leader must keep the log at least that long, or the follower needs a full copy.

*Diagram: The later the acknowledgement, the less a crash can lose (a branch leader and two followers · where each mode acknowledges)*

Each mode moves the acknowledgement further right. The further right, the more copies exist when the teller hears "done", and the longer the teller waits.

### 19.4 Worked example

At 50 deposits a second, an entry takes about 0.15 seconds on average to reach head office once queueing on the link is counted. So under async roughly 50 × 0.15 ≈ 8 deposits are in flight at any moment: written at the branch, acknowledged to tellers, not yet at a follower. A crash loses about that many. The lab measures 11; the exact count depends on the moment of the crash (exercise 6 finds 9 to 12).

| Mode | Ack p50 | Ack p99 | Acknowledged, then lost in the crash | If the second site is down |
| --- | --- | --- | --- | --- |
| Async | 2.0 ms | 2.0 ms | 11 | keeps going, 12 lost |
| Semi-sync | 266.5 ms | 454.7 ms | 0 | keeps going, 0 lost |
| Sync | 561.1 ms | 963.3 ms | 0 | stops: no deposit acknowledged |

### 19.5 Trade-offs in practice

- **Durability costs a round trip.** Semi-sync adds one round trip to the nearest follower to every write; sync adds one to the slowest.
- **Sync needs more followers, not fewer.** Waiting for all of two followers makes either one able to stop the branch. Wait for a majority of three instead.
- **Place the semi-sync follower close.** A nearby site keeps the added latency small; ship to distant sites asynchronously.
- **Failover is the risky moment.** Automatic failover recovers fast but can promote the wrong node or cause split brain; manual failover is slow but deliberate. Either way, fence the old leader.

### 19.6 Common mistakes

- **Calling async replication a backup.** It copies mistakes within a second and loses the newest writes in a crash.
- **Promoting whichever follower answers first.** Promote the one with the longest log, or lose acknowledged entries.
- **Synchronous replication to every follower.** One slow link stalls every write.
- **No fencing.** An old leader that returns writes into a ledger that has moved on.

### 19.7 The lab: crash a branch leader under three acknowledgement modes

**Goal.** Replicate a branch ledger to two followers, crash the leader after 30 seconds, promote the most up-to-date follower, and count acknowledged deposits that are gone, under async, semi-sync and sync. Then take a follower down and see which modes keep the branch open.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch19_data_replication/sacco_log_lab.py` in the companion repository. Network delays are a fixed floor plus random jitter, and each link delivers entries in order.

For each deposit, the leader commits, ships the entry to each reachable follower, and acknowledges according to the mode:

```python
        commit = t + LOCAL_COMMIT
        arrivals = {}
        for f in names:
            if f in down:
                continue
            a = max(last_arrival[f], commit + delay(f)) + FOLLOWER_WRITE
            last_arrival[f] = a
            arrivals[f] = a
        acks = sorted(a + delay(f) for f, a in arrivals.items())  # reply travels back
        need = {"async": 0, "semi-sync": 1, "sync": len(names)}[mode]
        if need == 0:
            ack = commit
        elif len(acks) >= need:
            ack = acks[need - 1]
        else:
            ack = None                           # cannot be acknowledged: teller waits
```

At the crash, the follower holding the longest prefix is promoted, and any acknowledged entry beyond that prefix is lost:

```python
    acked = [e for e in log if e[3] is not None and e[3] <= crash_at]
    # Promote the follower holding the longest prefix of the log at the crash.
    held = {f: sum(1 for e in log if f in e[2] and e[2][f] <= crash_at) for f in names if f not in down}
    promoted = promote or (max(held, key=held.get) if held else None)
    kept = held.get(promoted, 0)
    lost = [e for e in acked if e[0] >= kept]
```

**Steps.**

1. Run `python -m labs.ch19_data_replication.sacco_log_lab`.
2. Record each mode's acknowledgement p50 and p99, and how many acknowledged deposits are lost.
3. Semi-sync and sync show deposits still "waiting" at the crash. What should the teller's application do about them?
4. Take the second site down: add `--down "second site"`. Which modes keep taking deposits, and which lose any?
5. Take head office down instead: `--down "head office"`. What happens to semi-sync's latency, and to async's loss?
6. Quadruple the load: `--rate 200`. How does async's loss change?

**Results to expect.**

| Run | Async lost | Semi-sync ack p50 | Sync |
| --- | --- | --- | --- |
| Default | 11 | 266.5 ms, 0 lost | p50 561.1 ms, 0 lost |
| `--down "second site"` | 12 | 267.5 ms, 0 lost | 0 deposits acknowledged |
| `--down "head office"` | 21 | 549.6 ms, 0 lost | 0 deposits acknowledged |
| `--rate 200` | 53 | 323.0 ms, 0 lost | p50 690.4 ms, 0 lost |

Async is the fastest and the only mode that loses money a member was told is safe. Sync loses nothing and closes the branch when one link fails. Semi-sync keeps both properties, at the price of a round trip to the nearest follower.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can explain why the longest-log follower holds every semi-sync acknowledged deposit.
- [ ] I can say what the teller's application does with a deposit whose outcome is unknown.
- [ ] I can explain why sync with one follower down acknowledges nothing.

### 19.8 Exercises and review questions

**Recall**

1. What is the difference between asynchronous and synchronous acknowledgement, in latency and in what a crash loses?
2. Why does failover promote the follower with the longest log?
3. What is split brain, and how does fencing prevent it?

**Extend the lab**

4. Run async at 25, 50, 100 and 200 deposits a second. How does the loss grow, and what does it depend on?
5. Use the `promote` argument of `run()` to promote each follower in turn, under async and semi-sync. What does choosing the wrong follower cost?
6. Crash the leader at 10, 30 and 50 seconds. Does a longer run lose more?

**Interview question**

7. "A savings cooperative has 40 branches on unreliable links. Members must never lose an acknowledged deposit, and tellers must keep working when head office is unreachable. Design the replication."

### 19.9 Summary and further reading

- A leader ships an ordered log; each follower holds a prefix of it.
- Async acknowledges fast and loses what was in flight; sync loses nothing and stops when a follower does; semi-sync loses nothing acknowledged and survives one follower failing.
- Promote the follower with the longest log, and fence the old leader.
- Multi-leader and leaderless replication buy availability with conflicts.

Further reading: Diego Ongaro and John Ousterhout, "In Search of an Understandable Consensus Algorithm", USENIX ATC, 2014 (Raft). Martin Kleppmann, *Designing Data-Intensive Applications*, O'Reilly, 2017, the chapter on replication.

## Chapter 20: Data redundancy

*Needs: Chapters 11 and 19. Time: about 1.5 hours to read, 1 hour for the lab.*

### 20.1 The problem

A regional referral hospital keeps its patient records, scans and laboratory results on 1,800 disks. Disks fail: a few dozen a year at this size. Each failure must cost nothing but a replacement disk; no patient's history may be lost.

The simplest protection is to keep three copies of everything, which triples the storage bill. Parity and erasure codes keep the data safe with far less extra storage, but they change how long repairs take and how many failures at once the hospital can survive. This chapter compares them with numbers: storage overhead against the expected years between data-loss events.

### 20.2 Learning goals

By the end of this chapter you will be able to:

- explain how XOR parity rebuilds a lost block, and why it cannot rebuild two;
- compare replication, parity and erasure coding in storage overhead, failures tolerated and repair cost;
- estimate a scheme's data-loss rate from the disk failure rate and the repair time;
- check an estimate against a simulation, and say when it stops being valid;
- separate redundancy from backup.

### 20.3 Core ideas

**Redundancy** stores extra information so that losing a part loses nothing. It protects against failed hardware. It does not protect against deletion, corruption or ransomware: those are copied faithfully to every copy. That is backup's job: separate, older, ideally immutable copies.

**Replication** keeps full copies on different disks. Three copies survive any two failures and cost 200% extra storage. A repair copies one disk's worth of data from a surviving copy.

**XOR parity.** Split the data into k blocks and store one more: their bytewise XOR. Since x ⊕ x = 0, XOR of all the surviving blocks gives back any one missing block, data or parity. 4+1 parity costs 25% extra and survives one failure. RAID 5 works this way.

**Erasure coding** generalises parity: k data blocks plus m coded blocks, any k of which rebuild the rest (Reed-Solomon codes do this). 6+3 survives any three failures for 50% extra. The cost moves to repairs: rebuilding one block reads k others, across the network.

**Failure domains.** The blocks of one group must sit on disks that fail independently: different enclosures, power feeds, racks, ideally different purchase batches. Otherwise one event takes several blocks at once.

**How often is data lost?** With n disks per group, each failing at rate λ, and repair time r, data is lost when more than m disks of a group fail within overlapping repairs. When λr is small:

```latex
\text{loss rate per group} \approx n\lambda \prod_{j=1}^{m} \frac{(n-j)\,\lambda r}{j}
```

The rate grows with the repair time to the power m: halve the repair time and 4+1 parity loses data half as often, 6+3 erasure coding eight times less often.

*Diagram: One parity block rebuilds any one lost disk, and only one (4+1 XOR parity · rebuilding one failed disk)*

The rebuild reads the four surviving blocks and XORs them. Until it finishes, the group has no protection left.

### 20.4 Worked example

1,800 disks, each failing with probability 2% a year, replaced and rebuilt within 24 hours:

| Scheme | Extra storage | Survives | Expected data-loss events per year, whole hospital | One every |
| --- | --- | --- | --- | --- |
| 3 copies | 200% | 2 disks | 1.08 × 10⁻⁷ | 9.25 million years |
| 4+1 parity | 25% | 1 disk | 7.89 × 10⁻³ | 127 years |
| 6+3 erasure | 50% | 3 disks | 3.32 × 10⁻¹⁰ | 3 billion years |

If repairs take a week instead of a day, 4+1 parity loses data about once every 18 years. These figures assume independent failures; the lab shows what happens when they are not.

### 20.5 Trade-offs in practice

- **Storage against repair traffic.** Erasure coding saves storage but reads k blocks to rebuild one, which loads the network and lengthens repairs.
- **Copies for hot data, codes for cold.** Recent records read often can stay as copies for fast reads; older records can be erasure-coded.
- **Repair time is a design parameter.** Spare disks on site, automatic rebuilds and enough network bandwidth shorten it, and durability improves as a power of it.
- **Scrub.** Read every block on a schedule. A silent read error found during a rebuild is a second failure.

### 20.6 Common mistakes

- **Treating redundancy as backup.** A deleted record is deleted on every copy.
- **Putting a whole group in one enclosure.** One power failure takes every block.
- **Quoting durability without its assumptions.** The formula assumes independent failures and a stated repair time.
- **Slow manual repairs.** A week-long rebuild makes 4+1 parity seven times riskier than a one-day rebuild.

### 20.7 The lab: rebuild a lost disk, then price durability

**Goal.** Store patient records across four data disks and one parity disk, delete a disk and rebuild it byte for byte, fail at deleting two, then compare three schemes' storage overhead and data-loss rates, checking the formula against a simulation.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch20_data_redundancy/records_parity_lab.py` in the companion repository. Part A writes the "disks" as folders in a temporary directory and deletes them afterwards. The records are synthetic: patient numbers, wards, ages and visit counts, no names.

Parity is the bytewise XOR of the data blocks:

```python
def xor_blocks(blocks):
    out = bytearray(len(blocks[0]))
    for b in blocks:
        for i, x in enumerate(b):
            out[i] ^= x
    return bytes(out)


def stripe(data, k=4):
    """Split into k equal data blocks (zero-padded) plus one parity block."""
    size = math.ceil(len(data) / k)
    blocks = [data[i * size:(i + 1) * size].ljust(size, b"\0") for i in range(k)]
    return blocks + [xor_blocks(blocks)]
```

Part B turns the formula in 20.3 into code:

```python
def loss_rate_formula(n, m, afr, repair_hours):
    """Expected data-loss events per group per year: a first failure starts it,
    and m more of the remaining disks must fail before repairs finish.
    Valid when afr * repair time is small."""
    lam = afr / HOURS_PER_YEAR                          # failures per disk-hour
    rate = n * lam
    for j in range(1, m + 1):
        rate *= (n - j) * lam * repair_hours / j        # j failures already waiting, any finishing first
    return rate * HOURS_PER_YEAR
```

At a 2% failure rate the losses are far too rare to see in a simulation, so the lab simulates at deliberately high rates, where losses are frequent, and compares the result with the formula.

**Steps.**

1. Run `python -m labs.ch20_data_redundancy.records_parity_lab`.
2. In Part A, confirm that disk 2 is rebuilt and the records read back identical to the original.
3. Lose the parity disk instead: add `--lose 4`. Can it be rebuilt?
4. Lose two disks: `--lose 1,3`. What happens, and why?
5. In Part B, record each scheme's extra storage and expected years between data-loss events.
6. Make repairs take a week: add `--repair-hours 168`. How often does 4+1 parity lose data now?
7. Read the formula check. How close are formula and simulation at 300%, 100% and 30% failure rates, and what does the trend tell you about 2%?

**Results to expect.**

| Run | Result |
| --- | --- |
| A: default (disk 2 lost) | 145,569 bytes; disk 2 rebuilt; records identical: True |
| A: `--lose 4` | parity disk rebuilt; records identical: True |
| A: `--lose 1,3` | rebuild failed: XOR parity can rebuild only one |
| B: 3 copies / 4+1 / 6+3 | one loss every 9.25 million / 127 / 3 billion years |
| B: `--repair-hours 168` | 4+1 parity: one every 18 years |
| Formula check, 4+1 parity | simulated / formula = 0.85 at 300%, 0.95 at 100%, 1.01 at 30% |

One XOR equation recovers exactly one unknown. The formula overstates losses when failures are frequent, because it ignores time disks spend already broken, and converges on the simulation as failures become rarer, so at 2% it can be trusted as long as failures are independent.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can rebuild a block by hand from four others with XOR.
- [ ] I can explain why halving the repair time helps 6+3 more than 4+1.
- [ ] I can say what the formula assumes and when it stops holding.

### 20.8 Exercises and review questions

**Recall**

1. Why can XOR parity rebuild any one lost block but not two?
2. What is the extra storage of three copies, 4+1 parity and 6+3 erasure coding?
3. Why does a shorter repair time improve the stronger schemes most?

**Extend the lab**

4. Halve the repair time from 24 to 12 hours. By what factor does each scheme's loss rate fall?
5. How much data must be read to rebuild one failed 8 TB disk under each scheme, and from how many disks?
6. Break the independence assumption: in a simulation of 4+1 parity at 30% AFR and 72-hour repairs, make the surviving disks fail ten times faster while a rebuild runs (same purchase batch, rebuild stress). How far off is the formula now?

**Interview question**

7. "A hospital stores 2 PB of patient records, scans and laboratory results. Design the storage so that no disk failure loses data, at a reasonable cost, and say how you would recover from ransomware."

### 20.9 Summary and further reading

- Redundancy survives hardware failure; backup survives deletion and corruption. You need both.
- Three copies cost 200% extra; 4+1 parity 25% and survives one failure; 6+3 erasure coding 50% and survives three.
- The data-loss rate grows with repair time to the power of the failures tolerated, so repair fast.
- The formulas assume independent failures; spread every group across failure domains.

Further reading: David Patterson, Garth Gibson and Randy Katz, "A Case for Redundant Arrays of Inexpensive Disks (RAID)", SIGMOD, 1988. Cheng Huang et al., "Erasure Coding in Windows Azure Storage", USENIX ATC, 2012.

## Chapter 21: Database sharding

*Needs: Chapters 15 and 18. Time: about 1.5 hours to read, 1 hour for the lab.*

### 21.1 The problem

A national health-insurance scheme pays clinics for treating its members. Every visit becomes a claim: written once, checked, paid, and read whenever the member or the clinic asks. The claims database has outgrown one machine, and Chapter 18 showed why replicas will not save it: the load is writes.

So the data must be split across several databases, each owning part of it. The scheme's analysts want to split by district, because their reports are by district. Its engineers want to split by member number. Members are not spread evenly, two districts hold almost half of them, and outbreaks strike one district at a time. Which split survives that?

### 21.2 Learning goals

By the end of this chapter you will be able to:

- explain sharding and how it differs from replication;
- compare hash and range (or directory) placement on balance and on query cost;
- choose a shard key from the access patterns and the data's skew;
- recognise hot shards, scatter-gather queries and cross-shard transactions;
- measure the balance of a placement under normal load and under a local surge.

### 21.3 Core ideas

**Sharding** (horizontal partitioning) splits the rows of a table across several independent databases, called shards. Each shard holds a subset and takes the reads and writes for it, so writes are divided, which replicas cannot do. Each shard is usually replicated too (Chapter 19).

**The shard key** decides which shard owns a row. Every query that names the key goes to one shard. A query that does not name it must ask every shard and combine the answers: a scatter-gather.

**Hash placement** sends a row to hash(key) mod N (or to a point on a ring, Chapter 15). Keys spread evenly whatever their values, and a surge on some keys spreads with them. Range queries and group queries on anything but the key scatter.

**Range and directory placement** give each shard a range of key values, or a lookup table maps groups to shards. Ranges keep related rows together, so a range or group query reads one shard. But balance depends on the data: if one range holds more rows or more traffic, its shard is hot.

**Compound keys** combine both: the first part (district) picks a group of shards, the second (a hash of the member) spreads rows within it.

**The costs.** Joins and unique constraints stop at the shard boundary. A transaction touching two shards needs a distributed protocol or an idempotent workflow (Chapter 6). Moving data when shards are added must be planned (Chapter 15). Many systems therefore create many small logical shards and move them between machines, instead of rehashing.

*Diagram: Hashing spreads members evenly; whole districts pile onto one shard (200,000 members on 8 shards · two placements)*

Dealing districts to shards two at a time gives every shard the same number of districts and very different amounts of data. Hashing ignores districts and divides the members evenly, at the price of reading every shard for a district report.

### 21.4 Worked example

Kampala holds 25% of members and Wakiso 20%. Dealt in order, they share shard 0: 45% of members on a shard whose fair share is 12.5%, 3.6 times the average. Even a careful placement that gives Kampala a shard of its own cannot do better than 25 / 12.5 = 2.0, because no shard can hold less than one whole district.

| Placement | Busiest shard / average, members | During a 10x outbreak in Kampala | District report | One member's history |
| --- | --- | --- | --- | --- |
| Hash of member | 1.01 | 1.01 | 8 shards | 1 shard |
| By district | 3.59 | 6.66 | 1 shard | 1 shard, after a directory lookup |

### 21.5 Trade-offs in practice

- **Pick the key the requests carry.** Claims are written and read per member; the member number is in almost every request.
- **Hash for balance, ranges for locality.** Hash placement survives skew and surges; ranges make range queries cheap and hot spots likely.
- **Serve cross-shard reports elsewhere.** Feed a reporting store from the shards (Chapter 10) instead of scatter-gathering on the live database.
- **Shard late.** Sharding takes away joins, constraints and simple transactions. Exhaust indexes, caching, replicas and a bigger machine first.

### 21.6 Common mistakes

- **Sharding by a field with a few big values.** District, country or customer type: the biggest value becomes a hot shard.
- **A key the queries do not carry.** Every request becomes a scatter-gather.
- **Balancing by count of groups, not by load.** Eight shards with two districts each is not eight equal shards.
- **Hash mod N with no plan for N + 1.** Adding a shard moves most rows (Chapter 15).

### 21.7 The lab: shard claims by member and by district

**Goal.** Place 200,000 members on 8 shards by a hash of the member number and by district, then measure how evenly members and a day's claims spread, what an outbreak in one district does, and how many shards a district report and a member's history read.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch21_sharding/claims_shard_lab.py` in the companion repository. Districts are real place names with invented member shares.

The two placements:

```python
def hash_shard(member, district, shards=SHARDS):
    return h(member) % shards


def district_map(shards=SHARDS):
    """Range-style placement: districts in a fixed order, dealt to shards so
    each shard gets two districts. Balanced by count of districts, not by load."""
    names = list(DISTRICTS)
    per = len(names) // shards
    return {d: i // per for i, d in enumerate(names)}
```

Balance is reported as the busiest shard's load divided by the average shard's: 1.00 is perfectly even, 2.00 means one shard does twice its share.

**Steps.**

1. Run `python -m labs.ch21_sharding.claims_shard_lab`.
2. Compare the members column for the two placements. Which districts sit on the busiest district shard, and what share of members is that?
3. Compare a normal day's claims with the Gulu outbreak. Why does district placement's ratio fall during the outbreak?
4. Move the outbreak to the biggest district: add `--outbreak Kampala`. Then put it back in Gulu and make it worse: `--surge 30`.
5. Read the last two columns. Which placement makes a district report cheap, and what does district placement need before it can find one member's history?
6. Use fewer, larger shards: `--shards 4`. Does the skew go away?

**Results to expect.**

| Run | Hash: members / normal / outbreak | District: members / normal / outbreak |
| --- | --- | --- |
| Default (Gulu, 10x) | 1.01 / 1.04 / 1.03 | 3.59 / 3.61 / 3.03 |
| `--outbreak Kampala` | outbreak 1.01 | outbreak 6.66 |
| `--surge 30` | outbreak 1.04 | outbreak 5.06 |
| `--shards 4` | 1.00 / 1.01 / 1.01 | 2.32 / 2.33 / 1.76 |

Hashing stays within a few percent of even whatever happens. District placement is uneven from the start and gets worse exactly when an outbreak lands on a big district, the moment the scheme most needs its claims system.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can explain the 3.59 from the member shares of two districts.
- [ ] I can say why the Gulu outbreak lowers district placement's ratio.
- [ ] I can explain why hashing makes the district report read every shard.

### 21.8 Exercises and review questions

**Recall**

1. Compare hash and range placement: what each keeps together, and what each makes expensive.
2. What makes a good shard key?
3. Name four things that become harder once data is sharded.

**Extend the lab**

4. Place districts by load instead: largest district first, each onto the shard with the fewest members so far. How even is it now, and what is the best any whole-district placement can do?
5. Use a compound key: district first, then a hash of the member within it, giving Kampala and Wakiso two shards each. Measure members and the Gulu outbreak.
6. Model a scatter-gather: each shard answers in a lognormal time with a median of 20 ms. Compare the p50 and p99 of a query that touches 1, 8 and 16 shards.

**Interview question**

7. "A national health-insurance scheme stores 50 million claims a year from 5,000 clinics. Analysts report by district; members and clinics look up individual claims. Choose a shard key and placement, and say how district reports and outbreaks are handled."

### 21.9 Summary and further reading

- Sharding divides writes by giving each shard part of the data; replicas do not.
- The shard key should be in nearly every request and should spread both data and surges.
- Hash placement balances and scatters group queries; range placement keeps groups together and creates hot shards.
- Serve cross-shard reports from a separate store, and plan for moving shards from the start.

Further reading: Atul Adya et al., "Slicer: Auto-Sharding for Datacenter Applications", OSDI, 2016. Martin Kleppmann, *Designing Data-Intensive Applications*, O'Reilly, 2017, the chapter on partitioning.

## Chapter 22: Database indexing

*Needs: Chapter 12. Time: about 1.5 hours to read, 1 hour for the lab.*

### 22.1 The problem

A national vehicle register holds a million number plates. Traffic officers at roadside checks look up a plate and expect the owner, make and insurance status in under a second, over a slow mobile connection. Licensing offices search for every plate in a series. Analysts count tractors by district.

Chapter 12 showed that an index turns a scan into a search. This chapter opens the index up: how a B-tree finds one plate among a million in a handful of reads, which queries it cannot help however it is built, and what every index costs on each new registration.

### 22.2 Learning goals

By the end of this chapter you will be able to:

- explain how a B-tree is organised and why a lookup reads one node per level;
- compute a B-tree's height from the number of keys and the node size;
- predict which queries an index serves: exact match, prefix range, leftmost columns of a composite index;
- recognise queries that defeat an index, and fix them with an expression index or a reordered composite;
- measure the write cost of each extra index.

### 22.3 Core ideas

**A B-tree** keeps keys sorted in nodes that each hold many keys; a database node is one page, a few kilobytes, holding hundreds of keys. Leaves hold the keys (and row pointers); inner nodes hold the first key of each child. A lookup starts at the root, picks the child whose range contains the key, and repeats down to a leaf. Inserts split full nodes, so the tree stays balanced: every leaf is at the same depth.

**Height.** With b keys per node and N keys, the height is about

```latex
h = \lceil \log_b N \rceil
```

so a million plates need 10 levels at b = 4 but only 3 or 4 at the hundreds of keys a page holds. Upper levels are read so often that they stay in memory; a lookup usually costs one or two disk reads.

**Ranges.** Because leaves are sorted and linked, a range (all plates from UAB to UAC) costs one descent plus a walk along the leaves that hold the answers.

**Composite indexes** sort by the first column, then the second within it, like a phone book sorted by surname then first name. They serve conditions on the leading columns: (district, make) answers district = 'Gulu' AND make = 'tractor', and district alone, but not make alone.

**Covering indexes** contain every column a query needs, so the database never visits the table.

**What defeats an index.** A leading wildcard (LIKE '%123C'): the tree is sorted by the start of the key. A function on the column (lower(plate)): the tree holds plates, not their lowercase forms. A condition on a non-leading column. A condition that matches most rows, where a scan is cheaper.

**Hash indexes** answer exact matches in one step but no ranges; **inverted indexes** map words to rows for text search.

**The cost.** Every insert, delete, and update of an indexed column changes each index, and each index takes memory and disk.

*Diagram: A lookup reads one node per level: 4 reads among a million plates (B-tree over 1,000,000 plates, 64 keys per node · one lookup's path)*

At 64 keys per node, four levels cover a million plates: 1 root, 4 inner nodes, 245 more, then 15,625 leaves. A lookup touches one node on each.

### 22.4 Worked example

N = 1,000,000 plates. At b = 64, log₆₄ 10⁶ = 6 / log₁₀ 64 = 6 / 1.81 = 3.3, so the height is 4. At b = 256 it is 6 / 2.41 = 2.5, so 3. A scan of the leaves would read 15,625 nodes at b = 64; the lookup reads 4.

| Query | Index on plate | Index on (district, make) |
| --- | --- | --- |
| plate = 'UAB 123C' | search | (not used) |
| plates from 'UAB' to 'UAC' | search a range | (not used) |
| plate LIKE '%123C' | scan | (not used) |
| lower(plate) = 'uab 123c' | scan | (not used) |
| district = 'Gulu' AND make = 'tractor' | (not used) | search |
| make = 'tractor' | (not used) | scan |

### 22.5 Trade-offs in practice

- **Index for the queries you run.** Each index speeds some reads and slows every write; check each one with the query plan.
- **Order composite columns by use.** Put first the column that queries filter on alone, or by equality.
- **Normalise instead of indexing a function.** Store plates in one case and spacing, and compare directly.
- **Covering indexes trade space for reads.** Worth it for hot queries, not for every query.

### 22.6 Common mistakes

- **Indexing every column.** Registrations slow down, and most indexes are never used.
- **Wrapping the column in a function.** `WHERE lower(plate) = ?` ignores the plate index.
- **Wrong column order in a composite.** (district, make) cannot answer make alone.
- **Trusting intuition over the plan.** Read the plan before and after adding an index.

### 22.7 The lab: build a B-tree, then read query plans

**Goal.** Bulk-load a B-tree over one million plates at several node sizes and count the nodes each lookup reads; ask SQLite how it runs six queries on a vehicle register; time inserts with zero to three extra indexes.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch22_indexing/plates_index_lab.py` in the companion repository. The plates are synthetic, in a made-up format: U, two letters, a space, three digits, one letter. Part A takes about five seconds; Part C's times depend on your machine.

The tree is built from sorted keys, one level at a time, and a lookup descends one node per level:

```python
    def lookup(self, key):
        """Return (found, nodes read)."""
        idx, reads = 0, 0
        for depth, level in enumerate(self.levels):
            node = level[idx]
            reads += 1
            pos = bisect.bisect_right(node, key) - 1
            if depth == len(self.levels) - 1:
                return pos >= 0 and node[pos] == key, reads
            idx = idx * self.order + max(pos, 0)
```

**Steps.**

1. Run `python -m labs.ch22_indexing.plates_index_lab`.
2. In Part A, record the height and the nodes read per lookup at 4, 16, 64 and 256 keys per node. How many leaves would a scan read?
3. Make nodes the size of a real database page: add `--orders 1000 --skip-timing`. How tall is the tree now?
4. In Part B, which of the first four queries can use the plate index, and why not the others?
5. Compare "district and make" with "make only". Why does SQLite scan for the second, though it uses the index to do it?
6. In Part C, how much slower are inserts with each extra index?

**Results to expect.**

| Part | Result |
| --- | --- |
| A: 4 / 16 / 64 / 256 keys per node | height 10 / 5 / 4 / 3; nodes read = height; leaves 250,000 / 62,500 / 15,625 / 3,907 |
| A: `--orders 1000` | height 2; 1,000 leaves |
| B: one plate; plates starting UAB | SEARCH using idx\_plate; SEARCH a range (covering) |
| B: plates ending 123C; lower(plate) | SCAN; SCAN |
| B: district and make; make only | SEARCH (covering); SCAN of the covering index |
| C: plate index + 0 / 1 / 2 / 3 more | 0.25 / 0.41 / 0.51 / 0.70 s on the build machine (1.0x / 1.6x / 2.0x / 2.8x) |

The tree's height grows with the logarithm of the data, so a million plates cost a handful of reads. But an index only helps queries that match how it is sorted, and every index taxes every write.

**Check your work.**

- [ ] My Part A numbers match the table; my Part C times rise with each index.
- [ ] I can compute the height for a billion keys at 500 keys per node.
- [ ] I can say why a leading wildcard forces a scan.
- [ ] I can explain why (district, make) cannot answer make alone.

### 22.8 Exercises and review questions

**Recall**

1. Why does a B-tree lookup read so few nodes, and how many does it read?
2. Name four kinds of condition that an ordinary B-tree index cannot serve.
3. What does each index cost on writes?

**Extend the lab**

4. Add an index on lower(plate) and read the plan for the lower(plate) query again.
5. Replace the (district, make) index with (make, district). Read the plans for both count queries.
6. Write a range read for your B-tree: descend to the first leaf, then walk leaves. How many nodes does "plates starting UAB" read at 64 keys per node?

**Interview question**

7. "Traffic officers look up plates at roadside checks; licensing offices search plates by series; analysts count vehicles by district and type. Design the indexes for the vehicle register, and say what you would not index."

### 22.9 Summary and further reading

- A B-tree reads one node per level; its height is log base (keys per node) of N, so three or four reads for millions of rows.
- Indexes serve exact matches, prefixes and ranges on the leading columns, in the order the index is sorted.
- Leading wildcards, functions on the column and non-leading columns defeat an index; read the plan.
- Every index slows every write: keep the ones the plans use.

Further reading: Rudolf Bayer and Edward McCreight, "Organization and Maintenance of Large Ordered Indexes", *Acta Informatica*, 1972. Douglas Comer, "The Ubiquitous B-Tree", *ACM Computing Surveys*, 1979.

## Chapter 23: Proxy servers

*Needs: Chapters 14 and 16. Time: about 1.5 hours to read, 1 hour for the lab.*

### 23.1 The problem

On results day a university publishes its examination results online. Tens of thousands of students open the site within minutes of the release: their own results, their faculty's pass list, the same logo and pages over and over. The site's one application server falls over every year.

A reverse proxy in front of the site can answer the repeated public pages itself, and pass only what must be computed to the server. But it must never hand one student's results to another, and it must not let ten thousand simultaneous misses through at the moment a page expires.

### 23.2 Learning goals

By the end of this chapter you will be able to:

- distinguish forward and reverse proxies and list what a reverse proxy does;
- read Cache-Control and decide what a shared cache may store, and for how long;
- explain why a cache keyed by URL alone can leak private pages;
- use request coalescing against a thundering herd, and stale-if-error against an origin outage;
- measure what a caching proxy takes off its origin.

### 23.3 Core ideas

**Forward and reverse.** A forward proxy acts for clients: a campus proxy that every student's browser goes through on the way out. A reverse proxy acts for servers: one address in front of the site, receiving every request and passing it to the servers behind.

**What a reverse proxy does.** It terminates TLS, balances load across servers (Chapter 16), caches, compresses, limits request rates (Chapter 5), filters bad requests, and hides the servers' addresses. It also tells the servers who the client was: X-Forwarded-For (or the standard Forwarded header) carries the client's address, which the server would otherwise not see.

**HTTP caching.** The origin says what may be cached with the Cache-Control header. `public, max-age=60`: any cache may keep it for 60 seconds. `private`: only the user's own browser may keep it. `no-store`: nobody keeps it. A shared cache that ignores these is a privacy bug, not an optimisation.

**The cache key.** A proxy usually keys its cache by URL. If the response depends on something else, such as a cookie, the origin must say so (`Vary: Cookie`) or mark it private; otherwise the first student's page is served to everyone who asks for the same URL.

**Thundering herd and coalescing.** When a popular entry is missing or expires, every request that arrives before it is refilled goes to the origin. Coalescing lets one request through per key and makes the rest wait for its answer.

**Serving stale.** If the origin fails, a slightly old pass list is better than an error page. `stale-if-error` lets a cache serve an expired copy while the origin is down; `stale-while-revalidate` serves the old copy while refreshing it in the background.

*Diagram: The proxy answers public pages itself and passes private ones through (600 requests through a caching reverse proxy · the lab's Part A)*

Of 600 requests, 373 reach the origin: every results page, 48 pass-list refreshes and one logo. The rest never leave the proxy.

### 23.4 Worked example

Twelve faculties' pass lists, each cached for 60 seconds, over five minutes of requests: at most 12 × 5 = 60 refreshes reach the origin however many students ask, and the lab measures 48 because the less popular lists are not requested every minute. Without the cache, all 246 pass-list requests would. The results pages cannot be cached at a shared proxy at all; they must be made cheap at the origin instead (Chapter 14).

| Page | Cache-Control | Reached the origin, of requests |
| --- | --- | --- |
| /my-results | private, no-store | 324 of 324 |
| /pass-list/... | public, max-age=60 | 48 of 246 |
| /logo.png | public, max-age=86400 | 1 of 30 |

### 23.5 Trade-offs in practice

- **Freshness against origin load.** A longer max-age saves more requests and shows older pages; pick it per page from how often it changes.
- **Coalescing adds waiting.** Requests behind a slow origin fetch wait for it; bound the wait and fall back to a stale copy.
- **One proxy or many.** Several proxies each fill their own cache; route each URL to one proxy, or add a shared cache tier.
- **The proxy is now on every request.** Run at least two, and watch them as closely as the servers.

### 23.6 Common mistakes

- **Caching personalised pages by URL.** Students see each other's results.
- **Overriding the origin's Cache-Control at the proxy.** The origin knows what is private; the proxy does not.
- **No coalescing on a hot, expiring page.** Every expiry sends a burst to the origin.
- **Trusting X-Forwarded-For from anyone.** Clients can send it too; trust it only when your own proxy set it.

### 23.7 The lab: put a caching proxy in front of the results site

**Goal.** Run a small origin and a caching reverse proxy on your machine, replay a morning of requests and count what reaches the origin; break the proxy by ignoring Cache-Control and count leaked results; send 16 simultaneous requests for a cold page with and without coalescing.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch23_proxy/results_proxy_lab.py` in the companion repository. Both servers listen on free ports on 127.0.0.1 and stop when the lab ends. Part A uses a simulated clock, so the counts are the same on every run; Part B's times vary.

The proxy caches only what Cache-Control allows:

```python
def max_age(cache_control):
    """Seconds the response may be cached, or None if it must not be."""
    parts = [p.strip() for p in cache_control.split(",")]
    if "no-store" in parts or "private" in parts:
        return None
    for p in parts:
        if p.startswith("max-age="):
            return int(p.split("=")[1])
    return None
```

On a miss, coalescing takes a lock per URL, so one request goes to the origin and the others find the fresh entry when they get the lock:

```python
        key = self.path                      # the cache key: the URL alone
        body = self.fresh(key)
        if body is None:
            try:
                if self.server.coalesce:
                    with self.server.guard:
                        lock = self.server.locks[key]
                    with lock:               # one request per key goes to the origin; the rest wait
                        body = self.fresh(key) or self.fetch(key)
                else:
                    body = self.fetch(key)
            except (urllib.error.URLError, ConnectionError):
                self.send_error(502, "origin unreachable")
                return
```

**Steps.**

1. Run `python -m labs.ch23_proxy.results_proxy_lab`.
2. In Part A, record how many of each page's requests reached the origin, and what the origin saw in X-Forwarded-For.
3. Why did no results page come from the cache?
4. Break it: add `--ignore-cache-control`, so the proxy caches everything for 60 seconds by URL. How many students saw someone else's results? What happened to the logo?
5. Spread the same requests over 20 minutes: `--step 2`. How many pass-list requests reach the origin now?
6. In Part B, how many of 16 simultaneous requests for a cold pass list reach the origin, with and without coalescing?

**Results to expect.**

| Run | Result |
| --- | --- |
| A: default | my-results 324 of 324 to origin; pass lists 48 of 246; logo 1 of 30; X-Forwarded-For 127.0.0.1; 0 leaked |
| A: `--ignore-cache-control` | my-results 5 to origin; 318 students shown someone else's results; logo 4 |
| A: `--step 2` | pass lists 108 of 246 to origin |
| B: coalescing off / on | 16 / 1 requests reach the origin (times vary, tens of milliseconds) |

The proxy removes most of the repeated public load and none of the private load. Overriding the origin's caching rules turns a saving into a leak of 318 students' results, and coalescing turns a burst of 16 identical misses into one.

**Check your work.**

- [ ] My counts match the table.
- [ ] I can explain the 318 from how the cache key was chosen.
- [ ] I can say why spreading the requests out sent more pass-list requests to the origin.
- [ ] I can explain what the other 15 requests did while coalescing was on.

### 23.8 Exercises and review questions

**Recall**

1. What is the difference between a forward and a reverse proxy?
2. List five things a reverse proxy does besides caching.
3. What is a thundering herd, and how does coalescing stop it?

**Extend the lab**

4. Keep ignoring Cache-Control, but key the cache by URL and cookie, as `Vary: Cookie` asks. Does anyone see the wrong results, and how many results requests still reach the origin?
5. Put three proxies behind round robin, each with its own cache. How many pass-list requests reach the origin now?
6. Warm the cache, stop the origin, and move the clock past every pass list's max-age. How many pass lists does the plain proxy serve, and how many does one that serves stale copies on error?

**Interview question**

7. "A university releases examination results at noon to 40,000 students. Design what sits in front of the results application so the release does not take it down, and so no student can see another's results."

### 23.9 Summary and further reading

- A reverse proxy is one front door: TLS, balancing, caching, rate limits, and the client's address passed on.
- Cache what the origin marks public, for as long as it says; never cache private pages in a shared cache.
- The cache key must include everything the response depends on.
- Coalesce misses, and serve stale copies when the origin fails.

Further reading: Roy Fielding, Mark Nottingham and Julian Reschke (eds.), RFC 9111, "HTTP Caching", IETF, 2022. Mark Nottingham, RFC 5861, "HTTP Cache-Control Extensions for Stale Content", 2010.

## Chapter 24: WebSockets

*Needs: Chapters 2 and 16. Time: about 1.5 hours to read, 1 hour for the lab.*

### 24.1 The problem

A coffee exchange runs its weekly auction online. Lots of graded coffee come up one after another, and 500 buyers from exporters and roasters watch the price of each lot move as bids arrive, a hundred or so changes in ten minutes. A buyer who sees a price two seconds late bids against a price that is already gone.

The web was built for the browser to ask and the server to answer. Asking every two seconds is slow and wasteful; asking and waiting is better; a connection the server can write to whenever a price changes is what the problem needs. This chapter builds that connection by hand, then measures all three.

### 24.2 Learning goals

By the end of this chapter you will be able to:

- compare short polling, long polling, server-sent events and WebSockets for server-to-client updates;
- carry out the WebSocket opening handshake and read and write frames;
- measure requests, bytes and delay for each approach;
- handle the problems long-lived connections bring: slow clients, reconnects, heartbeats;
- plan the servers for many open connections.

### 24.3 Core ideas

**Short polling.** The client asks every few seconds. Simple and stateless, but a change waits on average half a polling interval, and most requests return nothing new.

**Long polling.** The client asks, and the server holds the request open until something changes (or a timeout passes), answers, and the client asks again at once. Updates arrive within one network trip, but each still costs a full HTTP request and response.

**Server-sent events (SSE)** keep one HTTP response open and stream text events down it. One direction only, server to client, and simple.

**WebSockets** turn one HTTP connection into a two-way channel. The client sends a GET with `Upgrade: websocket` and a random `Sec-WebSocket-Key`; the server answers `101 Switching Protocols` with `Sec-WebSocket-Accept`, the base64 SHA-1 of the key joined to a fixed GUID, which proves it understood the request. After that, both sides send frames on the same TCP connection.

**Frames.** The first byte holds the FIN bit and an opcode (1 text, 2 binary, 8 close, 9 ping, 10 pong); the second holds a mask bit and the length, extended to 2 or 8 more bytes for longer payloads. A short server message costs 2 bytes of header. Clients must mask their frames with a random 4-byte key; servers must not.

**The cost of connections.** Every open connection holds a socket and memory on a server, and a load balancer must keep it on that server. A client that stops reading fills its buffers, and a careless server blocks on it. Connections drop and must be resumed, and dead ones must be found with ping and pong.

*Diagram: One HTTP upgrade, then the server pushes every price down the same connection (WebSocket handshake, then server pushes · the lab's Part A)*

After one round trip of HTTP, each price costs a 30-byte frame and arrives as soon as the server writes it.

### 24.4 Worked example

Five hundred buyers, a 10-minute auction, 104 price changes. Short polling every 2 seconds: 500 × 300 = 150,000 requests, of which only a small fraction carry a new price, and each price is seen on average 1 second late. A WebSocket: 500 handshakes, then 104 × 500 = 52,000 frames of about 42 bytes, and each price arrives within one network trip.

| Method | HTTP requests | Megabytes | Price seen after, p50 / p99 |
| --- | --- | --- | --- |
| Short polling, every 2 s | 150,000 | 92.08 | 1.00 s / 1.98 s |
| Long polling | 53,000 | 33.88 | 0.04 s / 0.06 s |
| WebSocket | 500 | 2.48 | 0.04 s / 0.06 s |

### 24.5 Trade-offs in practice

- **Poll when updates are rare or delay does not matter.** A dashboard refreshed every minute needs nothing more.
- **SSE when only the server talks.** It is plain HTTP, passes most proxies, and reconnects by itself.
- **WebSockets when both sides talk often**, or when latency matters, as in an auction.
- **Connections change how you scale.** Plan for connections per server, sticky routing, draining connections before a deploy, and a reconnect storm when a server restarts.

### 24.6 Common mistakes

- **Writing to every client in one loop.** One slow client blocks everyone; give each a queue.
- **No resume.** A phone that drops for 20 seconds misses every price in between; send sequence numbers.
- **No heartbeat.** Dead connections stay open until the operating system notices, sometimes hours later.
- **Trusting the connection for authorisation forever.** Check tokens at connect time and when they expire.

### 24.7 The lab: build the handshake and frames, then compare three ways to deliver prices

**Goal.** Implement the WebSocket handshake and frame format from RFC 6455 with plain sockets, check them against the RFC's examples, push prices to five real clients on your machine, then simulate a 10-minute auction for 500 buyers by short polling, long polling and WebSocket.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch24_websockets/auction_ws_lab.py` in the companion repository. Part A opens a server on a free port on 127.0.0.1 and closes it at the end. Part B is a simulation with fixed seeds; it assumes 600 bytes of HTTP headers per request and response together.

The accept key is one line of the RFC turned into code:

```python
def accept_key(client_key):
    """Sec-WebSocket-Accept for a client's Sec-WebSocket-Key (RFC 6455, section 4.2.2)."""
    return base64.b64encode(hashlib.sha1((client_key + GUID).encode()).digest()).decode()
```

A frame is a header of 2 to 14 bytes and the payload:

```python
def encode_frame(payload, opcode=0x1, mask=False):
    """One final frame. Clients must mask what they send; servers must not."""
    head = bytes([0x80 | opcode])
    n = len(payload)
    mbit = 0x80 if mask else 0
    if n < 126:
        head += bytes([mbit | n])
    elif n < 65536:
        head += bytes([mbit | 126]) + struct.pack("!H", n)
    else:
        head += bytes([mbit | 127]) + struct.pack("!Q", n)
    if mask:
        key = os.urandom(4)
        payload = bytes(b ^ key[i % 4] for i, b in enumerate(payload))
        head += key
    return head + payload
```

**Steps.**

1. Run `python -m labs.ch24_websockets.auction_ws_lab`.
2. In Part A, compare the accept key with the RFC's value, and read the "Hello" frame byte by byte: what do 0x81 and 0x05 mean?
3. Check the live run: how many handshakes succeeded, did every client get every update, and how big is each frame?
4. In Part B, compare requests, megabytes and delay for the three methods.
5. Poll four times as often: `--poll-every 0.5`. What does it cost to bring short polling's delay down?
6. Ten times the buyers: `--buyers 5000`. Which costs grow, and with what?

**Results to expect.**

| Run | Result |
| --- | --- |
| A: RFC example | accept key s3pPLMBiTxaQ9kYGzzhZRbK+xOo=; "Hello" frame 81 05 48 65 6c 6c 6f |
| A: live | 5 of 5 handshakes; 20 of 20 updates at every client; 30 bytes per frame |
| B: default, 500 buyers | short polling 150,000 requests, 92.08 MB, 1.00 s / 1.98 s; long polling 53,000, 33.88 MB, 0.04 s / 0.06 s; WebSocket 500, 2.48 MB, 0.04 s / 0.06 s |
| B: `--poll-every 0.5` | short polling 600,000 requests, 362.08 MB, 0.25 s / 0.49 s |
| B: `--buyers 5000` | short polling 920.80 MB; WebSocket 24.84 MB |

Push delivers every price within one network trip at a small fraction of polling's traffic. Polling can only buy lower delay with more requests, most of which find nothing new.

**Check your work.**

- [ ] My Part A output matches the RFC's values and my Part B numbers match the table.
- [ ] I can work out the accept key's steps by hand: join, SHA-1, base64.
- [ ] I can decode the first two bytes of any short frame.
- [ ] I can say why long polling still makes 53,000 requests.

### 24.8 Exercises and review questions

**Recall**

1. Describe the WebSocket opening handshake.
2. Why must clients mask their frames?
3. What does keeping connections open cost the server side?

**Extend the lab**

4. Connect one client that never reads, and keep broadcasting 1 KB updates. How many go out before the server's send blocks, and what happens to the other buyers then?
5. Every buyer's connection drops for 20 seconds every 2 minutes. How many updates are missed if a reconnect starts fresh? If the client resumes from its last sequence number and the server keeps the last 2 or 10 updates?
6. Scale the simulation to 50,000 buyers. How many requests a second and how much bandwidth does each method need?

**Interview question**

7. "Design live prices for an online coffee auction with 50,000 buyers watching and a few hundred bidding. Bids must be fair, and every buyer must see each price within a second."

### 24.9 Summary and further reading

- Polling trades delay for requests; long polling removes the delay but not the requests; WebSockets remove both after one handshake.
- The handshake is an HTTP upgrade proved by a hashed key; after it, frames carry 2 to 14 bytes of header.
- Open connections move the problems to memory, slow clients, reconnects and heartbeats.
- Give every client its own bounded queue, and resume by sequence number.

Further reading: Ian Fette and Alexey Melnikov, RFC 6455, "The WebSocket Protocol", IETF, 2011. Ilya Grigorik, *High Performance Browser Networking*, O'Reilly, 2013, the chapters on WebSocket and server-sent events.

## Chapter 25: API gateway

*Needs: Chapters 5, 11 and 23. Time: about 1.5 hours to read, 1 hour for the lab.*

### 25.1 The problem

A government offers its services online: business registration, land searches, building permits. Each is run by a different agency with its own system. Banks, law firms and other agencies' systems call them all day, and the citizen portal shows a dashboard that pulls from all three.

If every caller talks to every service directly, every service must check keys, limit abusive callers, log requests and survive the others' bad days, and each does it slightly differently. One misbehaving client in a retry loop can flood a registry. One slow registry can hang the portal. An API gateway puts one door in front of all of them.

### 25.2 Learning goals

By the end of this chapter you will be able to:

- list what a gateway does and what it should not do;
- build a request pipeline: request ID, authentication, rate limiting, routing;
- aggregate several services into one response, in parallel, with timeouts;
- protect routes from each other with bulkheads sized by Little's Law;
- recognise the gateway's own risks: single point of failure, shared state, logic creep.

### 25.3 Core ideas

**What a gateway does.** It is a reverse proxy (Chapter 23) that knows about APIs: it terminates TLS, gives each request an ID that every service logs, authenticates the caller once, limits each caller's rate (Chapter 5), routes by path or version, and records metrics. Services behind it trust the gateway's word about who is calling.

**Authentication at the door.** Callers present an API key or a signed token. The gateway checks the signature with a key only it and the issuer hold; services receive the caller's identity in a header the gateway sets and clients cannot.

**Aggregation.** A page that needs three services can call them through the gateway in parallel: the wait is the slowest call, not the sum. Each call needs a timeout, and the response must say which parts are missing.

**Bulkheads.** A gateway has a limited number of workers or connections. If one back end slows down, requests to it hold workers longer, and soon nothing is left for the healthy routes. Give each route its own limit, sized as its request rate times its normal latency (Little's Law, Chapter 2) plus headroom.

**Keep it thin.** Business rules belong in the services. A gateway full of special cases becomes a shared monolith every team must change.

**Its own risks.** Every request passes through it, so run several instances in more than one zone. State it keeps in memory, such as rate-limit counters, splits across instances; keep it in a shared store.

*Diagram: One door: every request is identified, checked, limited and routed (the gateway's pipeline · the lab's Part A counts)*

A third of the morning's requests never reach a service: forged or missing keys, a client in a retry loop, and paths that do not exist.

### 25.4 Worked example

The citizen dashboard needs business registration (median 80 ms), land search (150 ms) and permits (100 ms). Called one after another, the dashboard takes their sum: 355 ms at p50 and 835 ms at p99. In parallel it takes the slowest: 174 ms and 603 ms.

Now land search slows to 5 seconds. At 50 requests a second, it would need 50 × 5 = 250 workers. With one shared pool of 60, it takes them all, and three quarters of the requests to every route are rejected. With at most 20 workers per route, business registration and permits lose nothing.

| Setting | Business registration rejected | Land search rejected | Permits rejected |
| --- | --- | --- | --- |
| One shared pool of 60 | 77.9% | 76.3% | 74.1% |
| At most 20 per route | 0.0% | 92.1% | 0.0% |

### 25.5 Trade-offs in practice

- **One gateway or one per client type.** A gateway per front end (backend for frontend) lets each app get the shapes it needs, at the cost of more gateways to run.
- **Tight timeouts against complete answers.** A timeout below a service's p99 cuts off normal responses; set each from its own service.
- **Bulkheads cost capacity.** A route limit too small rejects healthy traffic; size it from rate times latency.
- **Central control against a bottleneck.** The gateway is where policy is enforced and where an outage stops everything.

### 25.6 Common mistakes

- **One pool for all routes.** One slow back end takes the whole gateway down.
- **Rate limits in each instance's memory.** Two instances double every client's limit.
- **Rotating keys with no overlap.** Every client that has not updated is locked out at once.
- **Business logic in the gateway.** It grows into the hardest system to change.

### 25.7 The lab: a gateway for e-services

**Goal.** Send a morning's requests through a gateway pipeline and count what each step stops; build the citizen dashboard sequentially and in parallel, with and without timeouts; slow one back end and compare a shared worker pool with a bulkhead per route.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch25_api_gateway/eservices_gateway_lab.py` in the companion repository. Keys are signed with HMAC-SHA-256 using a lab secret; Parts B and C are simulations with fixed seeds.

The pipeline is four steps, each able to stop the request:

```python
def gateway(requests):
    """Run requests (t, key, path) through the pipeline. Returns status counts,
    per-service counts, and the request IDs issued."""
    buckets = collections.defaultdict(Bucket)
    status, served, ids = collections.Counter(), collections.Counter(), []
    for n, (t, key, path) in enumerate(requests):
        rid = f"req-{n:06d}"                        # 1. every request gets an ID, logged by every hop
        ids.append(rid)
        client = verify(key)                        # 2. authenticate once, here
        if client is None:
            status[401] += 1
            continue
        if not buckets[client].allow(t):            # 3. rate limit per client
            status[429] += 1
            continue
        prefix = "/" + path.strip("/").split("/")[0]
        service = ROUTES.get(prefix)                # 4. route
        if service is None:
            status[404] += 1
            continue
        status[200] += 1
        served[service] += 1
    return status, served, ids
```

In Part C a request is rejected when the gateway has no free worker, or when its route already holds its limit:

```python
            limit_hit = per_route_limit is not None and in_use[s] >= per_route_limit
            if len(busy) >= workers or limit_hit:
                rejected[s] += 1
                continue
```

**Steps.**

1. Run `python -m labs.ch25_api_gateway.eservices_gateway_lab`.
2. In Part A, record how many requests each step stopped and how many reached each service.
3. Most 429s come from one client. Which, and how many of its requests got through?
4. In Part B, compare sequential and parallel, and the effect of a 300 ms timeout.
5. Raise the timeout: `--timeout 600`. What happens to p99 and to incomplete dashboards, and why?
6. In Part C, compare the shared pool with the per-route limit. Then give land search more room: `--route-limit 40`.
7. Make land search only a little slow: `--slow-ms 500`. Why does the bulkhead of 20 now reject land search requests that the shared pool accepts?

**Results to expect.**

| Run | Result |
| --- | --- |
| A | 200: 5,987; 401: 200; 429: 2,706; 404: 107; 9,000 request IDs |
| B: sequential / parallel | p50 355 / 174 ms; p99 835 / 603 ms |
| B: parallel, 300 ms timeout | p99 300 ms; 13.81% incomplete |
| B: `--timeout 600` | p99 600 ms; 1.02% incomplete |
| C: shared pool / 20 per route | 77.9%, 76.3%, 74.1% rejected / 0.0%, 92.1%, 0.0% |
| C: `--route-limit 40` | 0.0%, 84.2%, 0.0% |
| C: `--slow-ms 500` | shared 0.0% everywhere; 20 per route rejects 26.5% of land search |

The gateway stops a third of the traffic before any service sees it, parallel calls halve the dashboard's wait, and a bulkhead turns one slow registry from an outage of everything into an outage of one route, provided each bulkhead is sized for its route's normal load.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can explain the 2,706 from the client's rate and the limit.
- [ ] I can say why a 300 ms timeout leaves 13.81% of dashboards incomplete.
- [ ] I can size a bulkhead from rate and latency.

### 25.8 Exercises and review questions

**Recall**

1. List six things an API gateway does.
2. What is a bulkhead, and what does it protect?
3. What are the gateway's own risks, and how do you reduce them?

**Extend the lab**

4. Instead of one timeout, set each service's timeout at its own p99. What are the dashboard's p99 and incomplete share now?
5. Rotate the signing key at t = 300 s while clients pick up the new key over the next 5 minutes. How many requests are rejected if the gateway accepts only the new key from the switch, and if it accepts both for a while?
6. Run client-07's retry loop through two gateway instances behind round robin, each with its own buckets. How many requests get through?

**Interview question**

7. "Design the gateway in front of a country's e-services, used by banks, law firms, agencies and a citizen portal. One registry is often slow. What does the gateway do, how does it keep one service from hurting the others, and how does it avoid becoming the outage itself?"

### 25.9 Summary and further reading

- A gateway is one door: request IDs, authentication, rate limits, routing and metrics, done once.
- Aggregate in parallel, with a timeout per service set from that service's p99.
- Give each route a bulkhead sized from rate times latency, so one slow service hurts only itself.
- Run several instances, keep shared state shared, and keep business logic out.

Further reading: Sam Newman, *Building Microservices*, second edition, O'Reilly, 2021, the chapters on communication styles and resilience. Michael Nygard, *Release It!*, second edition, Pragmatic Bookshelf, 2018, on bulkheads and timeouts.

## Chapter 26: Message queues

*Needs: Chapters 6, 9 and 11. Time: about 1.5 hours to read, 1 hour for the lab.*

### 26.1 The problem

A network of clinics sends an SMS reminder the morning of every appointment. At 06:00 the scheduler puts 2,000 jobs on a queue, one per appointment, and a pool of workers sends them. Patients who forget appointments cost the clinics a slot each; patients who get the same reminder three times stop trusting the messages.

Chapter 9 used a queue to survive an outage. This chapter opens the queue itself: how a job is handed to one worker, what happens when that worker crashes or is slow, why every job may arrive more than once, and what to do with a job that can never succeed.

### 26.2 Learning goals

By the end of this chapter you will be able to:

- explain receive, visibility timeout and delete, and why they give at-least-once delivery;
- choose a visibility timeout, and use heartbeats instead of a long one;
- make a consumer idempotent, so a repeated delivery does no repeated work;
- use a maximum receive count and a dead-letter queue for poison messages;
- size a worker pool from the backlog and the time per job.

### 26.3 Core ideas

**Receive, hide, delete.** A worker receives a message; the queue does not remove it but hides it from other workers for the visibility timeout. When the worker has done the work, it deletes the message. If it crashes, or is still working when the timeout passes, the message becomes visible again and another worker receives it. Nothing is lost, and nothing guarantees it is done only once: delivery is at least once.

**The visibility timeout** must be longer than the slowest normal job, or slow jobs are handed out twice while still running. It must also be short enough that a crashed worker's job is retried soon. One fixed value cannot do both well; a heartbeat that extends the timeout while the worker is alive can.

**Idempotent consumers.** Because a message can arrive more than once, the work must be safe to repeat. Record the job's key (here the appointment) as done in the same step as the work, and skip keys already recorded (Chapter 6).

**Poison messages and dead-letter queues.** A job that always fails, such as an invalid phone number, would be received forever. Count receives; after a maximum, move the message to a dead-letter queue, alert someone, and fix and redrive it.

**Ordering.** Most queues hand out visible messages in roughly arrival order, not exactly. When order matters, use a queue that keeps order within a group key (for example per patient), at the cost of throughput within each group.

**Sizing.** With jobs that take S seconds on average and W workers, the pool finishes about W / S jobs a second (Little's Law, Chapter 2). A backlog of N jobs drains in about N × S / W.

*Diagram: A received job is hidden, not removed: no delete in time and it comes back (one reminder job's life on the queue · the lab's defaults)*

The arrow back to "visible" is what makes queues reliable and what makes duplicates possible. Deduplication in the worker and a limit on receives deal with what it lets through.

### 26.4 Worked example

Most reminders take about 2 seconds to send, but 3% take 40 to 90 seconds when the SMS gateway is slow: about 4.1 seconds a job on average. Ten workers finish about 10 / 4.1 = 2.4 jobs a second, so 2,000 jobs take about 14 minutes before crashes and retries; the lab measures 17.7.

With a 30-second visibility timeout, every slow job outlives its timeout and becomes visible again while its first worker is still sending:

| Visibility timeout | Duplicate SMS (10 workers) | Last reminder sent |
| --- | --- | --- |
| 10 s | 18 | 17.7 min |
| 30 s | 12 | 17.7 min |
| 120 s | 0 | 16.4 min |
| 30 s, deduplicated | 0 | 17.7 min |

### 26.5 Trade-offs in practice

- **Short against long visibility timeouts.** Short ones retry crashed jobs fast and duplicate slow ones; long ones do the opposite. Heartbeats give both.
- **At-least-once and idempotent, or exactly-once.** Few systems offer exactly-once delivery, and those that do limit it to their own boundary; the SMS gateway is outside it. Make the effect idempotent.
- **Strict order costs throughput.** Order within a group key, not across the whole queue.
- **More workers drain faster** but raise the load on the SMS gateway and the database; size from the deadline.

### 26.6 Common mistakes

- **A visibility timeout shorter than the slowest normal job.** Every slow job is done twice.
- **Deleting before the work is done.** A crash then loses the job.
- **No maximum receive count.** One poison message cycles forever.
- **Recording "done" after acknowledging.** The window for a duplicate stays open.

### 26.7 The lab: send the morning's reminders through a queue

**Goal.** Simulate the 06:00 batch with a queue that hides received jobs for a visibility timeout, workers that sometimes crash or run slow, and a few jobs that always fail; measure drain time, duplicates and dead letters as you change workers, the timeout, deduplication and the receive limit.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch26_message_queues/reminder_queue_lab.py` in the companion repository. It is an event simulation with fixed seeds: 1% of jobs crash their worker, 3% are slow, 0.5% have a bad number.

Each time a worker is free it receives any visible job, hides it, and either sends it, crashes, or fails on a bad number:

```python
        m = rng.choice(avail)                   # like most queues, no strict order: any visible job
        m.receives += 1
        receives_total += 1
        if max_receives is not None and m.receives > max_receives:
            dlq.append(m)                       # moved aside after too many receives
            heapq.heappush(free, (t, w))
            continue
        m.visible_at = t + visibility
        d = rng.uniform(40, 90) if m.slow else rng.lognormvariate(0.7, 0.4)   # seconds; median 2 s
        if rng.random() < crash_rate:
            crashes += 1
            died = t + d * rng.random()
            if heartbeat:
                m.visible_at = died + visibility    # heartbeats stop when the worker dies
            heapq.heappush(free, (died + 5, w))     # dies mid-job; restarts 5 s later
            continue
        done = t + d
        if heartbeat:
            m.visible_at = done + visibility        # kept hidden while the worker is alive
        if not m.poison:
            sends.append((done, m.id))
            m.deleted_at = done if m.deleted_at is None else min(m.deleted_at, done)
        heapq.heappush(free, (done, w))
```

**Steps.**

1. Run `python -m labs.ch26_message_queues.reminder_queue_lab`.
2. In Part A, record when the last reminder goes out for 1, 2, 5, 10 and 20 workers. Does doubling the workers halve the time?
3. Why do duplicate SMS grow with the number of workers?
4. In Part B, compare 10, 30 and 120 second visibility timeouts.
5. Turn on deduplication: `--dedupe`. What happens to duplicates, and to the number of receives?
6. Remove the dead-letter queue: `--max-receives 0`. What happens to the bad jobs and to the queue?
7. Try `--workers 20 --visibility-timeout 120` and read Part C.

**Results to expect.**

| Run | Result |
| --- | --- |
| A: 1 / 2 / 5 / 10 / 20 workers | last reminder at 150.9 / 78.2 / 31.7 / 17.7 / 9.9 min; duplicates 0 / 4 / 6 / 12 / 22; 6 dead-lettered |
| B: visibility 10 / 30 / 120 s | duplicates 18 / 12 / 0 |
| `--dedupe` | duplicates 0 at every timeout; receives 2,071 / 2,061 / 2,049 |
| `--max-receives 0` | 4,018 receives; the queue never empties |
| `--workers 20 --visibility-timeout 120` | last reminder at 8.8 min, 0 duplicates, 6 dead-lettered |

Every good reminder goes out in every run: the queue loses nothing. What changes is how long it takes, how many patients hear twice, and whether a handful of bad numbers can keep the queue busy for ever.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can explain each duplicate as a slow job that outlived its timeout.
- [ ] I can say why deduplication leaves the receive count unchanged.
- [ ] I can estimate the drain time for 30 workers before running it.

### 26.8 Exercises and review questions

**Recall**

1. What does the visibility timeout do, and what happens when it expires?
2. What does at-least-once delivery promise, and what does it not?
3. What is a poison message, and what does a dead-letter queue do with it?

**Extend the lab**

4. Turn on heartbeats (`run(heartbeat=True)`) with a 30-second timeout. What happens to duplicates and to the drain time?
5. How many workers does it take to send every reminder within 10 minutes?
6. Make 10% of jobs crash their worker. Compare a 30-second and a 300-second visibility timeout.

**Interview question**

7. "Design the appointment-reminder system for a clinic network: 2,000 SMS every morning, some appointments booked the same day, an SMS gateway that is sometimes slow, and no patient should get the same reminder twice."

### 26.9 Summary and further reading

- A received message is hidden, not removed; without a delete in time it comes back. Delivery is at least once.
- Set the visibility timeout above the slowest normal job, or use heartbeats.
- Make consumers idempotent: record the job as done before acknowledging it, and skip repeats.
- Limit receives and send poison messages to a dead-letter queue; size workers from backlog times time per job.

Further reading: Gregor Hohpe and Bobby Woolf, *Enterprise Integration Patterns*, Addison-Wesley, 2003, the chapters on messaging channels and endpoints. Martin Kleppmann, *Designing Data-Intensive Applications*, O'Reilly, 2017, the chapter on stream processing.
# Part 3: Architectural patterns

Chapters 27 to 30 step back from single components to the shape of a whole system: how its parts talk (events, requests, peers), where its code runs (servers or functions), and how it is split (one service or many). Each chapter's lab puts two shapes side by side and measures what each costs.

## Chapter 27: Event-driven architecture

*Needs: Chapters 4, 6 and 26. Time: about 1.5 hours to read, 1 hour for the lab.*

### 27.1 The problem

A parcel-delivery service sends parcels across town on boda-bodas. Each order touches three services: the wallet service charges the sender, the dispatch service finds a free rider, and the rider app reports the delivery. Each service has its own database. There is no transaction that spans all three.

So what happens when the wallet is charged and no rider is free? Or a rider is assigned and the parcel cannot be delivered? The sender must get their money back and the rider must be freed, even if a message is lost or arrives twice. And when a report is wrong, someone must be able to work out what really happened.

### 27.2 Learning goals

By the end of this chapter you will be able to:

- describe events, event logs and read models, and how they differ from requests and tables;
- design a saga with a compensating step for each step;
- choose between orchestration and choreography;
- keep read models correct under at-least-once delivery and reordering;
- rebuild read models by replaying the log, with snapshots.

### 27.3 Core ideas

**Events.** An event records a fact that happened: "PaymentCaptured for order 42, 7,000 shillings". It is named in the past tense and never changed. Services publish events; others react to them. The publisher does not wait for, or know, who listens.

**The event log** keeps every event, in order, append-only. It is the record of what happened. Tables that answer questions (a wallet's balance, a rider's status) are **read models** derived from the log, and can be rebuilt from it.

**Sagas.** A business action that spans services is split into local steps, each a transaction in its own service. Each step has a **compensating step** that undoes its effect: a refund undoes a charge, a release undoes an assignment. If step 3 fails, steps 2 and 1 are compensated in reverse order. Compensation is not rollback: the charge happened and the refund is a new fact, both in the log.

**Orchestration or choreography.** An orchestrator (here, the delivery service) tells each service what to do next and records the saga's state; the flow lives in one place. With choreography each service reacts to the others' events; nothing coordinates, which couples services less and makes the flow harder to see.

**At least once, and out of order.** Buses redeliver (Chapter 26), so read models must ignore events they have already applied, usually by event ID. Events about one thing can arrive out of order; a version number per entity lets a read model ignore stale ones.

**Replay and snapshots.** Replaying the whole log rebuilds any read model, including one with a fixed bug or a new one. Snapshots of a read model's state let a restart replay only the events since the snapshot.

*Diagram: Each failed step undoes the ones before it; every step is an event in the log (the parcel saga's steps and compensations · the lab's 1,000 orders)*

No order ends half done: a failed step triggers the compensations for every step before it, and the log holds both the steps and their reversals.

### 27.4 Worked example

Of 1,000 orders, 34 fail at payment and need nothing undone. 966 are charged. Of those, 104 find no rider and are refunded; 862 get a rider, 28 of those deliveries fail, and those riders are released and the senders refunded. 834 are delivered. So the wallet service should hold 834 × 7,000 = 5,838,000 shillings, and any read model that disagrees is wrong.

| Read model | Duplicate deliveries | Wallet total | Riders with a wrong count |
| --- | --- | --- | --- |
| Deduplicated by event ID | 34 | 5,838,000 | 0 |
| Not deduplicated | 34 | 5,866,000 (28,000 too much) | 10 |
| Rebuilt by replaying the log | 0 | 5,838,000 | 0 |

### 27.5 Trade-offs in practice

- **Loose coupling against visibility.** Events let services change independently, but a flow spread across services is hard to follow; trace sagas end to end (Chapter 8).
- **Eventual consistency.** Read models lag the log; a user may see "assigning rider" for a moment after the rider is assigned.
- **Compensations are business decisions.** A refund may carry a fee; a parcel already picked up must be returned, not "un-picked".
- **The log grows.** Keep it as long as you may need to replay, and snapshot read models to bound restart time.

### 27.6 Common mistakes

- **Applying events without deduplication.** Every redelivery changes the balance again.
- **Last-event-wins on reordered events.** An old event overwrites a newer state.
- **Compensations that are not retried.** A refund that failed once is a sender who was never paid back.
- **Treating the read model as the truth.** It is a view; the log is the record.

### 27.7 The lab: run the parcel saga, then break and rebuild its read models

**Goal.** Run 1,000 parcel orders through a three-step saga with compensations, deliver the resulting events to two read models at least once, check the books with and without deduplication, and rebuild the read models by replaying the log.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch27_event_driven/parcel_saga_lab.py` in the companion repository. Every random choice uses a fixed seed.

The saga records each step as an event, and each failure is followed by the compensations for the steps before it:

```python
        emit("PaymentCaptured", o, amount=PRICE)
        if rng.random() >= rider_availability:
            emit("NoRiderFound", o)
            emit("PaymentRefunded", o, amount=PRICE)          # compensate step 1
            emit("OrderCancelled", o, reason="no rider")
            continue
        rider = f"rider-{rng.randrange(60):02d}"
        emit("RiderAssigned", o, rider=rider)
        if rng.random() < deliver_fail:
            emit("DeliveryFailed", o, rider=rider)
            emit("RiderReleased", o, rider=rider)              # compensate step 2
            emit("PaymentRefunded", o, amount=PRICE)          # compensate step 1
            emit("OrderCancelled", o, reason="delivery")
            continue
        emit("Delivered", o, rider=rider)
```

The read model skips any event it has already applied:

```python
    def apply(self, e):
        if self.dedupe:
            if e["id"] in self.seen:
                return                                   # already applied: skip
            self.seen.add(e["id"])
        k = e["kind"]
        if k == "PaymentCaptured":
            self.wallet += e["amount"]
        elif k == "PaymentRefunded":
            self.wallet -= e["amount"]
```

**Steps.**

1. Run `python -m labs.ch27_event_driven.parcel_saga_lab`.
2. Record the event counts. Check that every refund has a cause and every failed delivery a rider release.
3. Compare the wallet total with 834 × 7,000. Is any rider's count wrong?
4. Turn deduplication off: `--no-dedupe`. What is wrong now, and what does the replay show?
5. Make the bus worse: `--duplicate-rate 0.05 --no-dedupe`, then the same rate with deduplication on.
6. Make riders scarce: `--rider-availability 0.6`. Do the books still balance?

**Results to expect.**

| Run | Result |
| --- | --- |
| Default | 4,154 events; 34 payment failures, 104 no rider, 28 delivery failures; 132 refunds, 28 releases, 834 delivered; wallet 5,838,000, correct; 0 riders wrong |
| `--no-dedupe` | wallet 5,866,000, wrong by 28,000; 10 riders wrong; replay correct |
| `--duplicate-rate 0.05 --no-dedupe` | wrong by 245,000; 28 riders wrong (deduplicated: correct, 211 duplicates) |
| `--rider-availability 0.6` | 391 no rider, 402 refunds, 562 delivered |

The saga never leaves money taken without a delivery, and the log never lies. What goes wrong goes wrong in the read models, and replaying the log puts it right.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can trace the 132 refunds to their causes.
- [ ] I can explain why replay is correct when the live read model was not.
- [ ] I can say which events need deduplication and which would be harmless twice.

### 27.8 Exercises and review questions

**Recall**

1. What is a saga, and what is a compensating step?
2. Compare orchestration and choreography.
3. What is the relationship between the event log and the read models?

**Extend the lab**

4. Make each refund call fail 10% of the time. How many senders are refunded if the saga gives up after one try, and if it retries? Why is retrying safe?
5. Let the bus delay 2% of events by up to 10 places. How many orders show the wrong status with last-event-wins, and with a version check?
6. Snapshot the read models every 1,000 events. How many events does a restart replay, and is the state the same as a full replay?

**Interview question**

7. "Design the order flow for a parcel-delivery service whose payments, dispatch and tracking are separate services. Nobody may pay for a delivery that did not happen, and support staff must be able to explain any order's history."

### 27.9 Summary and further reading

- Events record facts; the log keeps them in order; read models are derived and can be rebuilt.
- A saga replaces a distributed transaction with local steps and compensations, run in reverse on failure.
- Delivery is at least once and sometimes out of order: deduplicate by event ID and version per entity.
- Replay fixes read models; snapshots keep replay short.

Further reading: Hector Garcia-Molina and Kenneth Salem, "Sagas", SIGMOD, 1987. Martin Kleppmann, *Designing Data-Intensive Applications*, O'Reilly, 2017, the chapter on stream processing.

## Chapter 28: Client-server architecture

*Needs: Chapters 2 and 16. Time: about 1.5 hours to read, 1 hour for the lab.*

### 28.1 The problem

A secondary school runs an e-library on one small server: students search the catalogue and open book pages during lessons. At the start of term the whole class also needs a 200 MB pack of textbooks on their laptops, and the school's Wi-Fi server can send only 20 megabits a second.

Two questions follow. How should the server handle many students at once when each page waits on storage, and how many students can it serve? And should the textbook pack come from the server at all, when 40 laptops sit in the same room, each able to pass on what it has?

### 28.2 Learning goals

By the end of this chapter you will be able to:

- describe the client-server model, its tiers, and when state lives on each side;
- compare server concurrency models: one thread, a pool, a thread per request, an event loop;
- size a thread pool with Little's Law, and recognise CPU-bound work threads cannot speed up in Python;
- compute how long a file takes to reach N machines from a server and peer to peer;
- weigh peer-to-peer distribution against its costs in control and security.

### 28.3 Core ideas

**Client and server.** Clients ask; a server answers, holds the shared data and enforces the rules. Most systems put several tiers behind the client (web, application, database). The server's capacity is shared by every client, so it is what has to scale.

**Concurrency models.** A server spends most of each request waiting (on disk, a database, another service). With *one thread* it serves one request at a time. A *pool* of N threads serves N at once and queues the rest, which bounds memory. A *thread per request* has no bound, and so no protection. An *event loop* runs one thread that switches between many waiting requests, using little memory per request.

**Sizing.** By Little's Law (Chapter 2), to serve R requests a second that each wait W seconds you need R × W requests in progress: 300 requests a second waiting 50 ms need 15 threads. Waiting is what threads and event loops overlap; computing is not. In CPython only one thread runs Python code at a time, so CPU-bound requests need processes, not threads.

**Peer to peer.** Every machine is both client and server. Distributing a file of F bits to N peers from a server with upload U takes N × F / U. Peer to peer, it takes at least the largest of F / U (the server must send every piece once), F / d (each peer must download the whole file at rate d) and N × F / (U + N × u), where u is each peer's upload: every new peer adds capacity.

**The costs of peers.** Peers join and leave, may upload nothing, may lie, and cannot be made to delete what they have. Peer to peer moves bytes well; authority, search and access control usually stay on a server.

*Diagram: From one server every copy crosses its link; peer to peer, laptops pass pieces on (a 200 MB textbook pack to 40 laptops · the lab's Part B)*

From the server, the time grows with every laptop. Peer to peer, each new laptop also adds upload, so the time barely grows.

### 28.4 Worked example

F = 200 MB = 1,600 megabits. From the server: 40 × 1,600 / 20 = 3,200 s, 53.3 minutes. Peer to peer: F / U = 80 s, F / d = 80 s, and 40 × 1,600 / (20 + 40 × 5) = 291 s. The largest is 291 s, 4.8 minutes; the lab's simulation of 2 MB pieces takes 4.9.

| Server model, each request waits 50 ms | Requests/s (build machine) | Little's Law limit |
| --- | --- | --- |
| One thread | 20 | 20 |
| Pool of 8 | 157 | 160 |
| Thread per request | 972 | (no bound) |
| Event loop | 991 | (no bound) |

### 28.5 Trade-offs in practice

- **Bound the server.** A pool or a connection limit queues extra work instead of letting it exhaust memory.
- **Event loops save memory**, but one slow computation blocks every request on that loop.
- **Thick or thin clients.** Logic in the client saves round trips and works offline, but every rule in the client must be checked again on the server.
- **Peer to peer for bulk bytes**, a server for identity, rules and the catalogue.

### 28.6 Common mistakes

- **Unbounded threads.** A burst creates thousands of threads and the server falls over.
- **Threads for CPU work in Python.** They wait for each other; use processes.
- **Blocking calls inside an event loop.** One slow call stops every request.
- **Sending large files to every client from one server** when the clients could share them.

### 28.7 The lab: load-test the e-library, then share the textbook pack

**Goal.** Load-test four server concurrency models with I/O-bound requests, and one with CPU-bound requests; then compute and simulate sending a 200 MB pack to 40 laptops from a server and peer to peer.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch28_client_server/elibrary_lab.py` in the companion repository. Part A starts real servers on 127.0.0.1 and sends real requests from 64 client threads: its figures vary by machine, so compare ratios, not exact numbers. Part B is a simulation with a fixed seed. Add `--skip-load-test` to run Part B alone.

A pool lets a fixed number of requests run and queues the rest:

```python
class Pool(socketserver.ThreadingMixIn, http.server.HTTPServer):
    """At most `size` requests handled at once, like a fixed pool of worker threads;
    the rest wait in line."""
    request_queue_size = 256

    def __init__(self, addr, handler, size=8):
        super().__init__(addr, handler)
        self.slots = threading.Semaphore(size)

    def process_request_thread(self, request, client_address):
        with self.slots:
            super().process_request_thread(request, client_address)
```

Part B's two formulas:

```python
def client_server_time(n, file_mb, server_mbps):
    return n * file_mb * 8 / server_mbps


def p2p_lower_bound(n, file_mb, server_mbps, peer_mbps, download_mbps):
    f = file_mb * 8
    return max(f / server_mbps, f / download_mbps, n * f / (server_mbps + n * peer_mbps))
```

**Steps.**

1. Run `python -m labs.ch28_client_server.elibrary_lab`.
2. In Part A, compare the four models on requests per second and median latency. Check one thread and the pool against Little's Law.
3. Compare the CPU-bound row with 1 / 0.02 = 50 requests a second. Why do 64 threads not help?
4. In Part B, compare the server alone with peer to peer.
5. Give the class 200 laptops: `--skip-load-test --peers 200`. How does each time change?
6. Slow every laptop's upload to 1 Mbit/s: `--skip-load-test --peer-mbps 1`. What limits peer to peer now?

**Results to expect.**

| Run | Result |
| --- | --- |
| A (build machine; yours will differ) | one thread 20/s; pool of 8 157/s; thread per request 972/s; event loop 991/s; CPU-bound, thread per request 45/s |
| B: default | server 53.3 min; peer to peer best 4.8 min, simulated 4.9 min |
| B: `--peers 200` | server 266.7 min; peer to peer best 5.2, simulated 5.3 |
| B: `--peer-mbps 1` | server 53.3 min; peer to peer best 17.8, simulated 17.9 |

Concurrency multiplies a server's throughput only for the waiting part of each request. And distributing a big file is limited by total upload capacity: a server's alone, or everyone's.

**Check your work.**

- [ ] My Part B numbers match, and my Part A ratios have the same order.
- [ ] I can size a pool for 300 requests a second at 50 ms each.
- [ ] I can explain the CPU-bound row.
- [ ] I can work out the peer-to-peer bound by hand.

### 28.8 Exercises and review questions

**Recall**

1. Describe four server concurrency models and when each fits.
2. Give the formulas for distribution time from a server and peer to peer.
3. What does peer-to-peer distribution make harder?

**Extend the lab**

4. Serve the CPU-bound requests with a process per request (`socketserver.ForkingMixIn`, Linux and macOS only). Compare with a thread per request.
5. Load-test pools of 8, 16 and 32 threads, and compare each with its Little's Law limit.
6. Make half the laptops upload nothing. How long does the pack take now?

**Interview question**

7. "Design the e-library for 200 schools, each with one small server and a slow link to the internet, where every class needs large content packs at the start of term."

### 28.9 Summary and further reading

- The server is shared by every client: bound its concurrency, and size it with Little's Law.
- Threads and event loops overlap waiting, not computing; use processes for CPU-bound work in Python.
- From a server, distribution time grows with N; peer to peer, each peer adds capacity.
- Keep authority on the server; use peers to move bytes.

Further reading: James Kurose and Keith Ross, *Computer Networking: A Top-Down Approach*, eighth edition, Pearson, 2021, the section on peer-to-peer file distribution. Dan Kegel, "The C10K problem", kegel.com, first published 1999 and revised for years after, on server concurrency models.

## Chapter 29: Serverless architecture

*Needs: Chapters 2 and 13. Time: about 1.5 hours to read, 1 hour for the lab.*

### 29.1 The problem

A savings and loans cooperative lets members check balances and request loans by dialling a USSD code. The menu service is small, but its traffic is uneven: almost nothing at night, a morning rush, an evening rush, and sudden bursts when an SMS promotion tells every member to dial in at noon. Two always-on servers sit idle most of the day.

A serverless platform runs the code only when a request comes, and bills per request. That looks ideal, until a member dialling at 3 a.m. waits almost a second for the platform to start an instance. This chapter measures that wait and finds the point where always-on servers become cheaper.

### 29.2 Learning goals

By the end of this chapter you will be able to:

- describe how a function-as-a-service platform runs, scales and bills code;
- explain cold starts and what makes them more or less frequent;
- simulate a day of traffic and measure cold starts by hour;
- compare a serverless bill with always-on servers and find the break-even;
- choose mitigations: keeping instances warm, provisioned instances, shorter start-up.

### 29.3 Core ideas

**Functions as a service.** You give the platform a function; it runs it in instances it creates and destroys as requests come and go, often one request per instance at a time. You do not manage servers, and you pay per request and per second of running time, not for idle time.

**Cold starts.** A request that finds no idle instance waits while the platform starts one: it loads the runtime and your code and runs your start-up (opening connections, reading configuration). That can take from a fraction of a second to several seconds. Idle instances are kept warm for a while, then reclaimed.

**When cold starts happen.** When traffic is so sparse that instances are reclaimed between requests (nights), and when traffic rises faster than warm instances free up (bursts). Steady traffic keeps instances warm.

**The bill.** Serverless cost grows in proportion to traffic. Always-on servers cost the same whether busy or idle, and come in whole machines, with at least two for redundancy. At low and spiky traffic serverless is cheaper; past some steady rate, servers are.

**Limits.** Execution time limits, no reliable local state between requests, concurrency limits, and harder local testing. Session state (a USSD session spans several requests) must live in an external store.

*Diagram: A request waits for a cold start only when no warm instance is idle (how a serverless platform answers one request · the lab's day)*

The same rule makes daytime fast and night-time slow: a warm instance is waiting only if requests come often enough to keep one.

### 29.4 Worked example

The lab's day has 667,351 requests and only 57 cold starts, 0.009%, so the p99 is still 60 ms. But at night there are 18 requests, and 7 of them (39%) wait 860 ms instead of 60.

At the lab's prices (assumptions, not a provider's list), the day costs $0.29 serverless against $2.40 for two always-on servers. The serverless bill grows with traffic and the servers' bill in steps of one machine:

| Traffic | Serverless, $/day | Always-on servers | Servers, $/day |
| --- | --- | --- | --- |
| x1 | 0.29 | 2 | 2.40 |
| x10 | 2.93 | 3 | 3.60 |
| x30 | 8.79 | 6 | 7.20 |
| x100 | 29.31 | 18 | 21.60 |

Serverless first costs more at 16.5 times today's traffic.

### 29.5 Trade-offs in practice

- **Pay per use against pay for capacity.** Serverless wins for low, spiky or unpredictable traffic; servers for high, steady traffic.
- **Cold starts against cost.** Keeping instances warm or provisioned removes cold starts and brings back the cost of idle capacity.
- **Start-up time is yours to shrink.** Small packages, lazy initialisation and reused connections shorten every cold start.
- **Lock-in.** Function code is portable; triggers, permissions and the surrounding services often are not.

### 29.6 Common mistakes

- **Judging cold starts by the p99 of the whole day.** Look at the quiet hours and the bursts, where they concentrate.
- **Heavy start-up code.** Every cold start pays for it.
- **Keeping session state in the instance.** The next request may land in another instance.
- **Moving to serverless without a bill forecast.** At high steady traffic it costs more.

### 29.7 The lab: a day of USSD traffic, run serverless

**Goal.** Simulate a day of USSD menu requests on a platform that starts instances on demand and reclaims idle ones; measure cold starts by hour, add a noon burst, and compare the day's bill with always-on servers as traffic grows.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch29_serverless/ussd_serverless_lab.py` in the companion repository. Traffic follows an hourly profile with random arrivals and a fixed seed. Prices are lab assumptions of a realistic order, not any provider's price list.

For each request, the platform reclaims instances idle too long, then reuses the most recently used idle instance or starts a new one:

```python
        idle = [(f, i) for f, i in idle if t - f <= keep_warm_s]      # reclaim the long-idle ones
        h = int(t // 3600)
        req_by_hour[h] += 1
        if idle:
            idle.sort()
            _, iid = idle.pop()                                         # most recently used
            d = SERVICE_S
        else:
            iid, next_id = next_id, next_id + 1
            d = COLD_S + SERVICE_S
            cold += 1
            cold_by_hour[h] += 1
        lat.append(d)
        billed += d
        heapq.heappush(busy, (t + d, iid))
```

**Steps.**

1. Run `python -m labs.ch29_serverless.ussd_serverless_lab`.
2. Record the day's cold starts and the p50 and p99. Why is the p99 still 60 ms?
3. Compare the hour after noon with the night. Who suffers cold starts?
4. Add the promotion: `--burst 200`. Where do the extra cold starts come from?
5. Reclaim idle instances after 1 minute: `--keep-warm-min 1`.
6. In Part B, find where serverless stops being cheaper.
7. Make start-up slow: `--cold-ms 3000`. What changes, and what does not?

**Results to expect.**

| Run | Result |
| --- | --- |
| Default | 667,351 requests; 57 cold starts (0.009%); p50 and p99 60 ms; 12:00 to 13:00: 3 cold; night: 18 requests, 39% cold |
| `--burst 200` | 181 cold starts, 127 of them between 12:00 and 13:00 |
| `--keep-warm-min 1` | 563 cold starts; 25 at noon; every night request cold |
| Part B | $0.29 against $2.40 today; serverless dearer from 16.5 times today's traffic |
| `--cold-ms 3000` | 58 cold starts, each now 3 seconds |

Cold starts are rare by count and concentrated by time: they fall on the night's few users and on everyone in a burst. And serverless is several times cheaper for this service until its traffic grows more than tenfold.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can explain why the day's p99 hides the cold starts.
- [ ] I can say why a burst causes cold starts even in the busiest hour.
- [ ] I can compute the cost of one more always-on server per day.

### 29.8 Exercises and review questions

**Recall**

1. What is a cold start, and when does it happen?
2. How does a serverless bill differ from a server bill?
3. Name three limits of serverless platforms.

**Extend the lab**

4. Keep 5 and then 20 instances always warm (provisioned). How many cold starts does the noon burst cause now?
5. With the noon burst, compare cold starts of 200 ms, 800 ms and 3,000 ms. Why do slower start-ups cause more cold starts?
6. Compare the cost per 1,000 requests of serverless and two always-on servers at today's traffic.

**Interview question**

7. "A cooperative's USSD menu has little traffic at night, rushes in the morning and evening, and bursts when promotions go out. Choose between serverless and always-on servers, and say how you would keep the menu responsive."

### 29.9 Summary and further reading

- Serverless runs code on demand, scales by starting instances, and bills per use.
- Cold starts fall on sparse traffic and on bursts; the day's p99 hides them.
- Provisioned instances and short start-up reduce cold starts; both have costs.
- Serverless is cheaper for low, spiky traffic; always-on servers win past a steady rate you can compute.

Further reading: Eric Jonas et al., "Cloud Programming Simplified: A Berkeley View on Serverless Computing", UC Berkeley technical report, 2019. Mohammad Shahrad et al., "Serverless in the Wild: Characterizing and Optimizing the Serverless Workload at a Large Cloud Provider", USENIX ATC, 2020.

## Chapter 30: Microservices architecture

*Needs: Chapters 8, 11, 16 and 25. Time: about 1.5 hours to read, 1 hour for the lab.*

### 30.1 The problem

A farm-advisory platform answers farmers' questions by SMS and app: when to plant, what the weather will do, which pest is eating the maize, what beans fetch at the nearest market. It began as one application. Now four teams want to release their parts on their own schedules, and the weather part needs ten times the machines of the rest during the planting season.

Splitting it into services solves that, and creates two new problems. Services must find each other while instances start, stop and crash. And a farmer's request now passes through several services, so it fails if any of them fails.

### 30.2 Learning goals

By the end of this chapter you will be able to:

- say when splitting a system into services pays, and what it costs;
- describe service discovery with a registry, heartbeats and TTLs, and client-side and server-side discovery;
- measure how long callers keep calling a dead instance, and shorten it;
- compute the availability of a request that needs several services;
- isolate failures with timeouts, fast retries on another instance, bulkheads and fallbacks.

### 30.3 Core ideas

**Why split.** Services let teams deploy independently, scale parts separately and choose different storage. Each service owns its data; others reach it only through its API or its events (Chapter 27). The price is every function call that became a network call: slower, and able to fail.

**Service discovery.** Instances come and go, so their addresses cannot be written into configuration. Each instance registers with a **registry** and sends **heartbeats**; the registry drops an instance that has been silent longer than its **TTL**. Callers look up the healthy instances (client-side discovery) or call a load balancer that does (server-side discovery, Chapter 16).

**Staleness.** After a crash, callers keep calling the dead instance until the registry drops it (up to the TTL) and they refresh their cached list. A short TTL detects crashes fast but drops healthy instances whose heartbeats were merely late; two or three heartbeat intervals is the usual compromise. Retrying a fast failure on another instance covers the gap.

**Availability multiplies.** If a request needs k services, each available a of the time, independently, it succeeds a^k of the time: eight services at 99.5% give 96.1%. Keep only what is essential on the synchronous path; make the rest optional with fallbacks, or move it to a queue.

**Failure isolation.** Timeouts on every call, circuit breakers (Chapter 11), bulkheads (Chapter 25) and fallbacks keep one service's trouble from spreading.

*Diagram: A dead instance keeps getting calls until the registry notices and callers refresh (service discovery with heartbeats and a cached list · the lab's Part A)*

Two delays add up after a crash: the registry's TTL and the caller's cache. Calls in that window go to the dead instance, unless the caller retries them elsewhere.

### 30.4 Worked example

The advice request needs farmer profile, weather and soil data (required), and market prices, a pest photo and an extension officer's notes (optional). Each is up 99.5% of the time.

| Request needs | Succeeds |
| --- | --- |
| 1 service | 99.50% |
| 3 required | 0.995³ = 98.51% |
| 3 required + 3 optional, all needed | 0.995⁶ = 97.04% |
| 3 required + 3 optional with fallbacks | 98.51% |
| 8 required | 0.995⁸ = 96.07% |

Fallbacks for the optional parts recover the 1.5 points that the extra services cost.

### 30.5 Trade-offs in practice

- **Start with a few services.** Split where teams or load force it; every split adds network calls, deployments and dashboards.
- **Detection speed against false alarms.** A short TTL finds crashes fast and drops healthy instances on a lost heartbeat.
- **Synchronous against asynchronous.** Calls give answers now and couple availability; events and queues decouple it and give answers later.
- **Shared libraries against duplication.** A shared client library spreads good practice (timeouts, retries) and couples releases.

### 30.6 Common mistakes

- **A distributed monolith.** Services that must be deployed together, or that share one database, keep the costs and lose the benefits.
- **Long chains of synchronous calls.** Availability multiplies down the chain.
- **Calls without timeouts.** One slow service holds every caller's threads (Chapter 25).
- **A TTL of one heartbeat.** Healthy instances flap in and out of the registry.

### 30.7 The lab: discovery, a crash, and a chain of services

**Goal.** Simulate a registry with heartbeats and callers with cached lists, crash one of four weather instances, and count the calls that go to it; then compute how often an advice request succeeds as it depends on more services, with and without fallbacks.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch30_microservices/advisory_registry_lab.py` in the companion repository. Part A is a step-by-step simulation with a fixed seed; Part B is exact arithmetic.

The registry keeps the time of each instance's last heartbeat and returns those heard from within the TTL:

```python
class Registry:
    def __init__(self, ttl):
        self.ttl, self.last_beat = ttl, {}

    def heartbeat(self, instance, t):
        self.last_beat[instance] = t

    def lookup(self, t):
        return sorted(i for i, b in self.last_beat.items() if t - b <= self.ttl)
```

The caller refreshes its cached list when it is older than the cache time, and calls instances in turn:

```python
        if t - cached_at >= cache_s:
            cached, cached_at = reg.lookup(t), t
        calls += 1
        target = cached[rr % len(cached)]
        rr += 1
        ok = target in alive
        if not ok:
            to_dead += 1
            if retry:                                  # a fast failure: try the next instance once
                target = cached[rr % len(cached)]
                rr += 1
                ok = target in alive
```

**Steps.**

1. Run `python -m labs.ch30_microservices.advisory_registry_lab`.
2. In Part A, record the failed calls and how long failures lasted. Which two delays add up to it?
3. Retry failed calls on the next instance: `--retry`.
4. Shorten both delays: `--ttl 6 --cache 5`.
5. In Part B, compare the chains, and the effect of fallbacks.

**Results to expect.**

| Run | Result |
| --- | --- |
| Default (TTL 15 s, cache 30 s) | 3,600 calls; 151 to the dead instance; 151 failed, over 30.0 s |
| `--retry` | 0 failed (201 reached the dead instance first) |
| `--ttl 6 --cache 5` | 27 failed, over 5.2 s |
| Part B | 99.50%; 98.51%; 97.04%, or 98.51% with fallbacks; 96.07% |

A crash costs every call made between the crash and the moment callers learn of it, unless they retry elsewhere. And every service added to the synchronous path takes its share off the success rate.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can explain the 30 seconds of failures from the TTL and the cache.
- [ ] I can compute a chain's availability by hand.
- [ ] I can say which of the advice request's services could be optional.

### 30.8 Exercises and review questions

**Recall**

1. How does a registry with heartbeats and a TTL work?
2. What isolates one service's failure from the others?
3. What do microservices cost that a single application does not?

**Extend the lab**

4. Try TTL 15 s with a 5 s cache, and TTL 6 s with no cache. How many calls fail, and for how long?
5. Eight required services: compare each being up 99.5% and 99.9%.
6. Lose 5% of heartbeats. How often does a TTL of 6, 11 and 16 seconds wrongly drop a healthy instance in an hour, and how many calls does a real crash cost with each?

**Interview question**

7. "An agricultural advisory platform has grown from one application to a dozen teams. Decide which parts become services, how they find each other, and how a farmer's question still gets an answer when one of them is down."

### 30.9 Summary and further reading

- Split into services for independent teams, releases and scaling; pay with network calls and operations.
- Registries, heartbeats and TTLs track instances; the TTL plus the caller's cache is the window in which callers hit a dead one.
- Availability multiplies along synchronous calls: keep the path short and make optional parts optional.
- Isolate failures with timeouts, retries elsewhere, breakers, bulkheads and fallbacks.

Further reading: Sam Newman, *Building Microservices*, second edition, O'Reilly, 2021. Martin Fowler and James Lewis, "Microservices", martinfowler.com, 2014.
# Part 4: Low-level design

Chapters 31 to 34 go inside one component and design it in code: the classes and interfaces, the data structures that decide what each operation costs, the rules that must hold after every change, and what happens when several threads or machines act at once. Each lab builds the design, then runs a case chosen to break the obvious version.

## Chapter 31: A taxi park with bays for buses, minibuses and boda-bodas

*Needs: Chapter 4. Time: about 1.5 hours to read, 1 hour for the lab.*

### 31.1 The problem

A town taxi park has bays of three sizes: large bays for buses, medium bays for minibus taxis and small bays for boda-bodas. Gate attendants with phones assign a bay to each vehicle as it comes in, free the bay when it leaves, and charge by the time it stayed. The software must say which bay, refuse when nothing fits, and never send two vehicles to one bay.

Two design questions hide in that. A boda-boda fits in a bus bay: should it get one? And when eight attendants press "assign" in the same second, what stops two of them getting the same bay?

### 31.2 Learning goals

By the end of this chapter you will be able to:

- turn a description into a small set of classes with one job each;
- put a changeable rule behind an interface (the strategy pattern) so the rest of the code does not change with it;
- choose a data structure by the cost of the operation done most often;
- explain why first fit wastes large bays and best fit does not;
- find a check-then-act race, make it happen on purpose, and remove it.

### 31.3 Core ideas

**Model the nouns, give each one job.** A `Bay` knows its number, size and current vehicle, and whether a vehicle fits. A `Park` owns the bays and handles arrivals and departures. A ticket records which vehicle went to which bay and when. Charging, reporting and the gate's screens sit outside these classes and call them.

**Put the rule that will change behind an interface.** Which bay to give is a policy, and policies change: nearest to the gate, smallest that fits, some bays reserved. The park calls a `Strategy` with two methods, `choose(size)` and `released(bay)`, and never asks which strategy it has. This is the strategy pattern: a new rule is a new class, and the park, its tests and its callers do not change.

**The data structure sets the cost.** First fit walks the bays from the gate until one fits: O(n) per vehicle. Best fit keeps a min-heap of free bay numbers for each size; it pops from the smallest size that fits, so each choice is O(log n), and returning a bay is one push.

**Allocation policy is about waste.** First fit gives every vehicle the nearest bay that fits, and the large bays are nearest, so small vehicles fill them and a bus finds none. Memory allocators face the same choice between first fit and best fit for the same reason.

**Check, then act, as one step.** Assigning a bay is two steps: find a free bay, then mark it taken. If two attendants find the same free bay before either marks it, both send a vehicle there. A lock around both steps, or a conditional write that only succeeds if the bay is still free (Chapter 4), makes them one step. Races like this show up rarely, so tests pass and the bug ships.

*Diagram: The park asks a strategy for a bay, and chooses and takes it under one lock (the taxi park's classes · one lock, one interface, two strategies)*

### 31.4 Worked example

Bays 0 to 5 are large and nearest the gate, 6 to 25 medium, 26 to 55 small. Early in the morning, before any bus comes, four boda-bodas and two minibuses arrive, then a bus.

| Arrival | First fit gives | Best fit gives |
| --- | --- | --- |
| Boda-boda 1 | bay 0 (large) | bay 26 (small) |
| Boda-boda 2 | bay 1 (large) | bay 27 (small) |
| Minibus 1 | bay 2 (large) | bay 6 (medium) |
| Boda-boda 3 | bay 3 (large) | bay 28 (small) |
| Minibus 2 | bay 4 (large) | bay 7 (medium) |
| Boda-boda 4 | bay 5 (large) | bay 29 (small) |
| Bus | turned away | bay 0 (large) |

Six arrivals of any kind use up every bus bay under first fit, though 50 smaller bays stand empty. Best fit gives a large bay only when nothing smaller fits.

### 31.5 Trade-offs in practice

- **Best fit against convenience.** Riders want bays near the gate. Best fit sends a boda-boda to the far end while a bus bay by the gate stands empty; a park may accept that, or reserve only some large bays.
- **One lock against many.** A single lock is simple and correct, and makes every assignment wait for the one before it. That is fine at a gate that handles a few vehicles a minute, not for a system serving thousands of parks at once.
- **In memory against in a database.** A real system keeps bays in a database shared by every attendant's phone. Then the lock becomes a transaction or a conditional update that sets the vehicle only where the bay is still empty (Chapter 4).
- **A general strategy against a special case.** Adding reserved bays to first fit moves the problem rather than removing it (exercise 4); changing the strategy removes it.

### 31.6 Common mistakes

- **One class that does everything.** Bay choice, pricing and printing in one place means every change touches all of them.
- **`if vehicle == "bus"` scattered through the code.** Put sizes in one type and compare them.
- **Check-then-act without making it atomic.** Two vehicles in one bay is a design bug, not bad luck.
- **Testing concurrency with one thread.** A race needs several threads and a gap between check and act; the lab widens the gap so that the race happens every run.

### 31.7 The lab: two strategies and a race at the gate

**Goal.** Run a 12-hour day at a park of 6 large, 20 medium and 30 small bays under first fit and best fit, and count the vehicles turned away; then let eight attendants assign bays at the same moment, with and without a lock.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch31_taxi_park/taxi_park_lab.py` in the companion repository. Arrivals and stays are random with a fixed seed: per hour, 40 boda-bodas staying about 20 minutes, 14 minibuses staying about 45, and 3 buses staying about 90.

Best fit keeps a heap of free bay numbers per size:

```python
class BestFit(Strategy):
    """The smallest size of free bay that fits; the nearest bay of that size.
    One min-heap of free bay numbers per size gives each answer in O(log n)."""

    def __init__(self, bays):
        super().__init__(bays)
        self.free = {s: [] for s in Size}
        for b in bays:
            heapq.heappush(self.free[b.size], b.number)

    def choose(self, vehicle_size):
        for size in Size:
            if size >= vehicle_size and self.free[size]:
                return self.bays[heapq.heappop(self.free[size])]
        return None

    def released(self, bay):
        heapq.heappush(self.free[bay.size], bay.number)
```

The park asks its strategy for a bay, then takes it. Without the lock, nothing stops another attendant choosing the same bay in between:

```python
    def arrive(self, vehicle, pause=0.0):
        """Assign a bay; `pause` widens the gap between choosing and taking it (Part B)."""
        if self.lock:
            with self.lock:
                return self._arrive(vehicle, pause)
        return self._arrive(vehicle, pause)

    def _arrive(self, vehicle, pause):
        bay = self.strategy.choose(VEHICLE_SIZE[vehicle.split("-")[0]])
        if bay is None:
            return None
        if pause:
            time.sleep(pause)
        if bay.vehicle is not None:
            bay.vehicle = bay.vehicle + "+" + vehicle        # two vehicles told to use one bay
        else:
            bay.vehicle = vehicle
        return bay
```

**Steps.**

1. Run `python -m labs.ch31_taxi_park.taxi_park_lab`.
2. In Part A, record how many buses, minibuses and boda-bodas each strategy turns away.
3. Explain from the worked example why first fit turns away buses.
4. In Part B, compare how many bays the 24 vehicles end up in, without and with the lock.
5. Run with two attendants: `--threads 2`.

**Results to expect.**

| Run | Result |
| --- | --- |
| Part A, first fit | turned away: 24 buses, 22 minibuses, 0 boda-bodas (served 4, 157, 504) |
| Part A, best fit | turned away: 4 buses, 0 minibuses, 0 boda-bodas (served 24, 179, 504) |
| Part B, no lock | 24 vehicles in 3 bays; 21 sent to a bay already taken |
| Part B, lock | 24 vehicles in 24 bays |
| `--threads 2` | no lock: 6 vehicles in 3 bays; lock: 6 in 6 |

Best fit serves 20 more buses and 22 more minibuses than first fit with the same bays. Without the lock, attendants who choose at the same moment choose the same bay.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can say why first fit loses buses although boda-bodas are never turned away.
- [ ] I can point to the two steps that the lock joins into one.
- [ ] I can add a third strategy without changing `Park`.

### 31.8 Exercises and review questions

**Recall**

1. What is a strategy, and what does the park gain by calling one?
2. What does each strategy cost per vehicle, and why?
3. What must happen as one step when an attendant assigns a bay, and why?

**Extend the lab**

4. Keep the last 2 free large bays for buses, under first fit. How many buses and minibuses are turned away now?
5. In a park of 5,000 small bays filling with 2,000 boda-bodas, how many bays does first fit examine per choice? Compare a heap pop.
6. Replace the park-wide lock with one lock per bay, taken only if it is free without waiting. Does any bay get two vehicles? How many bays do attendants pass over?

**Interview question**

7. "Design the software for a taxi park with bays of three sizes and several gates. Show the classes, how a bay is chosen, how you stop two vehicles getting one bay, and how you would test it."

### 31.9 Summary and further reading

- Give each class one job; put the rule that will change behind an interface.
- Choose data structures by the operation done most: a heap per size makes each choice O(log n).
- Best fit keeps large bays for large vehicles; first fit fills them with small ones.
- Choosing a bay and taking it must be one atomic step, and a test must force the race to prove it.

Further reading: Erich Gamma, Richard Helm, Ralph Johnson and John Vlissides, *Design Patterns: Elements of Reusable Object-Oriented Software*, Addison-Wesley, 1994 (the Strategy pattern). Donald E. Knuth, *The Art of Computer Programming, Volume 1: Fundamental Algorithms*, third edition, Addison-Wesley, 1997, section 2.5 (first fit and best fit allocation).

## Chapter 32: A savings-group contribution and expense splitter

*Needs: Chapter 4. Time: about 1.5 hours to read, 1 hour for the lab.*

### 32.1 The problem

A savings group of eight members keeps its accounts in a phone app. Members pay for shared things (hall hire for the meeting, a contribution to a member's family funeral, transport to visit a project) and each expense is split among the members it was for. At the end of the season the app tells everyone who pays whom, and members send the money by mobile money, paying a fee on each transfer.

Two things must be right. Every split must add up to the shilling, or the treasurer's books never balance. And the settlement should need few transfers, because each one costs a fee and a reminder.

### 32.2 Learning goals

By the end of this chapter you will be able to:

- store and split money in whole units so that every split adds up exactly;
- share the leftover units fairly over many splits;
- reduce a season of expenses to one balance per member, and check that the balances sum to zero;
- settle balances with at most n − 1 transfers, and say when the greedy rule is not the fewest;
- write the invariants a money module must keep, and test them.

### 32.3 Core ideas

**Money is an integer.** Floating-point numbers cannot hold most decimal fractions exactly, and rounding each share on its own loses or invents units: 10,000 shillings split three ways and rounded is 3,333 three times, one shilling short. Store amounts as whole shillings (or cents, where cents exist) and never let a share be computed in floating point.

**Splits must account for the remainder.** Divide with remainder: each share gets the quotient, and the remainder goes one unit at a time to some members. Over a season the same members should not always pay the extra unit, so rotate where the extras start. For splits by weight (one member took more), give each member the whole part of their weighted share and hand out the leftover units by the largest fractional remainder.

**Balances, not expenses.** For each member, total what they paid minus what they owe. Every expense adds its amount once and subtracts its shares, which sum to the same amount, so the balances always sum to zero: a check the app can run after every change. Settlement then only has to move money from members with negative balances to members with positive ones.

**Settling.** Repeatedly let the biggest debtor pay the biggest creditor as much as one of them needs. Each transfer brings at least one member to zero, so n members need at most n − 1 transfers. The fewest possible is n minus the largest number of separate groups whose balances each sum to zero, because each such group can settle within itself. Finding those groups is NP-hard in general, but an exact search is quick for a group of eight to fifteen.

**Invariants make the tests.** Shares sum to the amount; balances sum to zero; transfers bring every balance to zero. Tests that check these over thousands of random splits catch more than a few examples chosen by hand.

*Diagram: Netting the season into balances turns 2,137 transfers into 7 (from expenses to transfers · 500 expenses, 8 balances, 7 transfers)*

### 32.4 Worked example

Five members end a season with these balances (positive means the group owes them):

| Member | Balance |
| --- | --- |
| Akello | −5,000 |
| Byaruhanga | +4,000 |
| Chebet | +5,000 |
| Draru | −6,000 |
| Ekwaro | +2,000 |

They sum to zero. The greedy rule: Draru, the biggest debtor, pays Chebet, the biggest creditor, 5,000, leaving Draru at −1,000. Akello pays Byaruhanga 4,000, leaving Akello at −1,000. Akello and Draru each pay Ekwaro 1,000. That is 4 transfers.

But Akello and Chebet form a group that sums to zero, and so do Draru, Byaruhanga and Ekwaro. Akello pays Chebet 5,000; Draru pays Byaruhanga 4,000 and Ekwaro 2,000. That is 3 transfers: 5 members minus 2 groups.

### 32.5 Trade-offs in practice

- **Fewest transfers against who pays whom.** The fewest transfers may ask a member to pay someone they never shared an expense with. Some groups prefer that each debt goes back to the member who paid.
- **Fewest transfers against smallest amounts.** Fewer transfers can mean larger ones; with a fee per transfer, fewer usually wins.
- **Exact search against a rule of thumb.** The exact search is fine for a group; for a market of thousands of traders, use the greedy rule and accept a few extra transfers.
- **Rounding rules are a policy.** Who pays the extra shilling is a decision for the group, written down and applied the same way every time.

### 32.6 Common mistakes

- **Floats for money.** Shares that do not add up, and balances that sum to a few shillings that belong to nobody.
- **Rounding each share separately.** Even with integers, rounding a weighted share on its own misses the total.
- **Storing balances by hand.** Derive them from the recorded expenses, so they can always be explained and rebuilt.
- **One transfer per share of every expense.** Correct, and hundreds of times more transfers than needed.

### 32.7 The lab: split a season, then settle it

**Goal.** Split 500 random expenses among a group of eight members in whole shillings and in floats, compare the totals, then settle the season three ways: share by share, greedily, and with the fewest transfers.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch32_savings_splitter/splitter_lab.py` in the companion repository. The expenses are random with a fixed seed: each is paid by one member and shared by between two and eight.

A split that adds up exactly and rotates the extra shillings:

```python
def split(amount, n, start=0):
    """Split `amount` whole shillings into `n` shares that differ by at most 1
    and add up exactly. The extra shillings go to members starting at `start`,
    so over many splits nobody always pays the extra."""
    base, extra = divmod(amount, n)
    return [base + (1 if (i - start) % n < extra else 0) for i in range(n)]
```

The greedy settlement:

```python
def greedy_settle(bal):
    """Repeatedly let the biggest debtor pay the biggest creditor."""
    bal = list(bal)
    transfers = []
    while True:
        cr = max(range(len(bal)), key=lambda i: bal[i])
        db = min(range(len(bal)), key=lambda i: bal[i])
        if bal[cr] == 0:
            return transfers
        x = min(bal[cr], -bal[db])
        transfers.append((db, cr, x))
        bal[cr] -= x
        bal[db] += x
```

**Steps.**

1. Run `python -m labs.ch32_savings_splitter.splitter_lab`.
2. In Part A, compare the two splits of 10,000 shillings three ways.
3. Over the 500 expenses, count the splits that do not add up, and the sum of all balances, for each kind of split.
4. In Part B, compare the number of transfers paying share by share, greedily, and the fewest possible.
5. In Part C, compare greedy with the fewest for the worked example's five balances.
6. Run a shorter season: `--expenses 50`.

**Results to expect.**

| Run | Result |
| --- | --- |
| Part A, 10,000 three ways | whole shillings 3,334 + 3,333 + 3,333 = 10,000; floats 3,333 × 3 = 9,999 |
| Part A, 500 expenses | splits that do not add up: whole shillings 0, floats 381; balances sum to 0 and −36 |
| Part B | share by share 2,137 transfers; greedy 7; fewest 7 |
| Part C | greedy 4 transfers; fewest 3 |
| `--expenses 50` | floats: 39 splits wrong, balances sum to +11; share by share 214; greedy 7; fewest 7 |

Integer splits never lose a shilling; float splits lose or invent 36 over a season. Netting balances turns 2,137 transfers into 7.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can explain why the balances must sum to zero.
- [ ] I can settle the worked example in 3 transfers by hand.
- [ ] I can say why greedy needs at most n − 1 transfers.

### 32.8 Exercises and review questions

**Recall**

1. Why are floats wrong for money, and what is used instead?
2. What does netting balances do to the settlement problem?
3. Why can greedy settlement need more transfers than the fewest, and why is the fewest hard to find in general?

**Extend the lab**

4. Give the extra shillings always to the first members of each split instead of rotating. How many extra shillings does each member pay over the season?
5. Split 10,000 shillings in the proportions 3:2:2 by the largest-remainder method. Over 10,000 random weighted splits, how often does rounding each share miss the total?
6. On random groups of 8, 10, 12 and 14 members, compare greedy with the fewest transfers. How long does the exact search take?

**Interview question**

7. "Design the money module of an app that lets a group record shared expenses and tells members who pays whom at the end. Show how you store amounts, split them, and settle, and what you test."

### 32.9 Summary and further reading

- Keep money in whole units; split with remainder and decide, once, who pays the extra unit.
- Derive balances from recorded expenses; they always sum to zero.
- Greedy settlement needs at most n − 1 transfers; the fewest is n minus the most zero-sum groups.
- Test invariants over many random cases, not a few chosen ones.

Further reading: Tom Verhoeff, "Settling Multiple Debts Efficiently: An Invitation to Computing Science", *Informatics in Education* 3(1), 2004, pages 105 to 126. Martin Fowler, *Patterns of Enterprise Application Architecture*, Addison-Wesley, 2002 (the Money pattern and its allocation of remainders).

## Chapter 33: A move validator for a schools' chess league

*Needs: no earlier chapter; knowing how the chess pieces move helps. Time: about 1.5 hours to read, 1.5 hours for the lab.*

### 33.1 The problem

A schools' chess league runs its games through a phone app. Players enter each move; the app accepts it only if it is legal, keeps the game record, and declares checkmate or stalemate. Arbiters settle disputes from the app's record, so a validator that accepts one illegal move, or refuses one legal move, decides games wrongly.

Most moves are easy. The rules that go wrong are the rare ones: castling, en passant, promotion, and moves that would leave one's own king in check. A test that plays a few ordinary games never reaches them. This chapter is about designing logic with many special cases, and about proving it correct.

### 33.2 Learning goals

By the end of this chapter you will be able to:

- represent a game state completely, including the rights and history that the board alone does not show;
- generate legal moves in two stages: every move the pieces allow, then a filter that removes moves leaving the king attacked;
- use a counting function (perft) and published counts as a test oracle;
- choose test inputs that reach the rare rules early;
- narrow a wrong count down to the move under which the bug lives.

### 33.3 Core ideas

**The state is more than the board.** Whether a move is legal depends on whose turn it is, whether each king and rook has moved (castling rights), and whether a pawn has just advanced two squares (the en passant square). A position therefore stores the board, the side to move, the castling rights and the en passant square. The standard text form of all this is FEN, one line per position, which makes test positions easy to write down.

**Generate, then filter.** Writing one rule for "does this move leave my king in check?" is much easier than writing pin, discovered-check and king-safety rules for every piece. So the generator first makes every pseudo-legal move (what the pieces allow, ignoring the king's safety), then plays each one and rejects it if the mover's king is attacked afterwards. Castling adds its own conditions: the squares between king and rook are empty, and the king is not in check, does not cross an attacked square and does not land on one.

**Count to test.** perft(d) is the number of legal move sequences of length d from a position. Counts for standard positions are published and agreed by many independent programs. If a generator's counts match at several depths, it agrees with the rules everywhere those positions reach; one missing rule changes the number.

**Pick positions that reach the rules.** From the starting position, no castling, en passant capture or promotion can happen in three moves, so its counts cannot catch those bugs at shallow depth. Test positions such as "Kiwipete" and "position 4" are built so that castling, en passant, promotion and pins appear within the first two or three moves.

**Divide to find the bug.** When a count is wrong, split it by first move (perft divide) and compare with a trusted program; then go down one level under the move that differs, until the wrong move is found.

*Diagram: One filter catches pins and checks, and counting catches a missing rule (the move validator · generate, filter, count)*

### 33.4 Worked example

From the starting position White has 20 legal moves: each of 8 pawns can move one or two squares (16 moves) and each knight has two squares (4 moves). After any of them Black also has 20, because no first move by White blocks or attacks anything of Black's yet: perft(2) = 20 × 20 = 400.

At depth 3 the moves start to interact. Some of White's second moves are only possible because of the first (a bishop can leave once a pawn has moved), and some are blocked. The count, 8,902, can no longer be worked out as a product; it has to be counted, and the published value is what the generator must reproduce.

### 33.5 Trade-offs in practice

- **Simple and slow against fast and complex.** Copying the position for every move and testing the king afterwards is easy to get right. Engines that search millions of positions a second use bitboards and incremental updates, and need perft even more.
- **One generator for everything.** Validation, checkmate detection and stalemate detection all use the same legal-move list; there is one place for every rule.
- **Depth against time.** Deeper counts catch more, and grow 20 to 50 times per level. A suite of several positions at depth 3, with one at depth 4, runs in seconds.
- **Rules beyond the move.** Repetition, the fifty-move rule and time controls sit on top of the move generator, as game-level rules.

### 33.6 Common mistakes

- **Testing only from the starting position.** It cannot reach the rare rules at depths a test can afford.
- **Checking pins piece by piece.** It misses en passant, which removes two pawns from a rank at once (exercise 6).
- **Forgetting state that the board does not show.** Castling rights and the en passant square must be part of the position.
- **Castling only out of check.** The king also may not pass through or land on an attacked square.

### 33.7 The lab: prove the validator by counting

**Goal.** Run a legal-move generator against published perft counts for four standard positions; then leave out one rule at a time and see which positions catch it.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch33_chess_validator/chess_lab.py` in the companion repository. The expected counts are the published values for the starting position, Kiwipete, and test positions 3 and 4. The option `--skip` leaves out one rule: castling through check, en passant, or promotion.

The legal-move filter and the count are short; the work is in the pseudo-legal generator:

```python
    def legal_moves(self):
        return [m for m in self.pseudo_moves() if not self.play(m).in_check(self.white)]


def perft(pos, depth):
    if depth == 0:
        return 1
    moves = pos.legal_moves()
    if depth == 1:
        return len(moves)
    return sum(perft(pos.play(m), depth - 1) for m in moves)
```

**Steps.**

1. Run `python -m labs.ch33_chess_validator.chess_lab`.
2. Check that every count matches the published one.
3. Go one level deeper where published counts allow: `--max-depth 4`.
4. Leave out one rule at a time: `--skip "castling through check"`, `--skip "en passant"`, `--skip promotion`. Note which positions catch each, and whether the starting position does.
5. Explain why the counts catch a missing rule that a few played games would not.

**Results to expect.**

| Run | Result |
| --- | --- |
| Default | all counts match: start 20, 400, 8,902; Kiwipete 48, 2,039, 97,862; position 3 14, 191, 2,812; position 4 6, 264, 9,467 |
| `--max-depth 4` | start 197,281 and position 3 43,238, both matching |
| `--skip "castling through check"` | Kiwipete 2,043 and 98,196 (expected 2,039 and 97,862) |
| `--skip "en passant"` | Kiwipete 2,038 and 97,766; position 3 depth 3 2,810; position 4 depth 3 9,463 |
| `--skip promotion` | position 4 228 and 8,093 (expected 264 and 9,467) |
| Any `--skip` | the starting position still gives 20, 400 and 8,902 |

Times depend on the machine; on the build machine the default run takes under a second, and depth 4 from the start about one more.

Every missing rule changes some count, and none changes the starting position's.

**Check your work.**

- [ ] My counts match the table.
- [ ] I can say which test position catches each missing rule, and why the starting position does not.
- [ ] I can explain why the filter catches pins without a rule for pins.
- [ ] I can describe how divide narrows a wrong count to one move.

### 33.8 Exercises and review questions

**Recall**

1. What is perft, and why do matching counts show the generator is right?
2. How does generating pseudo-legal moves and then filtering them handle pins and checks?
3. What conditions must hold for castling, and for an en passant capture?

**Extend the lab**

4. With castling through check left out, divide Kiwipete's depth-2 count by White's first move. Under which moves is the count wrong, and why those?
5. How many checkmates are there among the positions reached after exactly 4 moves (plies) from the start?
6. In the position `8/8/8/KPp4r/8/8/8/6k1 w - c6 0 1`, is the en passant capture legal? How many legal moves does White have?

**Interview question**

7. "Design the move validation for an online chess app. Show how you represent a position, how you decide a move is legal including the special rules, and how you prove your code is right."

### 33.9 Summary and further reading

- Store everything a rule depends on: board, side to move, castling rights, en passant square.
- Generate pseudo-legal moves, then reject any that leaves the king attacked: one rule covers pins and checks.
- Prove the generator by counting against published perft values, from positions that reach the rare rules.
- Divide a wrong count by first move to find the bug.

Further reading: Chess Programming Wiki, "Perft" and "Perft Results" (the published counts used in the lab). FIDE, *Laws of Chess*, in force from 1 January 2023, Article 3 (the moves of the pieces, including castling, en passant and promotion).

## Chapter 34: A distributed log for mobile-money transaction events

*Needs: Chapters 19, 21, 26 and 27. Time: about 1.5 hours to read, 1 hour for the lab.*

### 34.1 The problem

A mobile-money platform records every deposit, withdrawal and transfer as an event. Many systems read those events: fraud checks, customers' statements, agents' commissions, the regulator's reports. Each reads at its own pace, some need to read last week's events again after a bug fix, and none may miss an event or see one account's events out of order (a withdrawal before the deposit that funded it looks like fraud).

A message queue (Chapter 26) deletes a message once it is consumed, so a second reader or a replay is impossible. The platform needs a log: an append-only, ordered record that many readers can read, and read again. This chapter designs the inside of one, split into partitions so that it scales.

### 34.2 Learning goals

By the end of this chapter you will be able to:

- describe a log's partitions, offsets and retention;
- choose a partition key that keeps the order that matters, and see the cost of a hot key;
- explain how a consumer group shares partitions, and what happens when a member dies;
- say whether committing an offset before or after processing gives at-least-once or at-most-once delivery;
- make a consumer idempotent, so that repeated events do no harm.

### 34.3 Core ideas

**A log is an append-only list with positions.** Producers append events; each event's position in its partition is its offset. Consumers do not remove events: each one remembers the offset it has processed up to and reads on from there. The log keeps events for a retention period (a week, say), so any consumer can start again from an earlier offset.

**Partitions spread the load; keys keep the order.** One list on one machine cannot take all the traffic, so the log is split into partitions on different brokers, each replicated as in Chapter 19. A producer picks the partition by hashing the event's key, here the account. All of one account's events land in one partition, in order; events in different partitions have no order between them, and do not need one.

**One key, one partition.** A super agent that makes a fifth of all transactions sends a fifth of all events to one partition, however many partitions there are. Splitting a hot key (by till, say) spreads it, at the price of the order across its parts.

**Consumer groups share the partitions.** Each partition is read by exactly one member of a group, so a group of three reading six partitions gives each member two. A group cannot use more members than there are partitions. Different groups (fraud, statements) read the same log independently, each with its own offsets. When a member dies, the group rebalances: its partitions go to the survivors, who carry on from the last committed offsets.

**When to commit decides what a crash costs.** Committing after processing means a crash between the two repeats the batch: at-least-once. Committing before processing means a crash between the two skips the batch: at-most-once. Payments need at-least-once delivery plus an idempotent consumer, for example one that applies an event only if its per-account sequence number is higher than the last one it applied. That gives exactly-once effects.

*Diagram: One account, one partition: the super agent doubles one partition's load (the transaction log · 6 partitions keyed by account, a group of 3 consumers)*

c2 owns the hot partition, so it does the most work; if c2 dies after processing a batch but before committing it, a survivor reads that batch again.

### 34.4 Worked example

20,000 transactions a day go into 6 partitions, keyed by account. One super agent makes 20% of them, 4,000, and they all land in its partition. The other 16,000 spread over all six, about 2,667 each. So the super agent's partition holds about 2,667 + 4,000 = 6,667, twice the average of 3,333. A group of three consumers, two partitions each, waits on whichever member owns that partition.

Now member c2 reads a batch of 100 events from partition 2, processes them, and dies before committing. Partition 2 goes to a survivor, which reads from the last committed offset: the same 100 events, processed a second time. A balance service that adds every event it sees now counts 100 transactions twice; one that skips any sequence number it has already applied does not.

### 34.5 Trade-offs in practice

- **More partitions against fewer.** More partitions allow more consumers and spread load; each one costs files, memory and rebalancing time, and none of them splits a hot key.
- **Per-key order against global order.** Keep the order that the business needs (per account) and no more; a global order means one partition.
- **Commit often against commit rarely.** Frequent commits mean fewer repeats after a crash, and more writes.
- **Retention against cost.** Keeping a month of events allows a month of replay, on disks someone pays for.
- **Rebalancing.** Recomputing every assignment moves partitions that did not need to move; sticky assignment moves only the dead member's.

### 34.6 Common mistakes

- **Expecting order across partitions.** Only events with the same key are ordered.
- **Committing before processing a payment.** A crash loses it silently.
- **Assuming no duplicates.** At-least-once delivery repeats events; consumers must be idempotent.
- **Adding consumers to fix a hot partition.** One partition is read by one member; extra members sit idle.

### 34.7 The lab: partitions, a crash and a consumer group

**Goal.** Write 20,000 transactions from 500 accounts and one super agent to a partitioned log, crash one member of a consumer group mid-batch, and count missing, repeated and out-of-order events with each commit policy; then see how much a bigger group helps.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch34_distributed_log/momo_log_lab.py` in the companion repository. The log is simulated in one process: each partition is a list, and consumers take turns reading batches of 100. The transactions are random with a fixed seed.

The producer hashes the account to pick a partition, and the partition returns the event's offset:

```python
def partition_for(key, partitions):
    return int.from_bytes(hashlib.md5(key.encode()).digest()[:4], "big") % partitions


class Log:
    def __init__(self, partitions):
        self.parts = [[] for _ in range(partitions)]

    def append(self, key, value):
        p = partition_for(key, len(self.parts))
        self.parts[p].append((key, value))
        return p, len(self.parts[p]) - 1                 # (partition, offset)
```

A consumer processes a batch and commits its offset, in one order or the other; `dies` marks the batch during which the member crashes:

```python
                if commit == "before":
                    committed[p] += len(events)
                    if dies:
                        break
                    processed += [(k, s, g) for k, (s, g) in events]
                else:
                    processed += [(k, s, g) for k, (s, g) in events]
                    if dies:
                        break
                    committed[p] += len(events)
```

**Steps.**

1. Run `python -m labs.ch34_distributed_log.momo_log_lab`.
2. In Part A, record the events per partition and find the hot one.
3. Try twice as many partitions: `--partitions 12`. Does the hot partition shrink?
4. In Part B, record events processed, missing and repeated, and the order breaks.
5. Commit before processing: `--commit before`.
6. In Part C, compare the busiest member's load as the group grows.

**Results to expect.**

| Run | Result |
| --- | --- |
| Part A | 2,961, 2,606, 6,688, 2,825, 2,557, 2,363 events; partition 2 holds 2.01 times the average |
| `--partitions 12` | the super agent's partition holds 5,207; 3.12 times the average |
| Part B, commit after | 20,100 processed; 0 missing; 100 twice; account order broken 63 times; global order 89 |
| `--commit before` | 19,900 processed; 100 missing; 0 twice; account order broken 0 times |
| Part C | busiest member: 20,000 (1 consumer), 12,255 (2), 9,513 (3), 6,688 (6), 6,688 (8, with 2 idle) |

Global order breaks in every run, and that is expected; account order breaks only where a batch was replayed. No group size brings the busiest member below the hot partition's 6,688 events.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can say which commit policy loses events and which repeats them.
- [ ] I can explain why 8 consumers do no better than 6.
- [ ] I can describe a consumer that turns the 100 repeats into no harm.

### 34.8 Exercises and review questions

**Recall**

1. What are a partition and an offset, and what does a consumer commit?
2. What order does a partitioned log keep, and what order does it not?
3. How does a consumer group divide the work, and how do two groups read the same log?

**Extend the lab**

4. Make the consumer idempotent: apply an event only if its account sequence number is above the last one applied. Count repeats, account order breaks and missing events.
5. Key the super agent's transactions by till (8 tills) instead of by agent. How even are the partitions now, and what order is lost?
6. With 12 partitions and 6 consumers, kill one consumer. How many partitions move under range assignment, and under a sticky assignment that moves only the dead member's?

**Interview question**

7. "Design the event pipeline for a mobile-money platform, so that fraud, statements and commissions can each read every transaction, in order per account, without losing any, and replay a day after a bug."

### 34.9 Summary and further reading

- A log keeps events in order within each partition; consumers keep their own offsets and can replay.
- The partition key decides what stays in order and where load lands; a hot key stays hot.
- A consumer group gives each partition to one member; more members than partitions sit idle.
- Commit after processing and make consumers idempotent: at-least-once delivery with exactly-once effects.

Further reading: Jay Kreps, Neha Narkhede and Jun Rao, "Kafka: a Distributed Messaging System for Log Processing", NetDB workshop, 2011. Jay Kreps, "The Log: What every software engineer should know about real-time data's unifying abstraction", LinkedIn Engineering, 16 December 2013. Martin Kleppmann, *Designing Data-Intensive Applications*, O'Reilly, 2017, chapter 11.
# Part 5: High-level design, foundations

Chapters 35 to 46 design whole services, one problem at a time: making identifiers, limiting traffic, finding things fast, spreading load, storing data across machines, caching under pressure, signing people in, and the patterns that keep money correct when machines fail. Each chapter starts from a requirement, chooses a design, and runs a lab that shows where the obvious design breaks.

## Chapter 35: A short-link and note-sharing service for SMS campaigns

*Needs: Chapters 5 and 14. Time: about 1.5 hours to read, 1 hour for the lab.*

### 35.1 The problem

An SMS carries 160 characters. A health campaign, a savings group or a school that wants to send a link to a form or a note cannot spend 90 of them on a web address. A short-link service turns a long link into a code of a few characters, sends readers on to the long link when they tap the code, and forgets the link when the campaign ends.

The design questions are: how to make codes that are short, unique and hard to guess; how to answer millions of taps quickly when a few links get most of them; and how to clear out links nobody will open again.

### 35.2 Learning goals

By the end of this chapter you will be able to:

- write numbers in Base62 and size a code for a number of links;
- predict collisions among random codes with the birthday estimate, and avoid them;
- explain why consecutive codes can be enumerated;
- size a cache from how concentrated reads are;
- choose between lazy expiry and a sweep.

### 35.3 Core ideas

**Requirements first.** Creating links is rare: a campaign makes a few thousand. Opening them is common, and bunched: most taps come in the hours after an SMS goes out. So the service is read-heavy, the read path must be fast and always available, and a write can take a few milliseconds more.

**Codes.** Base62 uses the digits and both cases of the alphabet: 62 symbols. Five characters give 62⁵ ≈ 916 million codes, seven give 3.5 trillion. There are three ways to make a code: count (Base62 of a counter, never collides), draw at random, or take part of a hash of the long link (the same link always gets the same code).

**The birthday estimate.** Drawing n codes at random from N possible codes gives about n²/2N pairs that collide: 200,000 codes of five characters already give about 22. A collision without a check silently replaces someone's link. Check each new code and draw again, or use a counter.

**Guessable codes.** Counter codes are consecutive, so anyone holding one can walk to the next thousand. If links lead to private notes, scramble the counter (a keyed permutation of it) or use random codes long enough that guessing is hopeless, and limit how fast anyone can try (Chapter 5).

**Read path.** Taps follow popularity: a few links take most of them. A cache in front of the store (Chapter 14) that holds the hot links answers most taps without touching the database. Redirect with HTTP 302 if you want to count every tap; a 301 lets browsers skip the service next time.

**Expiry.** Each link has a time to live. Lazy expiry deletes a link when someone opens it after it expired; but old campaign links are rarely opened, so most are never deleted. A periodic sweep removes them.

*Diagram: A code is made once and read many times, so a small cache takes most reads (the short-link service · a write path and a read path)*

The write path runs once per link; the read path runs once per tap, and the cache keeps most taps away from the store.

### 35.4 Worked example

A national campaign service expects 10 million links a year, kept for a year.

| Question | Working | Answer |
| --- | --- | --- |
| Counter code length | 62⁴ = 14.8 million covers a year; 62⁵ = 916 million covers decades | 5 characters |
| Random code length for under 1 expected collision | n²/2N < 1 with n = 10 million: 62⁷ gives 14, 62⁸ gives 0.23 | 8 characters, or 7 with a check |
| Storage | 10 million × about 300 bytes | about 3 GB |
| Peak taps | 2 million SMS sent in an hour, 10% tapped in the first 10 minutes | about 330 taps a second |

At 330 taps a second, one database could cope, but a cache costs little and protects the store from the next, bigger campaign.

### 35.5 Trade-offs in practice

- **Counter against random codes.** Counters are short and never collide, but need one source of numbers (hand out blocks of numbers to each server) and are guessable unless scrambled. Random codes need no coordination but must be longer or checked.
- **Hash codes.** The same long link gets the same code, which saves storage when many people shorten the same link, but two campaigns can no longer track their taps separately.
- **301 against 302.** A permanent redirect is cached by browsers and saves load; a temporary one lets you count taps and change the target.
- **Lazy expiry against a sweep.** Lazy expiry costs nothing extra on reads; a sweep costs a scan but frees the storage.

### 35.6 Common mistakes

- **Random codes with no uniqueness check.** Collisions start long before the space is full.
- **Taking the leading characters of a big number written in Base62.** Leading digits are uneven, so codes collide more than the estimate says; take the number modulo 62^length instead. The lab's first version made exactly this mistake.
- **Consecutive codes for private notes.** Anyone can enumerate them.
- **Relying only on lazy expiry.** Links nobody opens stay forever.

### 35.7 The lab: codes, a cache and expiry

**Goal.** Make 200,000 codes three ways and count collisions; serve 500,000 skewed taps through an LRU cache of three sizes; and run 90 days of campaigns with lazy expiry and with a daily sweep.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch35_short_links/short_link_lab.py` in the companion repository. Every random choice uses a fixed seed.

Base62 and random codes with an optional check:

```python
def base62(n):
    """Write a non-negative integer in Base62: 0-9, A-Z, a-z."""
    if n == 0:
        return ALPHABET[0]
    out = []
    while n:
        n, r = divmod(n, 62)
        out.append(ALPHABET[r])
    return "".join(reversed(out))


def counter_codes(n, start=100_000_000):
    """Codes from a counter: never collide, but the next one is easy to guess."""
    return [base62(start + i) for i in range(n)]


def random_codes(n, length, rng, retry):
    """Random codes of a fixed length. Without a check, two links can get the
    same code and the second overwrites the first."""
    taken, codes, collisions = set(), [], 0
    for _ in range(n):
        code = "".join(rng.choice(ALPHABET) for _ in range(length))
        while code in taken:
            collisions += 1
            if not retry:
                break
            code = "".join(rng.choice(ALPHABET) for _ in range(length))
        taken.add(code)
        codes.append(code)
    return codes, collisions
```

**Steps.**

1. Run `python -m labs.ch35_short_links.short_link_lab`.
2. In Part A, compare the collisions of the four ways to make a code with the birthday estimate.
3. Look at the counter codes printed. What can someone holding one of them do?
4. Try shorter and longer codes: `--length 4`, then `--length 6`.
5. In Part B, record the hit ratio of each cache size; then make taps less concentrated: `--skew 0.7`.
6. In Part C, compare the links stored after 90 days with lazy expiry and with a daily sweep.

**Results to expect.**

| Run | Result |
| --- | --- |
| Part A (5 characters) | counter 0; random unchecked 20 collisions (estimate 21.8); checked 0 lost, 20 retries; hash prefix 27 |
| `--length 4` | random 1,327 collisions (estimate 1,353.5); hash prefix 1,329 |
| `--length 6` | random 0 (estimate 0.4); hash prefix 0 |
| Part B | cache of 1%, 5%, 20% of links: hit ratio 47.4%, 64.3%, 79.5% |
| `--skew 0.7` | hit ratio 10.3%, 24.3%, 47.4% |
| Part C | lazy only: 179,651 links stored, 119,651 expired; daily sweep: 60,000 stored, 0 expired |

Collisions follow the birthday estimate, a cache's value follows how concentrated taps are, and lazy expiry alone keeps two dead links for every live one.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can work out a code length for a number of links.
- [ ] I can say why a 1% cache answers nearly half the taps in one run and a tenth in the other.
- [ ] I can explain why lazy expiry leaves old links behind.

### 35.8 Exercises and review questions

**Recall**

1. What is Base62, and how many codes do five characters give?
2. What is the birthday estimate, and what does it say about random codes?
3. How do links expire, and why is lazy expiry not enough?

**Extend the lab**

4. How many characters do random codes need for under one expected collision with 1 million, 10 million and 100 million links? How many retries does a check need for 1 million 6-character codes?
5. Guess 1,000,000 random 5-character codes against 200,000 live ones, and walk forward 10,000 codes from one known counter code. How many live links does each find?
6. A new link takes 30% of all taps from halfway through Part B's stream. Compare an LRU cache of 1% with an LFU cache (keep the links opened most often).

**Interview question**

7. "Design a link shortener for SMS campaigns that handles a national campaign's taps, keeps private notes private, and cleans up after itself."

### 35.9 Summary and further reading

- Read-heavy: optimise the read path, cache hot links.
- Size codes with the birthday estimate; check random codes; never expose a plain counter.
- Expire with a time to live, and sweep: lazy expiry alone keeps dead links.

Further reading: Alex Xu, *System Design Interview: An Insider's Guide*, 2020, the chapter on designing a URL shortener. RFC 9110, *HTTP Semantics*, 2022, sections 15.4.2 and 15.4.3 (301 and 302 redirects).

## Chapter 36: A weather and market-price alert system for farmers

*Needs: Chapters 9, 11 and 26. Time: about 1.5 hours to read, 1 hour for the lab.*

### 36.1 The problem

Farmers subscribe by SMS to the alerts they want: rain and storm warnings for their district, and the day's prices for their crops at nearby markets. Every morning the system sends prices to 100,000 farmers. Some mornings the weather service issues a storm warning that must reach a district within minutes, while the prices are still going out. SMS providers accept a limited number of messages a second, fail some of them, and sometimes go down altogether.

The design has to decide what is sent first, what happens when sending fails, and how a farmer's "STOP" is honoured.

### 36.2 Learning goals

By the end of this chapter you will be able to:

- separate subscriptions, fan-out and sending into their own parts;
- use a priority queue so urgent messages do not wait behind bulk ones;
- retry with exponential backoff, and say why immediate retries fail during an outage;
- fail over between providers with a circuit breaker, and price the trade-off;
- check preferences at send time, not only at queue time.

### 36.3 Core ideas

**Three parts.** Subscriptions record who wants what (district, crops, language, opt-outs). Fan-out turns one event, "storm warning for Kasese", into one message per matching farmer. Senders drain a queue at the rate the providers accept. Keeping them apart lets each scale and fail on its own (Chapters 9 and 26).

**Priority.** A queue in arrival order serves 100,000 prices before a warning that arrived a minute later. A priority queue serves warnings first and prices when no warning waits. Bulk messages are delayed a little; urgent ones are not delayed by bulk.

**Retries and backoff.** Some sends fail for a moment and succeed if tried again. Retrying immediately during an outage uses up every attempt in seconds; waiting longer each time (30, 60, 120 seconds, with a cap on attempts) spreads attempts across the outage (Chapter 11).

**Failover.** A second provider costs more per message but keeps messages moving when the first is down. A circuit breaker decides when to switch: after a run of failures it sends traffic to the backup for a while, then tries the main provider again.

**Late checks.** A message can wait minutes in the queue. A farmer who replies STOP in that time must not receive it, so opt-outs are checked when the message is sent, as well as when it is queued.

*Diagram: Warnings jump the queue; a breaker moves sending to the backup (the alert pipeline · fan-out, a priority queue, a sender with failover)*

Each part has one job; the breaker on the sender decides which provider gets the traffic.

### 36.4 Worked example

Providers take 100 messages a second in total. At 09:00 the prices for 100,000 farmers are queued; at 09:01 a storm warning for 20,000 farmers arrives.

| Queue | Messages ahead of the last warning | Time to send them |
| --- | --- | --- |
| One queue, arrival order | about 94,000 prices still waiting + 20,000 warnings | about 1,140 s, 19 minutes |
| Priority queue | 20,000 warnings | about 200 s |

The lab measures 1,134 s and 193 s for the 95th percentile, close to this arithmetic. Priority costs the prices about three minutes.

### 36.5 Trade-offs in practice

- **Speed against cost.** The backup provider is dearer; failing over sooner and to a bigger backup delivers warnings faster and costs more.
- **Breaker threshold.** A low threshold reacts quickly to an outage and also trips on an ordinary bad day, moving traffic to the dearer provider when retries would have done.
- **Starvation.** Under constant urgent traffic, bulk messages never go; reserve a share of capacity for them, or raise their priority as they age.
- **At least once.** A retry after a lost acknowledgement can send a message twice; an idempotency key per message lets providers and the sender drop duplicates.

### 36.6 Common mistakes

- **One queue for everything.** Urgent messages wait behind bulk ones.
- **Retries without backoff or a cap.** They are used up in seconds or pile up forever.
- **Measuring only delivered messages.** During an outage, the median delay of messages that arrived looks excellent because the rest were lost; count losses too.
- **Checking opt-outs only when queueing.**

### 36.7 The lab: a storm warning on price morning

**Goal.** Send 100,000 price messages and 20,000 storm warnings through providers that take 100 messages a second; compare one queue with a priority queue; take the main provider down for 15 minutes and compare no retry, retry with backoff, and retry with failover; then check opt-outs at queue time and at send time.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch36_farm_alerts/alert_lab.py` in the companion repository. The simulation steps one second at a time with a fixed seed. Providers charge for delivered messages: 20 UGX on the main provider, 35 on the backup.

The sender's loop, with the opt-out check at send time and the breaker:

```python
                if kind == PRICE and opt_out_check == "send" and t >= 20 and farmer in opted_out:
                    out["suppressed"] += 1
                    continue
                if prov.send(t, rng):                     # providers charge for delivered messages
                    out["cost"] += prov.cost
                    a_fails_in_row = 0 if prov is a else a_fails_in_row
                    if kind == WARNING:
                        out["warning_delay"].append(t - made)
                    else:
                        out["price_delay"].append(t - made)
                        out["after_stop"] += farmer in opted_out and t >= 20
                    continue
                if prov is a:
                    a_fails_in_row += 1
                    if failover and a_fails_in_row >= breaker_after:
                        breaker_open_until, a_fails_in_row = t + 60, 0     # try main again in a minute
                        out["breaker_trips"] += 1
                if retry and attempt < 5:
                    wait = 30 * 2 ** attempt if backoff else 1          # 30, 60, 120, 240, 480 s
                    push(delayed, kind, farmer, made, attempt + 1, at=t + wait)
                else:
                    out["warning_lost" if kind == WARNING else "price_lost"] += 1
```

**Steps.**

1. Run `python -m labs.ch36_farm_alerts.alert_lab`.
2. In Part A, compare the warning delays with one queue and with a priority queue. What do the prices lose?
3. In Part B, look at the run with no retry and no failover. Why does its warning p50 look so good?
4. Compare retry with backoff, and retry with failover: losses, delays and cost.
5. Try a shorter outage, `--outage-min 5`, and a bigger backup, `--backup-per-s 100`.
6. In Part C, count the farmers who receive a price message after replying STOP.

**Results to expect.**

| Run | Result |
| --- | --- |
| Part A, one queue | warnings p50 1,042 s, p95 1,134 s; prices p95 969 s; 2.39M UGX |
| Part A, priority queue | warnings p50 102 s, p95 193 s; prices p95 1,173 s; 2.39M UGX |
| Part B, no retry, no failover | 14,129 warnings and 76,113 prices lost; 0.59M UGX |
| Part B, retry with backoff | 271 warnings lost; warnings p50 1,243 s; prices p95 2,069 s; 2.38M UGX |
| Part B, retry and failover | 0 lost; warnings p50 146 s, p95 332 s; prices p95 1,630 s; 3.04M UGX |
| `--outage-min 5` | retry: warnings p50 402 s, 0 lost; failover: p50 146 s, 2.61M UGX |
| `--backup-per-s 100` | failover: warnings p95 196 s; 3.69M UGX |
| Part C | checked at queue time: 488 sent after STOP; at send time: 0 |

Priority cuts the warning delay tenfold; failover turns a 20-minute delay into 5 minutes for about 0.66M UGX more on an outage morning.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can work out the queue delay from the message counts and the sending rate.
- [ ] I can explain why the cheapest run in Part B is the worst one.
- [ ] I can say where the opt-out check must go and why.

### 36.8 Exercises and review questions

**Recall**

1. Why does a priority queue help, and what can it do to bulk messages?
2. What are retries with backoff and failover for, and how do they differ?
3. When must preferences such as opt-outs be checked?

**Extend the lab**

4. On a day with no outage, open the breaker after 3, 5 and 20 failures in a row, with the main provider failing 2% or 30% of messages. How often does it trip, and what does the day cost?
5. Retry after 1 second instead of backing off, during the 15-minute outage without failover. How many warnings are lost?
6. How big must the backup be (25, 50, 75 or 100 messages a second) to keep warnings p95 under 5 minutes during the outage, and at what cost?

**Interview question**

7. "Design an SMS alert system for farmers that sends daily prices and urgent weather warnings, survives a provider outage, and respects opt-outs."

### 36.9 Summary and further reading

- Separate subscriptions, fan-out and sending.
- Put urgent messages in front with a priority queue.
- Retry with backoff and a cap; fail over with a circuit breaker; count losses, not only delays.
- Check opt-outs at send time.

Further reading: Michael T. Nygard, *Release It!*, second edition, Pragmatic Bookshelf, 2018, on circuit breakers and timeouts. Marc Brooker, "Exponential Backoff And Jitter", AWS Architecture Blog, 2015.

## Chapter 37: A per-subscriber rate limiter for a USSD gateway

*Needs: Chapters 4 and 5. Time: about 1.5 hours to read, 1 hour for the lab.*

### 37.1 The problem

A USSD gateway connects phones dialling a short code (balance checks, mobile-money menus, voting) to the services behind it. Scripts on a few phones can open sessions in a tight loop and starve everyone else, so the gateway allows each phone number 10 sessions a minute. The gateway runs on four nodes, and a request can land on any of them.

Chapter 5 built rate limiters on one machine. Here the count must hold across machines: how do four nodes agree on a number that each of them changes, without a network round trip slowing every session?

### 37.2 Learning goals

By the end of this chapter you will be able to:

- show how read-then-write loses updates on a shared counter, and fix it with an atomic increment;
- count the round trips a shared limiter costs;
- weigh local token batches against stranded tokens;
- remove coordination by routing each key to one node, and say what a node failure then costs;
- choose between a fixed and a sliding window.

### 37.3 Core ideas

**Lost updates.** If a node reads the count (9), compares it with the limit, and writes 10, another node can read 9 in between and also write 10: two sessions, one count. The read and the write must be one indivisible step: an atomic increment that returns the new value (INCR in an in-memory store), a compare-and-set, or a lock (Chapter 4).

**The price of sharing.** A shared store means one round trip per session. At a few thousand sessions a second that is manageable, but it adds latency to every session and makes the store a dependency: if it is down, the gateway must decide whether to admit everyone (fail open) or no one (fail closed).

**Local batches.** A node can take several tokens at once from the store and spend them locally. That saves round trips when one key is busy (a partner application), but for a person with a limit of 10 whose sessions land on different nodes, tokens sit unused on one node while another refuses.

**A home node.** If the gateway sends every request from a number to the same node (number modulo the node count, or consistent hashing, Chapter 45), that node can count alone: no round trips, no sharing, exact. The cost appears when a node fails and its numbers move to a node that knows nothing of their counts.

**Windows.** A counter that resets each minute admits a burst just before the minute and another just after. A sliding window (the last 60 seconds) or a token bucket smooths the edge.

*Diagram: A shared count needs an atomic step per request; a home node needs none (two ways to count per subscriber across four gateway nodes)*

On the left every request crosses the network to one counter; on the right the router does the work once, by choosing the node.

### 37.4 Worked example

The gateway handles 1,200 sessions a second at peak. A round trip to the shared store takes 1 ms inside the data centre.

| Design | Store calls a second | Added delay per session | When the store is down |
| --- | --- | --- | --- |
| Shared store, every request | 1,200 | 1 ms | fail open or closed |
| Batches of 5 | fewer, but few people make 5 sessions on one node | 1 ms on most sessions | tokens already held keep working |
| Home node | 0 | 0 | no store to fail; a failed node loses its counts |

The delay is small either way; the real differences are what breaks and what is wrongly refused.

### 37.5 Trade-offs in practice

- **Exactness against dependence.** A shared store is exact while it is up; a home node is exact while nodes stay up.
- **Batches.** Good for busy keys, wasteful for quiet ones.
- **Fail open or closed.** For a gateway, failing open for a short time usually hurts less than refusing every session.
- **Window shape.** Fixed windows are cheapest to store; sliding windows and buckets treat edges fairly.

### 37.6 Common mistakes

- **Read, compare, write.** Lost updates let bursts through.
- **Dividing the limit by the number of nodes.** Uneven routing refuses people under their limit.
- **Forgetting expiry.** Counters for numbers that went quiet must expire, or the store fills.
- **Testing with one node.** The race needs several nodes and real concurrency.

### 37.7 The lab: one subscriber at once, then a minute of traffic

**Goal.** Send 80 requests from one number at once through 8 nodes and count the sessions admitted with read-then-write and with an atomic increment; then run a minute of traffic from 10,000 subscribers over 4 nodes through five designs.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch37_ussd_rate_limiter/limiter_lab.py` in the companion repository. Part A uses real threads; Part B is a simulation with a fixed seed that counts round trips instead of timing them.

The tempting version and the atomic one:

```python
def allow_read_then_write(store, key, gap):
    """The tempting version: read, compare, write back. Two requests can both
    read 9 and both write 10."""
    n = store.get(key)
    if n >= LIMIT:
        return False
    time.sleep(gap)                          # the network round trip between read and write
    store.set(key, n + 1)
    return True


def allow_atomic(store, key):
    return store.incr_by(key) <= LIMIT
```

**Steps.**

1. Run `python -m labs.ch37_ussd_rate_limiter.limiter_lab`.
2. In Part A, compare the sessions admitted by the two versions.
3. Try two nodes: `--threads 2`.
4. In Part B, compare round trips and wrong refusals for the store on every request, batches of 2 and 5, and per-node limits.
5. Compare the home-node design with the shared store.
6. Try two gateway nodes: `--nodes 2`.

**Results to expect.**

| Run | Result |
| --- | --- |
| Part A | read-then-write: 80 admitted; atomic: 10 |
| `--threads 2` | read-then-write: 20 admitted; atomic: 10 |
| Part B, store on every request | 39,332 round trips; 36,329 admitted; 0 refused under the limit |
| Part B, batches of 2 / 5 | 28,425 / 27,252 round trips; 1,445 / 10,287 refused under the limit |
| Part B, each node alone (2 each) | 0 round trips; 7,504 refused under the limit |
| Part B, home node per number | 0 round trips; 36,329 admitted; 0 refused under the limit |
| `--nodes 2` | batches of 2 / 5 refuse 501 / 1,195; per-node limits 1,251; home node 0 |

No design admits anyone over the limit in Part B; they differ in round trips and in how many honest sessions they refuse.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can explain the 80 sessions in Part A step by step.
- [ ] I can say why batches save so few round trips here.
- [ ] I can describe what happens to home-node counts when a node fails.

### 37.8 Exercises and review questions

**Recall**

1. Why does read-then-write fail, and what fixes it?
2. What does a shared counter cost per request, and what do batches trade for it?
3. How does routing each number to one node remove the need for a shared store?

**Extend the lab**

4. With home nodes, node 0 fails halfway through the minute and its numbers move to node 1. How many sessions are admitted over the limit, for how many subscribers?
5. A script sends 10 requests at 0:59 and 10 at 1:01. How many does a fixed one-minute window admit, and a sliding 60-second window?
6. A partner application sends 5,000 requests a minute with a limit of 6,000 over 4 nodes. Count round trips with batches of 1, 10 and 100.

**Interview question**

7. "Design a per-number rate limit for a USSD gateway running on several nodes. What happens when the counter store is down, and when a node dies?"

### 37.9 Summary and further reading

- A shared count needs an atomic update.
- Every shared check is a round trip; batches help busy keys and strand tokens for quiet ones.
- Routing each key to one node removes coordination, until a node fails.
- Prefer sliding windows or buckets to fixed windows.

Further reading: the Redis documentation for INCR, including its rate-limiter patterns (redis.io). Stripe, "Scaling your API with rate limiters", Stripe engineering blog, 2017.

## Chapter 38: Medicine-name autocomplete for pharmacies

*Needs: Chapters 14 and 22. Time: about 1.5 hours to read, 1 hour for the lab.*

### 38.1 The problem

A pharmacy app looks up medicines from the national list as the pharmacist types: after three or four letters it should offer the five names most likely wanted, quickly, on a slow connection. Popularity changes with the seasons: in a malaria season, artemether combinations are looked up far more often than in the dry months.

The design must answer a prefix in a few steps however long the list, keep suggestions up to date, and not flood the server with a request per keystroke.

### 38.2 Learning goals

By the end of this chapter you will be able to:

- build a trie and find all names under a prefix;
- precompute the top k completions at every node, and say what it costs;
- decay popularity counts with a half-life so suggestions follow the season;
- debounce requests on the client, and choose the delay;
- check that a fast index gives the same answers as a slow one.

### 38.3 Core ideas

**A trie.** A tree with one letter per edge: every name that starts with "art" sits under the node reached by a, r, t. Finding that node takes one step per letter, however many names there are. Collecting every name under it still means walking the whole subtree.

**Top k at every node.** When the trie is built, each node stores the k most popular names below it, computed bottom-up from its children's lists. A lookup then finds the node and reads its list: one step per letter. The price is memory (k references per node) and rebuilding when counts change.

**Decay.** Counting lookups for ever lets last year's favourites outrank this month's. Multiply every count by a factor each day so that a count halves over a chosen half-life; recent lookups then dominate. Rebuild the top-k lists every few minutes from the decayed counts, and swap the new trie in whole.

**Debouncing.** A phone that asks after every keystroke sends a request per letter, most of them for prefixes the pharmacist has already typed past. Waiting until typing pauses for a short time sends far fewer, at the cost of that wait.

*Diagram: Each node keeps its top five, so a lookup costs one step per letter (autocomplete · a trie with cached top five, rebuilt from decayed counts)*

A lookup walks three edges and reads a stored list; the heavy work happens when the trie is rebuilt from the log.

### 38.4 Worked example

With 3,000 names and lookups of three-letter prefixes:

| Method | Work per lookup | Grows with |
| --- | --- | --- |
| Scan the list | 3,000 names | the whole list |
| Walk the trie below the prefix | about 500 nodes | the names under the prefix |
| Read the stored top 5 | 3 nodes | the letters typed |

At 50 lookups a second per pharmacy and 2,000 pharmacies, the scan would examine 300 million names a second; the stored lists, 300,000 node steps.

### 38.5 Trade-offs in practice

- **Freshness against cost.** Rebuilding the lists often keeps them current and costs CPU; a few minutes is fresh enough for medicines.
- **Half-life.** A short half-life follows a season fast and forgets steady favourites; a long one is stable and slow.
- **Debounce delay.** Too short saves little; too long makes the pharmacist wait.
- **Server or phone.** A few thousand names fit on the phone; sending the index once avoids requests altogether on poor connections.

### 38.6 Common mistakes

- **Walking the subtree on every keystroke.** Fine for a hundred names, slow for a national list with brand names.
- **Counting for ever.** Suggestions lag the season.
- **Testing with different popularity in different data sets.** The lab's first version reshuffled which medicines were popular in each stream, so counts and lookups disagreed and the top five looked useless (6% coverage instead of 65%).
- **Hiding an exact match.** If the pharmacist typed a full name, show it, whatever its popularity.

### 38.7 The lab: three lookups, a season and a typist

**Goal.** Answer 2,000 prefix lookups three ways and count the work; run 60 days of lookups with a malaria season from day 50, with and without decay; and count the requests a typist sends with and without debouncing.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch38_medicine_autocomplete/autocomplete_lab.py` in the companion repository. The 3,000 names are made up from common drug-name syllables; popularity follows a Zipf curve with a fixed seed.

The top 5 are computed bottom-up once, then read in one step per letter:

```python
    def build_top_k(self):
        """Store the k most popular completions at every node, computed bottom-up."""
        def fill(node, word):
            cands = [(node.count, word)] if node.count else []
            for ch, child in node.children.items():
                cands += fill(child, word + ch)
            node.top = heapq.nlargest(self.k, cands)
            return node.top
        fill(self.root, "")

    def complete_from_cache(self, prefix):
        node = self._find(prefix)
        return [w for _, w in node.top] if node else []
```

**Steps.**

1. Run `python -m labs.ch38_medicine_autocomplete.autocomplete_lab`.
2. In Part A, compare the work per lookup, and check that all three methods agree.
3. Double the list: `--names 6000`. Which costs change?
4. In Part B, compare the season's medicines found in the top 5 with counts kept for ever and with a 7-day half-life; then try `--half-life 2`.
5. In Part C, count the requests sent while typing one name.

**Results to expect.**

| Run | Result |
| --- | --- |
| Part A | scan 3,000 names; walk 497 nodes; stored top 5: 3 nodes; same answer for 2,000 of 2,000 |
| `--names 6000` | scan 6,000; walk 959; stored top 5: 3 |
| Part B, counts kept for ever | season's medicines in the top 5: 46.4%; all lookups 57.1% |
| Part B, 7-day half-life | season's medicines 62.1%; all lookups 61.8% |
| `--half-life 2` | season's medicines 64.3%; all lookups 62.1% |
| Part C | 14 requests without debouncing, 13 at 100 ms, 2 at 300 ms |

The stored lists make lookups cost the same for any list size; decay lifts the season's medicines into view; a 300 ms debounce sends a seventh of the requests.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can explain why the stored top 5 costs 3 node visits.
- [ ] I can say what a shorter half-life gains and loses.
- [ ] I can say why 100 ms debouncing barely helps here.

### 38.8 Exercises and review questions

**Recall**

1. What is a trie, and what does finding a prefix cost?
2. How are the top completions kept at each node?
3. What does a half-life do to popularity counts?

**Extend the lab**

4. How often is the medicine wanted in the top 5 after 1, 2, 3, 4 and 5 letters?
5. How many nodes does the trie have, and how many entries do the stored top-5 lists hold?
6. Over 1,000 typed names, how many requests per name do debounce delays of 0, 100, 200, 300 and 500 ms send?

**Interview question**

7. "Design autocomplete for a national medicine list used by thousands of pharmacies on slow connections, with suggestions that follow the season."

### 38.9 Summary and further reading

- A trie finds a prefix in one step per letter; stored top-k lists make the whole lookup that cheap.
- Decay counts so suggestions follow what people look up now.
- Debounce on the client; consider shipping the index to the phone.

Further reading: Donald E. Knuth, *The Art of Computer Programming, Volume 3: Sorting and Searching*, second edition, Addison-Wesley, 1998, section 6.3 (digital searching and tries). Alex Xu, *System Design Interview: An Insider's Guide*, 2020, the chapter on search autocomplete.

## Chapter 39: A load balancer for a tax-filing portal on deadline day

*Needs: Chapters 11, 16 and 23. Time: about 1.5 hours to read, 1 hour for the lab.*

### 39.1 The problem

On the last day for filing returns, a revenue authority's portal gets more traffic in a few hours than in the rest of the month. Back-end servers will fail during that day: one crashes and restarts, another slows down as its disk fills. The load balancer in front decides whether taxpayers notice, and, for the request that files a return, whether a return is lost or filed twice.

Chapter 16 compared ways to choose a back end. This chapter builds a working balancer and asks what it must do when back ends fail: notice, avoid, retry, and not do harm by retrying.

### 39.2 Learning goals

By the end of this chapter you will be able to:

- build a balancer with health checks and retries over real HTTP;
- tell a refused connection from a timeout, and say which requests each lets you retry;
- use an idempotency key so a resent filing is saved once;
- explain why keeping connections alive matters, and the Nagle trap that can make it slower;
- choose a health-check interval.

### 39.3 Core ideas

**Health checks.** The balancer asks each back end a cheap question (GET /health) every few seconds and stops sending traffic to one that fails, until it answers again. Between checks, it can still send requests to a back end that has just died. A good check also counts a slow answer as a failure.

**Retries, and which are safe.** If the connection is refused, the back end never saw the request, so any request can go to another back end. If the request times out, the back end may have finished it: retrying a read is harmless, but retrying a filing can file it twice. Reads are idempotent; writes need an idempotency key, a unique id (here the return's id) that the store uses to recognise a repeat (Chapter 6).

**Telling the truth after a timeout.** Not retrying is not safe either: the balancer tells the taxpayer "failed" while the return was saved, and the taxpayer files again. With an idempotency key, the second attempt finds the first and answers "already received".

**Connections.** Opening a TCP connection per request costs a handshake and leaves sockets waiting to close. Balancers keep connections to back ends open and reuse them. On a kept-open connection, a reply sent in two small pieces can wait for the other side's delayed acknowledgement (Nagle's algorithm); servers that reuse connections turn it off with TCP\_NODELAY.

*Diagram: Skip dead back ends, retry what is safe, and file each return once (the filing portal on deadline day · one dead and one slow back end)*

The balancer works around B, which refuses connections, and C, which saves filings but answers too late; the ledger's return id keeps a resent filing from counting twice.

### 39.4 Worked example

Three back ends, round robin, 600 requests; back end B dies at request 200 and returns at request 400.

| Balancer | Failed requests | Why |
| --- | --- | --- |
| No checks, no retries | about 200 ÷ 3 = 66 | every third request goes to B while it is dead |
| Checks every 25 requests | up to 25 ÷ 3 ≈ 8 | B is used until the next check |
| Retry refused connections | 0 | the request moves to the next back end |

Retries hide the failure from users; health checks stop the balancer wasting attempts on it.

### 39.5 Trade-offs in practice

- **Check interval.** Frequent checks find failures sooner and add load; retries cover the gap.
- **Timeout length.** A short timeout gives up on a slow back end quickly, and turns more filings into "did it work?".
- **Retry budget.** Retrying everything during an overload multiplies the load (Chapter 11); cap retries.
- **Layer 4 or layer 7.** A TCP balancer is faster and sees less; an HTTP balancer can read paths, retry per request and add headers.

### 39.6 Common mistakes

- **Retrying writes after a timeout without an idempotency key.** Returns are filed twice.
- **Health checks that only test that the port is open.** A slow or broken back end still passes.
- **"Stopping" a test server without closing open connections.** The lab's first version did this: kept-alive connections went on being served, so a "dead" back end failed no requests.
- **Keep-alive with Nagle's algorithm on.** The lab measured 14.6 ms per request instead of 0.19 ms.

### 39.7 The lab: a dead back end, a slow one, and connections

**Goal.** Send 600 requests through a balancer to three real HTTP back ends while one dies and returns; file 60 returns while one back end answers too late; and count the TCP connections with and without keep-alive.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch39_tax_portal_lb/lb_lab.py` in the companion repository. The back ends and the balancer run on this machine. Health checks run every 25 requests instead of every few seconds, so that the counts do not depend on the machine's speed; only Part C's times do.

The balancer's retry decision:

```python
        for i in range(tries):
            port = candidates[(start + i) % len(candidates)]
            try:
                self._send(port, method, path, body, headers or {})
                return "ok"
            except ConnectionRefusedError:
                continue                       # nothing was sent: always safe to try another
            except (TimeoutError, OSError):
                self.timeouts += 1
                if method == "POST" and not self.retry_posts:
                    return "timeout"           # the filing may have been saved: do not resend blindly
                continue
        return "error"
```

**Steps.**

1. Run `python -m labs.ch39_tax_portal_lb.lb_lab`.
2. In Part A, compare the failed requests with and without health checks and retries.
3. Run a shorter day in which B never returns: `--requests 300`.
4. In Part B, compare what filers are told and what is saved, for the three ways of handling a timed-out filing.
5. In Part C, count the TCP connections opened with and without keep-alive.

**Results to expect.**

| Run | Result |
| --- | --- |
| Part A | failed: no checks or retries 66; checks only 8; retries only 0; both 0 |
| `--requests 300` | failed: 33; 8; 0; 0 |
| Part B, do not resend | 20 filers told it failed; 60 returns saved; 0 twice |
| Part B, resend | 0 told it failed; 60 saved; 20 saved twice |
| Part B, resend with idempotency key | 0 told it failed; 60 saved; 0 twice |
| Part C | 600 connections without keep-alive, 3 with; times vary by machine |

Retries handle a dead back end; only an idempotency key makes a slow one safe to retry for writes.

**Check your work.**

- [ ] My counts match the table.
- [ ] I can work out the 66 and the 8.
- [ ] I can say which exception means "safe to retry anything".
- [ ] I can explain why not resending still leads to duplicate returns in real life.

### 39.8 Exercises and review questions

**Recall**

1. What does a health check do, and what can happen between two checks?
2. Which failures allow any request to be retried, and which only some?
3. Why do balancers keep connections to back ends open?

**Extend the lab**

4. Without retries, run health checks every 5, 25 and 100 requests. How many requests fail, and how many checks are sent?
5. Make back end C slow for reads too. With retries, how many of 120 reads wait for a timeout with and without health checks?
6. Turn Nagle's algorithm back on at the back ends and time requests over kept-alive connections.

**Interview question**

7. "Design the load balancing for a tax-filing portal on deadline day. How do you keep filings from being lost or doubled when back ends fail?"

### 39.9 Summary and further reading

- Health checks avoid dead and slow back ends; retries cover the time between checks.
- Refused connections are always safe to retry; timeouts are safe only for idempotent requests or with an idempotency key.
- Keep connections alive, with TCP\_NODELAY.

Further reading: RFC 9110, *HTTP Semantics*, 2022, section 9.2.2 (idempotent methods). John Nagle, "Congestion Control in IP/TCP Internetworks", RFC 896, 1984.

## Chapter 40: A video-lesson delivery network for rural schools

*Needs: Chapters 14, 15 and 23. Time: about 1.5 hours to read, 1 hour for the lab.*

### 40.1 The problem

A ministry records lessons by its best teachers and streams them to 200 rural schools in 20 districts. The link from each district to the capital is slow and expensive; inside a district, a server at the district office can reach the schools quickly. Lessons are watched unevenly: this week's mathematics lesson by everyone, last term's history by a few. Teachers fix mistakes in lessons, so copies must be re-checked, and a new lesson released on Monday morning is opened by every school at 08:00.

The design is a small content delivery network: where to keep copies, how many layers of cache, and how to keep them fresh without making teachers wait.

### 40.2 Learning goals

By the end of this chapter you will be able to:

- arrange caches in tiers, and say what each tier saves;
- explain an origin shield and measure its effect on origin traffic;
- use stale-while-revalidate so re-checking does not make users wait;
- prevent a thundering herd on a new release with request coalescing;
- use conditional requests (ETags and 304 replies) to make re-checks cheap.

### 40.3 Core ideas

**Tiers.** An edge cache near the users answers the popular lessons. Its misses go up a tier. Without a shield, every edge goes straight to the origin, and twenty districts fetch the same lesson twenty times over the expensive link. A regional shield in front of the origin answers the misses the districts share, so the origin sees each popular lesson about once.

**Freshness.** A cached copy is fresh for a set time (Cache-Control max-age), then must be re-checked. Re-checking while the teacher waits puts the origin's latency in front of the class. With stale-while-revalidate, the edge serves the stale copy at once and re-checks in the background; the next viewer gets the fresh one.

**Cheap re-checks.** A re-check can ask "has this changed since the version I have?" (If-None-Match with the copy's ETag). If not, the origin answers 304 Not Modified in a few hundred bytes instead of sending the whole video.

**Thundering herd.** When a new lesson is released and every school opens it at once, every edge misses together. If each miss becomes an origin fetch, the origin gets as many requests as there are schools at the worst moment. Coalescing makes later requests wait for the fetch already in flight.

*Diagram: Edges answer half the views; the shield halves what is left for the origin (the lesson network · edges, a regional shield, the origin)*

Each tier answers what it can and sends the rest up; the shield is what keeps the capital's link quiet.

### 40.4 Worked example

A lesson is 300 MB. Suppose 20 districts each need this week's 30 popular lessons once a day for five days.

| Design | Lessons fetched from the origin | Data over the link to the capital |
| --- | --- | --- |
| Each edge fetches each lesson each day | 20 × 30 × 5 = 3,000 | 900 GB |
| Shield keeps each lesson; edges fetch from it | 30 × 5 = 150 (re-checks) | 45 GB, or almost none with 304 replies |
| Lessons pre-loaded to the shield at night | 30 | 9 GB, at night |

The shield turns twenty copies of every fetch into one, and conditional re-checks turn most of those into a few bytes.

### 40.5 Trade-offs in practice

- **Freshness against load.** Short freshness times spread corrections quickly and cause more re-checks.
- **Stale serving.** Stale-while-revalidate hides latency and may show a version one re-check old; set a limit on how stale.
- **Cache size.** Bigger edges answer more views; the origin only notices once edges hold more than the shield already covers.
- **Push or pull.** Pre-loading popular lessons at night uses idle links; pulling on demand needs no forecast.

### 40.6 Common mistakes

- **No shield.** Every district fetches the same popular lesson over the expensive link.
- **Re-checks that download the whole file.** Use ETags and 304 replies.
- **No coalescing.** A release turns into a burst of identical origin fetches.
- **One freshness time for everything.** Video segments never change; playlists and lesson lists do.

### 40.7 The lab: tiers, freshness and a Monday release

**Goal.** Serve a week of lesson views through district edges with and without a shield; re-check lessons hourly with and without stale-while-revalidate; and release a new lesson to every school at once.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch40_lesson_cdn/cdn_lab.py` in the companion repository. The simulation uses 2,000 lessons with Zipf popularity and a fixed seed; edges and the shield are LRU caches.

What an edge does with a fresh, stale or missing lesson:

```python
    for now, school, lesson in requests:
        edge = edges[school % DISTRICTS]
        state = edge.look(lesson, now)
        if state == "fresh":
            out["edge_hit"] += 1
            continue
        if state == "stale" and swr:
            out["served_stale"] += 1             # the teacher gets the stale copy at once
            fetch_from_above(lesson, now)        # refreshed in the background
            edge.put(lesson, now)
            continue
        out["waited"] += 1                       # the teacher waits for the fetch
        fetch_from_above(lesson, now)
        edge.put(lesson, now)
```

**Steps.**

1. Run `python -m labs.ch40_lesson_cdn.cdn_lab`.
2. In Part A, compare origin fetches with and without the shield.
3. Give the edges more room: `--edge-size 400`.
4. In Part B, compare the views on which teachers wait, with and without stale-while-revalidate; then re-check every six hours: `--ttl-hours 6`.
5. In Part C, count origin fetches for the Monday release with and without coalescing.

**Results to expect.**

| Run | Result |
| --- | --- |
| Part A | edges answer 50.4%; origin fetches 99,209 without the shield, 42,388 with it |
| `--edge-size 400` | edges answer 71.1%; origin 57,791 without, 35,275 with |
| Part B, hourly re-checks | teachers wait on 135,881 views; with stale-while-revalidate 99,209 (36,672 served stale); origin 65,358 either way |
| `--ttl-hours 6` | waits 104,233 against 99,209 (5,024 served stale); origin 44,261 |
| Part C | 77 origin fetches without coalescing, 1 with |

The shield cuts origin traffic by more than half, stale-while-revalidate removes every wait that is only a re-check, and coalescing turns a release into one fetch.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can say why the edges' hit ratio does not change when the shield is added.
- [ ] I can say which waits stale-while-revalidate removes and which it cannot.
- [ ] I can explain the 77 fetches in Part C.

### 40.8 Exercises and review questions

**Recall**

1. What does a shield do that edges cannot?
2. What is stale-while-revalidate, and what does a viewer see?
3. What is request coalescing, and when does it matter?

**Extend the lab**

4. Of the week's origin requests with hourly re-checks, how many re-check a stale copy? How much data crosses the link if each downloads the 300 MB lesson, and if each gets a 1 KB 304 reply?
5. With the shield, measure the edge hit ratio and origin fetches for edges of 50, 100, 200, 400 and 800 lessons.
6. Without coalescing, how many origin fetches does the release cause when a fetch takes 0.5, 2 and 5 seconds?

**Interview question**

7. "Design video delivery for rural schools over slow, expensive links to the capital, so that new lessons arrive on time and corrections spread."

### 40.9 Summary and further reading

- Edges answer the popular content; a shield answers what the edges share.
- Serve stale while re-checking; make re-checks conditional.
- Coalesce misses so a release costs one fetch.

Further reading: RFC 9111, *HTTP Caching*, 2022. RFC 5861, *HTTP Cache-Control Extensions for Stale Content*, 2010 (stale-while-revalidate).

## Chapter 41: A key-value store for SIM-card registrations

*Needs: Chapters 3, 7, 19 and 21. Time: about 2 hours to read, 1 hour for the lab.*

### 41.1 The problem

Every SIM card must be registered to a national ID before it works. Agents in shops and markets register cards all day; fraud checks and the regulator read registrations back, by phone number. Each record is small, and the only question ever asked is "what is the registration for this number?": a key-value store. It must keep working when a machine fails, and never lose a registration.

The design puts each record on three of six machines. The questions are how many of the three a write must reach and a read must ask, and how replicas that missed writes catch up.

### 41.2 Learning goals

By the end of this chapter you will be able to:

- place keys and replicas with a hash ring;
- choose W and R for N replicas, and say why R + W > N gives up-to-date reads;
- measure what each choice costs in failed operations when nodes fail;
- repair missed writes with hinted handoff and read repair;
- find differences between replicas with a Merkle tree.

### 41.3 Core ideas

**A ring.** Hash each node (several times, as virtual nodes) and each key onto a circle. A key's replicas are the first N distinct nodes clockwise from it. Adding a node moves only the keys next to it (Chapter 45).

**Quorums.** Each write goes to all N replicas and succeeds once W acknowledge; each read asks R replicas and takes the newest version. If R + W > N, any read set and any write set share at least one replica, so a read sees the latest successful write. Bigger W makes writes fail when nodes are down; bigger R does the same to reads (Chapters 3 and 7).

**Missed writes.** A replica that was down misses writes. Hinted handoff: another node accepts the write for it, with a note, and hands it over when the replica returns. Read repair: a read that finds an old version writes the newest one back. Anti-entropy: replicas compare their data in the background and copy what differs.

**Merkle trees.** Comparing every record between two replicas sends everything. A Merkle tree hashes records into leaves and each pair of hashes into a parent; two replicas compare roots, and open only the branches whose hashes differ, down to the few leaves where records differ.

*Diagram: A record lives on the next three nodes clockwise; quorums of two overlap (the registration store · a hash ring of six nodes, three replicas per record)*

A write to n2, n3 and n4 succeeds with two acknowledgements; a read asks two of them, and at least one has the write.

### 41.4 Worked example

With N = 3 and each node down 5% of the time, independently:

| Setting | Fails when | Chance per operation |
| --- | --- | --- |
| W = 1 | all 3 replicas are down | 0.05³ = 0.0125% |
| W = 2 | 2 or more are down | 3 × 0.05² × 0.95 + 0.05³ ≈ 0.73% |
| W = 3 | any one is down | 1 − 0.95³ ≈ 14.3% |

Of the lab's 10,000 or so writes, that predicts about 1, 73 and 1,430 failures; the lab measures 3, 80 and 1,443. W = 2, R = 2 costs under 1% of operations and gives up-to-date reads.

### 41.5 Trade-offs in practice

- **W and R.** Registrations must not fail: favour a low W. Fraud checks must see the latest record: then R must be high enough that R + W > N.
- **Sloppy quorums.** Counting a hint-holding stand-in towards W keeps writes available during outages, and weakens the overlap guarantee until hints are delivered.
- **Conflicts.** Two agents updating one number at once need versions and a rule (last writer wins, or keep both and decide later).
- **Tree size.** More Merkle leaves mean more hashes to keep and fewer records to send when they differ.

### 41.6 Common mistakes

- **R + W ≤ N, expecting fresh reads.** Reads can miss the latest write.
- **Replicas on the same rack.** One power failure takes all three.
- **No anti-entropy.** Hints are lost if the stand-in fails; something must repair what is left.
- **Last writer wins with unsynchronised clocks.** A machine with a fast clock wins every conflict.

### 41.7 The lab: quorums, an outage and two replicas

**Goal.** Run 20,000 registrations and lookups while nodes fail at random, with five W and R settings; take one node down for a third of the day with and without hinted handoff; and find the 37 records on which two replicas of 50,000 disagree.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch41_sim_kv_store/kv_lab.py` in the companion repository. The store is simulated in one process with a fixed seed; the ring uses 32 virtual nodes per machine.

A read asks R replicas that are up and keeps the newest version:

```python
            asked = rng.sample(up, r)
            seen = max((stores[node].get(key, -1) for node in asked), default=-1)
            if seen < latest.get(key, -1):
                out["stale_reads"] += 1
            if read_repair and seen >= 0:
                for node in asked:
                    stores[node][key] = seen
```

**Steps.**

1. Run `python -m labs.ch41_sim_kv_store.kv_lab`.
2. In Part A, compare failed writes, failed reads and stale reads for each W and R.
3. Make nodes fail more often: `--p-down 0.2`.
4. In Part B, count the records n3 has out of date when it returns, with and without hinted handoff.
5. In Part C, compare the work of finding the differing records; then try a smaller tree: `--leaves 64`.

**Results to expect.**

| Run | Result |
| --- | --- |
| Part A, W=1 R=1 | 3 writes failed; 422 stale reads |
| Part A, W=2 R=1 | 80 writes failed; 390 stale reads |
| Part A, W=2 R=2 | 81 writes and 67 reads failed; 0 stale |
| Part A, W=3 R=1 / W=1 R=3 | 1,443 writes failed / 1,421 reads failed; 0 stale |
| `--p-down 0.2` | W=1 R=1: 1,618 stale; W=2 R=2: 988 writes and 1,102 reads failed, 0 stale |
| Part B | n3 holds 12,285 records; 4,018 out of date without hinted handoff, 0 with it |
| Part C | all 50,000 records compared; or 379 hashes and 3,574 records with 1,024 leaves, finding all 37 |
| `--leaves 64` | 113 hashes, 45,304 records |

R + W > N removes stale reads, at a price in failed operations that grows as nodes fail more often.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can say which settings give fresh reads, and why.
- [ ] I can predict W=3's failures from the chance a node is down.
- [ ] I can explain how a Merkle tree narrows 50,000 records to a few thousand.

### 41.8 Exercises and review questions

**Recall**

1. How does a hash ring choose a key's replicas?
2. Why does R + W > N give up-to-date reads?
3. What do hinted handoff, read repair and anti-entropy each fix?

**Extend the lab**

4. With N = 5 and nodes down 20% of the time, compare W/R of 3/3, 4/2, 2/4, 5/1 and 2/2.
5. With W = 1 and R = 2, count stale reads with and without read repair.
6. Compare Merkle trees of 64, 256, 1,024, 4,096 and 16,384 leaves: hashes compared and records exchanged.

**Interview question**

7. "Design a store for SIM-card registrations keyed by phone number that keeps working when machines fail and never shows a fraud check an old registration."

### 41.9 Summary and further reading

- Hash rings place keys and replicas; virtual nodes even out the load.
- R + W > N gives fresh reads; W and R decide what fails during outages.
- Hinted handoff, read repair and Merkle-tree anti-entropy bring replicas back together.

Further reading: Giuseppe DeCandia et al., "Dynamo: Amazon's Highly Available Key-value Store", SOSP, 2007. Ralph C. Merkle, "A Digital Signature Based on a Conventional Encryption Function", CRYPTO, 1987.

## Chapter 42: A cache for national exam results on results day

*Needs: Chapters 14 and 15. Time: about 1.5 hours to read, 1 hour for the lab.*

### 42.1 The problem

At 10:00 the examinations board publishes results for 600,000 candidates. Within minutes, candidates, parents, schools and newspapers ask for individual results, school lists and the national summary. A cache in front of the results database takes most of the load; but on results day caches fail in three particular ways, each of which sends a flood to the database at the worst moment.

### 42.2 Learning goals

By the end of this chapter you will be able to:

- recognise a cache stampede and stop it with single-flight rebuilds and early refresh;
- recognise cache penetration and stop it with negative caching and a Bloom filter;
- recognise a cache avalanche and stop it with jittered lifetimes;
- size a Bloom filter for a false-positive rate;
- say when each fix helps and when it does not.

### 42.3 Core ideas

**Stampede.** A hot page (the national summary) expires. In the two seconds it takes to rebuild, a thousand requests miss, and each starts its own rebuild. One rebuild at a time (a lock, or single flight) keeps the database to one query; the others wait. Better: refresh before expiry. XFetch lets each request, while the page is still fresh, start a background rebuild with a chance that rises as expiry nears, so the page is replaced before anyone misses.

**Penetration.** Lookups for candidate numbers that do not exist (typing mistakes, scrapers trying numbers) never find anything in the cache, so every one reaches the database. Caching "not found" for a short time helps when the same wrong numbers repeat. A Bloom filter of every real number answers "certainly not" for almost all wrong ones without touching the database; it can say "maybe" for a few wrong numbers, never "no" for a real one.

**Avalanche.** Pages cached in the same minute with the same lifetime all expire in the same minute an hour later. Adding a random extra lifetime (jitter) spreads the expiries; so does warming the cache gradually.

*Diagram: Three ways a results-day cache fails, and the fix for each (stampede, penetration and avalanche · problem, fix and the lab's numbers)*

Each failure sends a flood to the database at the busiest time; each fix is small and cheap.

### 42.4 Worked example

Sizing a Bloom filter for 600,000 real candidate numbers with a 1% false-positive rate:

| Quantity | Formula | Value |
| --- | --- | --- |
| Bits | m = −n ln p / (ln 2)² | 600,000 × 4.61 / 0.48 ≈ 5.75 million bits, about 702 KB |
| Hash functions | k = (m / n) ln 2 | 9.6 × 0.69 ≈ 7 |
| Wrong lookups still reaching the database | p of them | 1 in 100 |

Under a megabyte of memory turns 40,000 wasted database queries into a few hundred.

### 42.5 Trade-offs in practice

- **Waiting or stale.** One rebuild at a time protects the database but makes requests wait; early refresh avoids the wait at the cost of a few extra rebuilds.
- **Negative caching.** Helps with repeated wrong keys; must expire quickly, in case the key is created.
- **Bloom filters.** Cannot delete entries (a counting filter can) and must be rebuilt when the set of real keys changes.
- **Jitter.** Spreads expiries; some pages are refreshed sooner than needed.

### 42.6 Common mistakes

- **The same lifetime for everything cached at once.**
- **Letting every miss rebuild a hot page.**
- **Trusting negative caching against scrapers.** Random wrong numbers rarely repeat; the lab's negative cache saved 90 queries out of 40,719.
- **Warming nothing before a known peak.** Results day is in the calendar.

### 42.7 The lab: three results-day failures

**Goal.** Serve the summary page at 500 requests a second with no protection, one rebuild at a time, and early refresh; serve 200,000 lookups of which 20% are for numbers that do not exist; and expire 60,000 pages cached in the same minute, with and without jitter.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch42_results_cache/results_cache_lab.py` in the companion repository. Each part is a simulation with a fixed seed.

What a request does to the summary page, for each mode:

```python
    for i in range(rps * seconds):
        now = i / rps
        if done_at is not None and now >= done_at:
            expires, done_at = done_at + ttl, None        # the rebuilt copy goes into the cache
        if now < expires:
            if mode == "early" and done_at is None and now + beta * rebuild_s * -math.log(1 - rng.random()) >= expires:
                rebuilds += 1                             # refresh in the background; nobody waits
                done_at = now + rebuild_s
            continue
        waited += 1
        if mode == "none":
            rebuilds += 1                                 # every miss goes to the database
            if done_at is None:
                done_at = now + rebuild_s
        elif done_at is None:
            rebuilds += 1                                 # the first miss rebuilds; later ones wait for it
            done_at = now + rebuild_s
```

**Steps.**

1. Run `python -m labs.ch42_results_cache.results_cache_lab`.
2. In Part A, compare database rebuilds and waiting requests for the three modes.
3. Quadruple the traffic: `--rps 2000`.
4. In Part B, compare database queries for the three ways of handling missing numbers; then make half the lookups wrong: `--invalid 0.5`.
5. In Part C, compare the busiest second with and without jitter; then try less jitter: `--jitter-min 2`.

**Results to expect.**

| Run | Result |
| --- | --- |
| Part A | no protection 4,000 rebuilds, 4,000 waited; one at a time 4 rebuilds, 4,000 waited; early refresh 7 rebuilds, 1,000 waited |
| `--rps 2000` | 16,000; 4 (16,000 waited); 9 (4,000 waited) |
| Part B | 40,719 database queries; with "not found" cached 40,629; with a Bloom filter 805 |
| `--invalid 0.5` | 100,598; 100,064; 1,280 |
| Part C | busiest second 1,074 rebuilds without jitter; 138 with up to 10 minutes |
| `--jitter-min 2` | busiest second 548 |

The 1,000 waits left under early refresh are the very first build, before anything was cached; pre-warming removes them too.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can explain why one rebuild at a time still leaves 4,000 waits.
- [ ] I can say why negative caching barely helps here.
- [ ] I can size a Bloom filter by hand.

### 42.8 Exercises and review questions

**Recall**

1. What is a cache stampede, and what are two ways to stop it?
2. What is cache penetration, and how does a Bloom filter stop it?
3. What is a cache avalanche, and how does jitter help?

**Extend the lab**

4. Draw wrong numbers from 5,000 common mistakes, so that they repeat. Compare the three ways of handling missing numbers.
5. Build Bloom filters at 10%, 1% and 0.1% false-positive rates. How much memory does each take, and how many queries still reach the database?
6. Run early refresh with beta 0.5, 1, 2 and 4. How many rebuilds, and how many waits?

**Interview question**

7. "Design the caching for national exam results so that the database survives 10:00 on results day."

### 42.9 Summary and further reading

- Stampede: one rebuild at a time, and refresh before expiry.
- Penetration: a Bloom filter of real keys, and short-lived negative caching.
- Avalanche: jittered lifetimes and gradual warming.

Further reading: Andrea Vattani, Flavio Chierichetti and Keegan Lowenstein, "Optimal Probabilistic Cache Stampede Prevention", PVLDB 8(8), 2015 (XFetch). Burton H. Bloom, "Space/Time Trade-offs in Hash Coding with Allowable Errors", Communications of the ACM 13(7), 1970.

## Chapter 43: Login for a mobile-banking app

*Needs: Chapters 5 and 6. Time: about 1.5 hours to read, 1 hour for the lab.*

### 43.1 The problem

A bank's app lets customers check balances, pay school fees and send money. They sign in with their phone number and a 4-digit PIN, on phones that are shared, lost and sometimes infected. The bank must make a stolen database, a stolen phone, a stolen token and a guessed PIN each worth as little as possible to a thief, without making the app tiresome to use.

This chapter designs the sign-in: how PINs are stored, what the app holds after signing in, how sessions are renewed and ended, and when to ask for more proof.

### 43.2 Learning goals

By the end of this chapter you will be able to:

- store PINs and passwords with a salted, slow hash, and say what that does and does not protect;
- show why attempt limits matter more than hashing for short PINs;
- issue and check signed tokens, and reject forged ones;
- rotate refresh tokens with reuse detection, and say what it does not cover;
- implement time-based one-time codes and check them against the published test values.

### 43.3 Core ideas

**Storing PINs.** Never store the PIN. Store a hash made with a salt (random bytes, different for each customer) and a deliberately slow function (scrypt, bcrypt or Argon2). The salt stops one guess from testing every customer at once; the slowness makes each guess expensive. But a 4-digit PIN has only 10,000 values: whoever holds the hashes can try them all. Short PINs are protected by the server: a small number of attempts before the account locks, refusing the most common PINs, and binding the account to the device.

**Tokens.** After sign-in the server issues an access token: a small document of claims (who, until when) with a signature made with a key only the server holds. Any server can check it without a database lookup. The server must choose the algorithm itself (never trust the token's "alg" field) and check expiry. Access tokens live minutes, so a stolen one is soon useless.

**Refresh tokens.** A longer-lived refresh token gets new access tokens. With rotation, each refresh returns a new refresh token and retires the old one; if a retired token is ever presented again, two parties hold copies, and the bank revokes every token descended from it.

**One-time codes.** For large transfers and new payees, ask for a code from an authenticator app: HMAC of a shared secret and the current 30-second step, cut to 6 digits (TOTP, RFC 6238). Accept a step either side for clock drift, and limit attempts.

*Diagram: Each layer limits what a stolen PIN, token or phone is worth (signing in to the banking app · PIN, tokens, refresh and one-time codes)*

No single layer is enough; each one limits what a thief gains from defeating another.

### 43.4 Worked example

What a stolen PIN database is worth:

| Storage | Work to recover one customer's PIN | For 10,000 customers |
| --- | --- | --- |
| Plain SHA-256, no salt | one table of 10,000 hashes covers everyone | under a second |
| SHA-256 with salt | 10,000 hashes of about 1 µs | about 100 seconds |
| scrypt, N = 16,384, with salt | 10,000 hashes of about 35 ms | about 6 minutes each, 40 days in all |

Slow hashing turns seconds into weeks, which matters for passwords; for 4-digit PINs it only buys time, which is why the attempt limit, enforced by the server, is the real protection.

### 43.5 Trade-offs in practice

- **Hash cost.** Slower hashes protect stolen data and cost the bank CPU at every sign-in.
- **Lock-outs.** Few attempts stop guessing and let an attacker lock customers out on purpose; unlock through a second channel.
- **Token lifetimes.** Short access tokens limit a theft and cost refreshes; long refresh tokens are convenient and widen the window when rotation cannot help.
- **Stateless tokens.** Signed tokens need no lookup but cannot be revoked before they expire; keep them short, or keep a revocation list.

### 43.6 Common mistakes

- **Unsalted or fast hashes.** One table cracks everyone.
- **Trusting the token header's algorithm.** "alg: none" tokens have been accepted by real libraries.
- **Refresh tokens that never rotate.** A copy works for a month.
- **Thinking rotation ends every theft.** If the customer stops using the app, nobody reuses the token, and nothing is detected; customers need "sign out everywhere".

### 43.7 The lab: four layers of sign-in

**Goal.** Compare unsalted, salted fast and slow PIN hashes and attempt limits for 10,000 customers; sign and check access tokens, including forged ones; follow a stolen refresh token with and without rotation; and check one-time codes against RFC 6238.

**Setup.** Python 3.11 or later, standard library only (hashlib.scrypt, hmac). The full file is `labs/ch43_bank_login/login_lab.py` in the companion repository. Hash timings in Part A vary by machine; everything else is deterministic.

Checking a token: the server fixes the algorithm, compares signatures in constant time, and checks expiry:

```python
def verify(token, key, now):
    """Returns the claims, or raises ValueError with the reason."""
    try:
        head, body, mac = token.split(".")
    except ValueError:
        raise ValueError("malformed")
    if json.loads(unb64(head)).get("alg") != "HS256":
        raise ValueError("algorithm not allowed")      # never trust the token to choose
    good = hmac.new(key, f"{head}.{body}".encode(), hashlib.sha256).digest()
    if not hmac.compare_digest(good, unb64(mac)):
        raise ValueError("bad signature")
    claims = json.loads(unb64(body))
    if now >= claims["exp"]:
        raise ValueError("expired")
    return claims
```

A one-time code is an HMAC of the time step, cut to digits:

```python
def hotp(secret, counter, digits=6):
    mac = hmac.new(secret, struct.pack(">Q", counter), hashlib.sha1).digest()
    offset = mac[-1] & 0x0F
    code = (int.from_bytes(mac[offset:offset + 4], "big") & 0x7FFFFFFF) % 10 ** digits
    return f"{code:0{digits}d}"


def totp(secret, unix_time, step=30, digits=6):
    return hotp(secret, int(unix_time // step), digits)
```

**Steps.**

1. Run `python -m labs.ch43_bank_login.login_lab`.
2. In Part A, compare the shared hashes and the guessing times; try a cheaper scrypt: `--scrypt-n 1024`.
3. Compare the online attack with 3 attempts.
4. In Part B, see which tokens are accepted and why the others are rejected.
5. In Part C, compare how long the thief keeps access with and without rotation.
6. In Part D, check the test values; then accept no clock drift: `--window 0`.

**Results to expect.**

| Run | Result |
| --- | --- |
| Part A, unsalted | 280 customers share the most common hash ('0000') |
| Part A, guessing (times vary) | SHA-256 about 1 µs a guess; scrypt N = 16,384 about 35 ms, about 6 min per customer, about 40 days for all |
| Part A, online, 3 attempts | 0.03% by random guessing; 8.1% trying the three most common PINs |
| Part B | issued token accepted; changed payload, "alg: none" and expired tokens rejected |
| Part C | no rotation: 42,600 minutes; rotation with reuse detection: 15 minutes |
| Part D | 6 of 6 RFC 6238 values; drift 20 s and 45 s accepted, 100 s rejected |
| `--window 0` | only the 20 s drift accepted |

The hash protects a stolen database for days, not for ever; the attempt limit, short tokens and rotation are what limit a thief day to day.

**Check your work.**

- [ ] My counts match the table, and my times are of the same order.
- [ ] I can say why a salt helps even though it is stored next to the hash.
- [ ] I can explain each rejected token.
- [ ] I can say when rotation does not detect a stolen token.

### 43.8 Exercises and review questions

**Recall**

1. How should PINs be stored, and what protects a 4-digit PIN when the hashes are stolen?
2. What does a signed access token contain, and what must the server check?
3. How does refresh-token rotation detect theft?

**Extend the lab**

4. With 3, 5 and 10 attempts before lock-out, what share of accounts do the most common PINs open? And if the 20 most common PINs are refused at sign-up?
5. How long does the thief keep access if the customer refreshes every 5, 15 or 60 minutes, or stops using the app?
6. What is the chance of guessing a 6-digit code in a day with 5 or 100 guesses per 30 seconds, if three codes are accepted?

**Interview question**

7. "Design sign-in for a mobile-banking app used on shared and often-lost phones. How do you limit what a thief gains from a stolen database, phone, token or guessed PIN?"

### 43.9 Summary and further reading

- Salt and slow-hash every PIN and password; protect short PINs with attempt limits and device binding.
- Short, signed access tokens; the server fixes the algorithm and checks expiry.
- Rotate refresh tokens with reuse detection, and let customers revoke every session.
- One-time codes for risky actions, with a narrow window and attempt limits.

Further reading: RFC 6238, *TOTP: Time-Based One-Time Password Algorithm*, 2011. RFC 7519, *JSON Web Token (JWT)*, 2015. OWASP, *Password Storage Cheat Sheet* (cheatsheetseries.owasp.org).

## Chapter 44: Tricky patterns in a mobile-money agent network

*Needs: Chapters 11, 26 and 27. Time: about 2 hours to read, 1 hour for the lab.*

### 44.1 The problem

Thousands of agents in shops take cash in and pay cash out for customers' mobile wallets. Each transaction is recorded in the ledger and announced to other systems: SMS receipts, agents' commissions, fraud checks. A settlement worker squares agents' accounts every half-minute. Notifications queue for an SMS gateway; balance lookups go to replicas.

Four things go wrong in such a network that ordinary designs miss: a crash between two writes, a worker that does not know it has lost its job, a queue that grows without limit, and the rare request that is a hundred times slower than the rest. Each has a known pattern.

### 44.2 Learning goals

By the end of this chapter you will be able to:

- explain the dual-write problem and solve it with a transactional outbox;
- explain why leases are not enough and add fencing tokens;
- bound a queue and push back on producers;
- cut tail latency with hedged requests, and choose when to hedge;
- say which patterns need idempotent consumers.

### 44.3 Core ideas

**Outbox.** Saving a transaction and then publishing a message are two writes to two systems; a crash between them loses the message. Write the message into an outbox table in the same database transaction as the ledger row. A relay reads the outbox and publishes, marking rows as sent. The relay can crash after publishing and before marking, so messages arrive at least once: consumers must ignore repeats.

**Fencing tokens.** A lease says "you may settle until 10:02:00". A worker can check its lease, pause (a long garbage collection, a slow disk), and resume after the lease has passed to someone else, still believing it holds it. Each lease grant carries a number that only goes up; the store remembers the highest number it has seen and refuses writes with a lower one.

**Back-pressure.** If work arrives faster than it is done, an unbounded queue grows without limit, and so does the wait. A bounded queue refuses work when full, telling the producer to slow down or retry later. Waits stay bounded, and the overload becomes visible where it can be handled.

**Hedged requests.** Most balance lookups take 10 ms; a few stall for hundreds of milliseconds. Sending the same read to a second replica if the first has not answered after about the 95th-percentile time, and taking the first reply, cuts the slow tail for a few percent more load. Only for reads, or requests that are safe to do twice.

*Diagram: Four failures in a money network, and the pattern that handles each (four patterns · the failure, the pattern and the lab's result)*

Each pattern turns an occasional, silent failure into something bounded and visible.

### 44.4 Worked example

If 2% of lookups stall and the rest take about 10 ms, the chance that a hedged request is slow is the chance that both copies stall:

| Requests | Chance of a stall | p99 |
| --- | --- | --- |
| One | 2% | a stalled request: hundreds of ms |
| Hedged after 30 ms | 2% × 2% = 0.04% | about 30 ms + a normal reply ≈ 40 ms |
| Extra load | the 2% that pass 30 ms send a second request | about 2% |

The lab measures p99 falling from 509 ms to 39 ms for 2.1% more requests.

### 44.5 Trade-offs in practice

- **At least once.** The outbox never loses a message and sometimes sends one twice; consumers must deduplicate.
- **Lease length.** Longer leases survive longer pauses and delay takeover after a real crash; fencing makes the length a question of speed, not safety.
- **Refusing work.** Back-pressure moves the problem to the producer, which must be able to wait or retry.
- **Hedging.** Too early doubles the load; never hedge writes that are not idempotent.

### 44.6 Common mistakes

- **Publishing from inside the database transaction.** The message goes out, then the transaction rolls back.
- **Trusting a lease check made before a pause.**
- **Unbounded queues as a buffer for overload.** They turn overload into delay and memory exhaustion.
- **Hedging everything at the median.** The load doubles and the stalls get worse.

### 44.7 The lab: four patterns

**Goal.** Record 10,000 cash-ins with and without an outbox while the process crashes; let a paused settlement worker lose its lease, with and without fencing; queue notifications faster than they are sent, with and without a bound; and hedge balance lookups.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch44_agent_patterns/patterns_lab.py` in the companion repository. Each part is a small simulation with a fixed seed.

The outbox and its relay:

```python
        if outbox:
            # one database transaction: the ledger row and the outbox row together
            if rng.random() < crash:
                continue                          # crashed before commit: neither exists; the agent retries
            ledger.add(tx)
            outbox_rows.append(tx)
```

```python
    if outbox:
        # a relay reads the outbox and publishes; it may crash after publishing
        # and before marking the row sent, so it publishes that row again
        sent = 0
        while sent < len(outbox_rows):
            published.append(outbox_rows[sent])
            if rng.random() < crash:
                continue                          # crashed before marking: the row is sent again
            sent += 1
```

**Steps.**

1. Run `python -m labs.ch44_agent_patterns.patterns_lab`.
2. In Part A, compare the cash-ins never announced and announced twice; then crash more often: `--crash 0.05`.
3. In Part B, compare the periods settled by both workers, with and without fencing.
4. In Part C, compare the queue and the longest wait with and without a bound; try `--bound 5000`.
5. In Part D, compare the latency percentiles and the extra load; try hedging earlier: `--hedge-ms 15`.

**Results to expect.**

| Run | Result |
| --- | --- |
| Part A | write then publish: 109 never announced; outbox: 0 never announced, 107 twice |
| `--crash 0.05` | 448 never announced; outbox 0, 471 twice |
| Part B | lease only: 8 batches, 1 period settled twice; fencing: 7 batches, 0 |
| Part C | unbounded: 12,000 queued, longest wait 13 s; bounded at 1,000: 12,000 refused, wait at most 1 s |
| `--bound 5000` | 4,000 queued, 8,000 refused, wait at most 5 s |
| Part D | one request: p99 509.2 ms, p99.9 770.4 ms; hedge after 30 ms: 39.2 and 46.0 ms, 2.1% extra |
| `--hedge-ms 15` | p99 24.1 ms, 6.6% extra |

The outbox trades lost messages for duplicates, which an idempotent consumer absorbs.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can say where the 107 duplicates come from.
- [ ] I can trace worker A's late write and why the store refuses it.
- [ ] I can predict the hedged p99 from the stall rate.

### 44.8 Exercises and review questions

**Recall**

1. What is the dual-write problem, and how does an outbox solve it?
2. Why is a lease not enough, and what does a fencing token add?
3. What do back-pressure and hedging each do to latency?

**Extend the lab**

4. Add a consumer that keeps the ids it has handled. How many receipts are sent twice at crash rates of 1% and 5%, with and without it?
5. Make worker A's pause 10, 25, 40 and 60 seconds. When is a period settled twice?
6. Hedge after 10, 20, 30, 50 and 100 ms. Compare p99 and extra load.

**Interview question**

7. "Design the transaction pipeline for a mobile-money agent network so that no transaction is lost or applied twice, settlement never runs twice, and overload is handled gracefully."

### 44.9 Summary and further reading

- Outbox: one transaction for the data and the message; consumers deduplicate.
- Fencing tokens: the store, not the worker, decides whose lease is current.
- Back-pressure: bound queues and push back.
- Hedging: a second read after the 95th percentile; reads only.

Further reading: Chris Richardson, *Microservices Patterns*, Manning, 2018, on the transactional outbox. Martin Kleppmann, "How to do distributed locking", 2016 (fencing tokens). Jeffrey Dean and Luiz André Barroso, "The Tail at Scale", Communications of the ACM 56(2), 2013 (hedged requests).

## Chapter 45: Consistent hashing for prepaid-electricity token servers

*Needs: Chapters 15, 21 and 41. Time: about 1.5 hours to read, 1 hour for the lab.*

### 45.1 The problem

Customers top up prepaid electricity meters by mobile money and receive a 20-digit token to type into the meter. Each meter's state (credit, tariff band, the last token number issued) lives on one of eight token servers; each purchase must go to the server that holds its meter. The utility will add servers as customers grow, and servers will fail, and in both cases as few meters as possible should change server, because each move means copying state and risking a duplicate token.

### 45.2 Learning goals

By the end of this chapter you will be able to:

- show why hash mod N moves most keys when N changes;
- place keys and servers on a consistent-hash ring;
- even out load with virtual nodes, and weight servers by capacity;
- bound any server's load and say what that costs;
- describe what happens to a failed server's keys.

### 45.3 Core ideas

**Mod N.** Taking a key's hash modulo the number of servers spreads keys evenly, but when N changes from 8 to 9, a key keeps its server only if its hash gives the same remainder for both: about one key in nine. Nearly everything moves.

**A ring.** Hash servers and keys onto the same circle; a key belongs to the first server clockwise from it. A new server takes over only the arc between itself and the server before it; a removed server's arc passes to the next one. Only about 1/N of the keys move (Chapter 41 used the same ring for replicas).

**Virtual nodes.** With one point per server, arcs differ wildly in length, and one server can own twice its share. Placing each server at many points gives each many small arcs, which average out. A failed server's arcs are then scattered, so its keys spread over all the survivors instead of landing on one neighbour. A server twice as big gets twice as many points.

**Bounded loads.** Even a good ring can leave one server busy, from uneven arcs or busy keys. With bounded loads, no server takes more than c times the average; a key whose owner is full goes clockwise to the next server with room. A small c evens the load and moves more requests off their home server.

*Diagram: Adding a ninth server: mod N moves almost everything, a ring moves one arc (adding a server · mod N against a ring)*

On the left every remainder changes; on the right the new server takes one arc, and the rest of the ring is untouched.

### 45.4 Worked example

With 100,000 meters on 8 servers, adding a ninth:

| Scheme | Meters that move | Why |
| --- | --- | --- |
| Hash mod N | about 8/9 ≈ 88.9% | a key stays only if hash mod 8 = hash mod 9 |
| Ring, ideal | 1/9 ≈ 11.1% | the new server's fair share, taken from the others |
| Ring, 100 virtual nodes | 10.3% (measured) | close to the ideal; the new server's arcs are a little short |

At 2 KB of state per meter, mod N copies 178 MB; the ring copies about 21 MB.

### 45.5 Trade-offs in practice

- **Points against evenness.** More virtual nodes even the load and make the ring larger for every client to hold and update.
- **Bounded loads.** Even load, but some requests go to a server that does not hold the meter's state and must fetch it.
- **Ring changes.** Clients must agree on the ring; push changes from one place, versioned.
- **Other schemes.** Rendezvous (highest random weight) hashing and jump consistent hashing need no ring at all, with other trade-offs.

### 45.6 Common mistakes

- **Hash mod N for state that is expensive to move.**
- **One point per server.** Uneven, and a failure doubles one neighbour's load.
- **Forgetting capacity.** Equal shares for unequal servers.
- **Moving keys before their state is copied.** A new server answers before it has the meter's last token number.

### 45.7 The lab: adding, evening out, weighting and bounding

**Goal.** Add a ninth server under mod N and under a ring; measure evenness with 1 to 1,000 virtual nodes; weight two servers double; and cap the busiest server with bounded loads.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch45_token_hashing/hashing_lab.py` in the companion repository. Meter numbers are hashed with MD5; purchases are random with a fixed seed.

The ring and the lookup:

```python
class Ring:
    def __init__(self, weights, vnodes=100):
        """weights: server name -> relative capacity; a server gets vnodes x weight points."""
        self.points = sorted((h(f"{s}#{i}"), s) for s, w in weights.items() for i in range(int(vnodes * w)))
        self.hashes = [p for p, _ in self.points]

    def owner(self, key):
        i = bisect.bisect(self.hashes, h(key)) % len(self.points)
        return self.points[i][1]
```

**Steps.**

1. Run `python -m labs.ch45_token_hashing.hashing_lab`.
2. In Part A, compare the meters that move; try fewer virtual nodes: `--vnodes 10`.
3. In Part B, compare the busiest server's share as virtual nodes increase.
4. In Part C, check that the double-capacity servers get about twice as many meters.
5. In Part D, compare the busiest server with and without bounded loads; try a tighter bound: `--bound 1.1`.

**Results to expect.**

| Run | Result |
| --- | --- |
| Part A | mod N: 88.9% move; ring with 100 virtual nodes: 10.3% |
| `--vnodes 10` | ring: 13.0% move |
| Part B | busiest server 2.15, 1.47, 1.09, 1.04 × its share with 1, 10, 100, 1,000 virtual nodes |
| Part C | s0 18,146 and s1 20,121 meters; others 9,181 to 10,892; worst 1.09 × weighted share |
| Part D | owner only: busiest 1.46 × average; bounded at 1.25: 1.25 ×, 2.6% of requests elsewhere |
| `--bound 1.1` | 1.10 ×, 5.3% elsewhere |

The ring makes growth cheap; virtual nodes make it even; bounded loads clip what is left.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can work out why mod N moves about 8/9 of keys.
- [ ] I can explain why more virtual nodes even out the load.
- [ ] I can say what a request sent to a non-owner costs.

### 45.8 Exercises and review questions

**Recall**

1. Why does mod N move most keys when N changes, and how does a ring avoid it?
2. What do virtual nodes do for evenness and for failures?
3. What is consistent hashing with bounded loads?

**Extend the lab**

4. Remove server s3 from a ring with 1 and with 100 virtual nodes. How many servers receive its meters, and how loaded is the busiest afterwards?
5. Compare 10, 50, 100, 200 and 500 virtual nodes: points on the ring and the busiest server's share.
6. On the small ring, try bounds c of 1.05, 1.1, 1.25, 1.5 and 2. How busy is the busiest server, and how many requests go elsewhere?

**Interview question**

7. "Design how prepaid-meter records are spread over token servers so that servers can be added and can fail without reissuing or losing tokens."

### 45.9 Summary and further reading

- Mod N moves almost every key; a ring moves about 1/N.
- Virtual nodes even the load and spread a failed server's keys; weights are more points.
- Bounded loads cap the busiest server at the cost of some requests leaving home.

Further reading: David Karger et al., "Consistent Hashing and Random Trees", STOC, 1997. Vahab Mirrokni, Mikkel Thorup and Morteza Zadimoghaddam, "Consistent Hashing with Bounded Loads", SODA, 2018.

## Chapter 46: A receipt-number generator for tax e-receipts

*Needs: Chapters 4 and 37. Time: about 1.5 hours to read, 1 hour for the lab.*

### 46.1 The problem

Registered businesses issue electronic receipts that the tax authority can verify. Every receipt needs a number that no other receipt anywhere has, issued by thousands of tills at once, including tills that are offline for hours. Asking a central server for each number would make every sale wait on the network and stop sales when the network is down.

The design makes numbers locally, on each till, from parts that guarantee uniqueness: when, where, and which one in that moment.

### 46.2 Learning goals

By the end of this chapter you will be able to:

- pack time, machine and sequence into a 64-bit ID, and work out what each field allows;
- make the generator safe for several threads;
- handle a clock that steps backwards;
- say how well such IDs sort by time across machines with different clocks;
- say when a regulator's rules need something else (gapless numbering).

### 46.3 Core ideas

**Three parts.** Milliseconds since a chosen epoch (41 bits), the machine's number (10 bits) and a sequence within the millisecond (12 bits) fit in a signed 64-bit integer. Two IDs can only be equal if the same machine issued both in the same millisecond with the same sequence, which the generator prevents. Because time comes first, IDs sort roughly by when they were issued.

**Unique machine numbers.** The guarantee holds only if no two machines share a number. Numbers must be handed out by one authority (leased at start-up, or tied to the till's registration), never typed by hand.

**Threads.** Reading the sequence and storing the next value must happen as one step; otherwise two threads take the same number. A lock around the generator does it.

**Clocks.** Time synchronisation sometimes sets a clock back. A generator that does not notice reuses milliseconds it has already used, and the sequence restarts at zero: duplicates. It must wait until the clock passes the last millisecond used (or refuse to issue until then), and remember that millisecond across restarts. When a till uses all 4,096 numbers in one millisecond, it waits for the next.

*Diagram: A receipt ID packs time, till and sequence into 64 bits, made on the till (a 64-bit receipt ID · time, till, sequence)*

Uniqueness comes from the till number and the sequence; the clock rules stop the same millisecond being used twice.

### 46.4 Worked example

What the bit budget allows, and a different split:

| Split (time / machine / sequence) | Lasts | Tills | IDs per ms per till |
| --- | --- | --- | --- |
| 41 / 10 / 12 | 2⁴¹ ms ≈ 69.7 years | 1,024 | 4,096 |
| 41 / 13 / 9 | 69.7 years | 8,192 | 512 |
| 39 / 14 / 10 | 2³⁹ ms ≈ 17.4 years | 16,384 | 1,024 |

A national system with 50,000 tills does not fit 10 or even 14 machine bits; it gives a number to each receipt server rather than each till, or uses a wider ID.

### 46.5 Trade-offs in practice

- **Local against central.** Local generation needs no network; a central counter gives gapless, strictly ordered numbers and is a bottleneck and a single point of failure.
- **Roughly sorted.** IDs sort by time only to within the clocks' disagreement; use the ID for identity, a recorded time for ordering.
- **Gapless numbering.** Some tax rules require each business's receipts numbered without gaps; that needs a per-till counter, reserved in blocks, with voids recorded.
- **Guessability.** Time-based IDs reveal when and roughly how many receipts were issued.

### 46.6 Common mistakes

- **No lock.** Duplicates appear only under load.
- **Ignoring clock steps.** A synchronisation correction duplicates IDs.
- **Machine numbers typed into configuration.** Two tills with the same number duplicate everything.
- **Assuming IDs give exact order across tills.**

### 46.7 The lab: threads, a clock step and sorting

**Goal.** Make 80,000 IDs from four threads with and without a lock; step the clock back during 60,000 IDs and compare ignoring, refusing and waiting; and sort receipts from 20 tills whose clocks disagree.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch46_receipt_ids/receipt_id_lab.py` in the companion repository. Part A uses real threads, so its duplicate count varies from run to run; Parts B and C use a simulated clock and a fixed seed.

The generator's core:

```python
    def _next(self):
        now = self.clock()
        if now < self.last_ms:                          # the clock went backwards
            if self.on_rollback == "wait":
                started = now
                while now < self.last_ms:               # wait until the clock catches up
                    now = self.clock()
                self.waited_ms += now - started
            elif self.on_rollback == "refuse":
                raise RuntimeError("clock moved backwards")
            # "ignore": carry on with the earlier time
        if now == self.last_ms:
            seq = self.seq + 1
            if not self.lock:
                time.sleep(0)                           # another thread may run here (Part A)
            if seq > MAX_SEQ:                           # 4,096 IDs already used this millisecond:
                now, seq = now + 1, 0                   # use the next one; the next call waits for it
            self.seq = seq
        else:
            self.seq = 0
        self.last_ms = now
        return ((now - EPOCH_MS) << (MACHINE_BITS + SEQ_BITS)) | (self.machine << SEQ_BITS) | self.seq
```

**Steps.**

1. Run `python -m labs.ch46_receipt_ids.receipt_id_lab`.
2. In Part A, compare the duplicates with and without a lock; try `--threads 2`.
3. In Part B, compare the three ways to react to the clock step; try a bigger step: `--back-ms 50`.
4. In Part C, see how far receipts sort out of their true order as the tills' clocks disagree more.
5. Check that an ID decodes back to its time, till and sequence.

**Results to expect.**

| Run | Result |
| --- | --- |
| Part A | without a lock: tens of thousands of duplicates (58,208 of 80,000 in one run; varies); with a lock: 0 |
| Part B, 5 ms step | ignore: 15 duplicates, 1 ID smaller than the one before; refuse: 12 refused; wait: 0 duplicates, 4 ms waited |
| `--back-ms 50` | ignore: 150 duplicates; refuse: 147 refused; wait: 49 ms waited |
| Part C | clocks exact: 16.9% out of order by at most 1 ms; ±20 ms: 79.1%, up to 39 ms; ±500 ms: 93.7%, up to 943 ms |
| Decode | time 123,456 ms, machine 7, sequence 0 |

The lock and the clock rules make IDs unique; nothing makes them sort better than the clocks agree.

**Check your work.**

- [ ] My Part B and C numbers match; my Part A shows duplicates without the lock and none with it.
- [ ] I can say where the 15 duplicates in Part B come from.
- [ ] I can work out a bit budget for a given number of tills.
- [ ] I can explain why the worst ordering error is about twice the clock error.

### 46.8 Exercises and review questions

**Recall**

1. What are the three parts of the ID, and what guarantees uniqueness?
2. Why does the generator need a lock?
3. What must happen when the clock moves backwards?

**Extend the lab**

4. Work out how long 41 bits of milliseconds last, and how many tills and IDs per millisecond 10 and 12 bits allow.
5. Give two tills the same machine number. How many duplicates do 100,000 IDs contain?
6. Ask for 40,000 IDs at 10,000 a millisecond. Are they unique, over how many milliseconds, and how long does the generator wait?

**Interview question**

7. "Design receipt numbering for a national e-receipt system with tens of thousands of tills, some offline for hours. Numbers must be unique and verifiable."

### 46.9 Summary and further reading

- Time, machine and sequence give unique, roughly ordered IDs without coordination.
- Unique machine numbers, a lock, and waiting on clock steps are what make them unique.
- Use a recorded time, not the ID, for exact ordering; use counters where gapless numbers are required.

Further reading: Twitter Engineering, "Announcing Snowflake", 2010. RFC 9562, *Universally Unique IDentifiers (UUIDs)*, 2024, on UUID version 7 (time-ordered).
# Part 6: High-level design, everyday products

Chapters 47 to 65 design the kind of products people use every day: feeds, chat, video and music, marketplaces, maps, editors, file sync, monitoring and live audio. Each chapter takes one product, finds the problem that makes it hard, and builds a lab that measures the choice at the heart of its design. They lean on Parts 2 to 5; the "Needs" line of each chapter says where.

## Chapter 47: A district community noticeboard feed

*Needs: Chapters 14, 26 and 45. Time: about 1.5 hours to read, 1 hour for the lab.*

### 47.1 The problem

A district's noticeboard app lets residents follow the accounts they care about: neighbours, their church or mosque, the market association, the district office, the local radio station. Opening the app shows the newest notices from everyone they follow. A neighbour has a few dozen followers; the district office has almost everyone.

The core decision is when to build each resident's feed: when a notice is posted, or when the feed is opened. Each answer is cheap for one kind of account and ruinous for the other.

### 47.2 Learning goals

By the end of this chapter you will be able to:

- compute the cost of fan-out on write and fan-out on read from a follow graph;
- explain why popular accounts break push and heavy followers break pull;
- choose a hybrid threshold from measured costs;
- see how the read-to-write ratio moves the best threshold;
- avoid wasting work on inactive users.

### 47.3 Core ideas

**Push (fan-out on write).** When an account posts, copy the notice's id into every follower's feed. Opening the app is one read. But a post by the district office is 50,000 writes, all at once.

**Pull (fan-out on read).** Store notices by author only. Opening the app reads the newest notices of every account the resident follows and merges them. Posting is free; every open is as many reads as accounts followed.

**Hybrid.** Push for accounts with fewer followers than a threshold, pull for the rest. A resident's feed holds pushed notices; opening it adds the few popular accounts they follow. The threshold is chosen by measuring total work and the size of the merge.

**Skew.** Follower counts follow a power law: a handful of accounts have most of the followers. That skew is why neither pure design works well.

*Diagram: Push ordinary accounts into feeds; pull popular ones when a feed opens (the hybrid feed · push for most accounts, pull for the few with many followers)*

The district office's notice is stored once; residents pick it up when they open the app.

### 47.4 Worked example

One notice from the district office, with 49,696 followers:

| Design | Writes | Reads | Delay for the last follower |
| --- | --- | --- | --- |
| Push | 49,696 | 0 extra | 49,696 ÷ 10,000 writes a second ≈ 5 s |
| Pull | 0 | 1 per follower open | none: read at open |

A neighbour's notice to 30 followers costs 30 writes by push, which is cheaper than making every one of 30 followers read that neighbour's list at each open.

### 47.5 Trade-offs in practice

- **Read-to-write ratio.** The more often people open the app, the more push pays.
- **Threshold.** Lower thresholds pull more accounts and make merges bigger; higher ones make popular posts expensive.
- **Freshness.** Push delivers within the fan-out time; pull is always current.
- **Storage.** Pushed feeds store a copy of each id per follower; cap them.

### 47.6 Common mistakes

- **Pushing celebrities.** One post blocks the fan-out queue.
- **Pulling for everyone.** Every open becomes dozens of reads.
- **Pushing to inactive users.** Most of the writes are never read.
- **Uncapped feeds.** Storage grows with every post, for ever.

### 47.7 The lab: push, pull and the threshold between

**Goal.** Build a follow graph of 50,000 residents, and measure the daily work of push, pull and hybrids at several thresholds.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch47_noticeboard_feed/feed_lab.py` in the companion repository. Residents follow 30 accounts chosen by a power law with a fixed seed; the 50 most-followed accounts post 10 notices a day, others 0.3.

The cost of a threshold:

```python
def costs(following, followers, threshold, opens_per_day=5):
    """Daily work if accounts with at least `threshold` followers are pulled at
    read time and the rest pushed at write time. Returns (feed writes,
    accounts read at feed opens, most pulled accounts merged in one open)."""
    pulled = {a for a, n in followers.items() if n >= threshold}
    writes = sum(posts_per_day(a) * n for a, n in followers.items() if a not in pulled)
    per_open = [1 + len(f & pulled) for f in following]        # the pushed feed, plus each pulled account
    reads = sum(per_open) * opens_per_day
    return writes, reads, max(per_open)
```

**Steps.**

1. Run `python -m labs.ch47_noticeboard_feed.feed_lab`.
2. In Part A, look at how followers are spread.
3. In Part B, compare writes, reads and the biggest merge for each design.
4. Make residents open the app four times as often: `--opens 20`.
5. In Part C, work out the delay of a pushed post from the most popular account.

**Results to expect.**

| Run | Result |
| --- | --- |
| Part A | top accounts: 49,696, 45,888, 40,131 followers; median 4 |
| Part B, all push | 6,198,233 writes + 250,000 reads = 6,448,233 |
| Part B, pull at 10,000 followers | 4,393,473 in all; up to 17 merged |
| Part B, pull at 1,000 / 100 | 4,402,992 / 5,865,830 |
| Part B, all pull | 7,749,895 reads; up to 31 merged |
| `--opens 20` | all push 7,198,233; pull at 10,000 11,307,753; all pull 30,999,580 |
| Part C | push: 49,696 writes, 5.0 s for the last follower; pull: none |

The hybrid does about a third less work than either pure design at five opens a day.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can say which accounts make push expensive and which residents make pull expensive.
- [ ] I can explain why more opens favour push.
- [ ] I can describe what a resident's app does at open in the hybrid.

### 47.8 Exercises and review questions

**Recall**

1. What are fan-out on write and fan-out on read, and what does each cost?
2. How does a hybrid feed work?
3. Why does follower skew matter?

**Extend the lab**

4. Try thresholds of 2,000, 5,000, 10,000, 20,000 and 40,000 followers. Where is total work lowest?
5. If 60% of residents open the app less than once a week, how many of all-push's writes go to them?
6. How many feed entries does a month of pushing store, and how many if each feed keeps only its newest 200?

**Interview question**

7. "Design the feed for a district noticeboard app where the district office has every resident as a follower."

### 47.9 Summary and further reading

- Push makes reads cheap and popular posts expensive; pull does the opposite.
- A hybrid pushes ordinary accounts and pulls popular ones; measure to set the threshold.
- Do not push to people who are not reading; cap what you store.

Further reading: Adam Silberstein et al., "Feeding Frenzy: Selectively Materializing Users' Event Feeds", SIGMOD, 2010. Martin Kleppmann, *Designing Data-Intensive Applications*, O'Reilly, 2017, chapter 1 (the home-timeline example).

## Chapter 48: Group chat for market traders' associations

*Needs: Chapters 9, 24 and 44. Time: about 1.5 hours to read, 1 hour for the lab.*

### 48.1 The problem

A market traders' association uses group chat to share prices, warn of inspections and organise deliveries. Members write from cheap phones on patchy mobile data in the market: messages are lost, some arrive twice, later ones overtake earlier ones, and a phone can lose signal for minutes. A price sent twice, missing, or shown in a different order on different phones causes real confusion.

The chat must show every message exactly once, in the same order for every member, over a network that guarantees none of that.

### 48.2 Learning goals

By the end of this chapter you will be able to:

- explain why "exactly once" is built from "at least once" plus deduplication;
- use sequence numbers to restore order, and measure head-of-line blocking;
- give a whole group one order with a server-assigned sequence;
- choose a resend timeout;
- handle a phone that goes offline.

### 48.3 Core ideas

**At least once.** The phone keeps each message in an outbox and resends it until the server acknowledges. Nothing is lost, but a resend after a lost acknowledgement delivers the message twice.

**Exactly once, for the app.** Each message carries an id chosen by the phone. The server stores each id once and the receiving app ignores ids it has shown. Together with resends, each message appears once.

**Order.** Messages from one sender carry a sequence number; a receiver shows them in that order, holding a message that arrives early until the gap before it is filled. One missing message delays everything behind it (head-of-line blocking).

**One order for the group.** Two members writing at once reach each phone in a different order. The server gives every message the group's next number as it stores it; every app sorts by that number, so all members see the same conversation.

*Diagram: Resend until acknowledged, drop repeats, and let the server number the group (exactly once, in order · outbox, deduplication and a group sequence)*

The phone guarantees delivery, the server guarantees one copy and one order, and the apps show that order.

### 48.4 Worked example

With 10% of transmissions lost in each direction, how many resends does a message need on average?

| Event | Chance |
| --- | --- |
| Message and its acknowledgement both get through | 0.9 × 0.9 = 0.81 |
| Attempts needed, on average | 1 / 0.81 ≈ 1.23 |
| For 1,000 messages | about 1,230 transmissions |

The lab measures 1,273, a little more because some acknowledgements arrive after the resend timer has fired.

### 48.5 Trade-offs in practice

- **Order against latency.** Holding messages until gaps fill delays everything behind a loss.
- **Resend timeout.** Short wastes data on poor networks; long makes lost messages late.
- **Who orders.** A server sequence is simple and gives one order; it needs every message to pass through one place per group.
- **Ids on the phone.** Client-generated ids let the server deduplicate resends; they must be unique per phone.

### 48.6 Common mistakes

- **Ordering by the sender's clock.** Phones' clocks disagree.
- **Retries without ids.** Every resend is a duplicate.
- **Resending at full speed while offline.** Data and battery drain for nothing.
- **Showing messages as they arrive.** Each member sees a different conversation.

### 48.7 The lab: a lossy link and a busy group

**Goal.** Send 1,000 messages from one phone over a lossy link three ways and count what the app shows; then have five members write at once with and without a server sequence.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch48_trader_chat/chat_lab.py` in the companion repository. Transmissions take 50 to 900 ms; losses and duplicates are random with a fixed seed.

The receiver with sequence numbers:

```python
            if mode == "sequenced":
                if s in seen:
                    continue                                          # a repeat: drop it
                seen.add(s)
                held[s] = t
                max_held = max(max_held, len(held))
                while next_expected in held:                          # release in order
                    shown.append(next_expected)
                    delays.append(t - sent_at[next_expected])
                    del held[next_expected]
                    next_expected += 1
```

**Steps.**

1. Run `python -m labs.ch48_trader_chat.chat_lab`.
2. In Part A, compare missing, repeated and out-of-order messages for the three ways of sending.
3. Make the network much worse: `--loss 0.3 --dup 0.1`.
4. In Part B, compare what members see with and without a server sequence.

**Results to expect.**

| Run | Result |
| --- | --- |
| Part A, send once | 99 missing, 15 twice, 252 out of order; p99 889 ms |
| Part A, resend until acknowledged | 0 missing, 172 twice, 454 out of order; p99 3,799 ms |
| Part A, + sequence numbers | 0 missing, 0 twice, 0 out of order; p50 906 ms, p99 3,385 ms |
| `--loss 0.3 --dup 0.1` | 288 missing; resending: 536 twice; sequenced: 0, 0, 0 at p99 7,789 ms |
| Part B | by arrival: 4 of 4 members see a different order; server sequence: 0 |

Resends remove losses and add duplicates; ids and sequence numbers remove both, at the cost of waiting for gaps.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can say where the 172 duplicates come from.
- [ ] I can explain why the sequenced p50 is higher.
- [ ] I can say why members disagree without a server sequence.

### 48.8 Exercises and review questions

**Recall**

1. How do resends and ids together give exactly-once display?
2. What is head-of-line blocking, and when does it happen?
3. How does a server-assigned sequence give every member the same order?

**Extend the lab**

4. With sequence numbers, how many messages wait behind a missing one at most?
5. Resend after 500, 1,500 and 5,000 ms. How many transmissions do 1,000 messages take, and what is the p99 delay?
6. Take the phone offline from 60 s to 180 s. Is anything lost or out of order? How many transmissions does it make?

**Interview question**

7. "Design group chat for traders on unreliable mobile networks so that every member sees every message once, in the same order."

### 48.9 Summary and further reading

- Exactly once = at least once + deduplication by id.
- Sequence numbers restore order and cause head-of-line blocking.
- One place numbers the group's messages so everyone agrees.
- Back off resends when nothing is getting through.

Further reading: Leslie Lamport, "Time, Clocks, and the Ordering of Events in a Distributed System", Communications of the ACM 21(7), 1978. RFC 9293, *Transmission Control Protocol*, 2022 (sequence numbers, acknowledgements and retransmission).

## Chapter 49: A lecture-video platform for universities

*Needs: Chapters 26, 40 and 44. Time: about 1.5 hours to read, 1 hour for the lab.*

### 49.1 The problem

A group of public universities wants one platform for recorded lectures. Lecturers upload an hour of video from campus, often over a connection that drops. Before students can watch, each lecture must be checked, transcoded into several qualities, captioned and packaged. Students then watch on campus Wi-Fi, in a hostel, or on a phone with mobile data that rises and falls by the minute.

Three things go wrong in a naive design: processing runs one step after another and takes over an hour; a dropped upload starts again from zero; and a lecture played at one fixed quality either stalls on a phone or looks poor on Wi-Fi.

### 49.2 Learning goals

By the end of this chapter you will be able to:

- model processing as a graph of tasks and find its critical path;
- explain how resumable uploads survive dropped connections, and choose a chunk size;
- describe adaptive bitrate streaming: renditions, segments and a manifest;
- compare fixed quality with adaptive bitrate by stalls and average quality;
- reduce quality jumps without causing stalls.

### 49.3 Core ideas

**Processing as a graph.** Each task names the tasks it needs first. A scheduler runs every task whose inputs are ready on any free worker, so the four transcodes, the thumbnails and the captions run side by side. The longest chain of dependent tasks, the *critical path*, is the shortest time the whole graph can take, however many workers there are.

*Diagram: The critical path sets the floor: 29 minutes, however many workers (lecture processing graph · 10 tasks, critical path 29 minutes)*

**Resumable uploads.** The client asks the server for an upload session, then sends the file in chunks. The server records how much it holds. After a drop, the client asks for the offset and sends only what is missing, so a drop costs one chunk, not the whole file.

**Adaptive bitrate.** The lecture is encoded as a ladder of renditions (here 240p at 0.4 Mbit/s up to 720p at 2.8 Mbit/s), each cut into short segments listed in a manifest. The player fetches one segment at a time and picks the rendition for each from the throughput it measured and how much video it has buffered.

### 49.4 Worked example

The connection drops on average every 150 MB, at random. How much must be sent to upload 600 MB?

| Approach | Expected data sent |
| --- | --- |
| Start again after each drop | 150 × (e^(600/150) − 1) ≈ 8,040 MB |
| Resume in 5 MB chunks: each chunk costs 150 × (e^(5/150) − 1) ≈ 5.08 MB | 120 chunks ≈ 610 MB |
| Resume in 50 MB chunks | 12 × 150 × (e^(50/150) − 1) ≈ 712 MB |

Starting again grows exponentially with file size: one 600 MB upload must survive four average gaps between drops in a row. The lab's seeded run is unlucky and sends 17,051 MB; the resumable runs land close to the formula (619 and 764 MB).

### 49.5 Trade-offs in practice

- **Chunk size.** Small chunks waste little on a drop but pay a request's overhead each; large chunks lose more per drop.
- **Rendition ladder.** More renditions fit more connections but cost transcoding time and storage.
- **Segment length.** Short segments let the player adapt quickly; long ones compress better and need fewer requests.
- **Adapting fast or smoothly.** Moving up at the first good segment raises quality but makes the picture jump; waiting for several good segments before moving up (hysteresis) is calmer.

### 49.6 Common mistakes

- **Running processing as one script.** Independent tasks wait for each other, and one failure repeats everything.
- **Uploading in a single request.** On a poor connection a large file may never finish.
- **Choosing quality from screen size alone.** A large phone on weak data still stalls at 720p.
- **Non-idempotent tasks.** A retried transcode must overwrite its output, not add a second copy.

### 49.7 The lab: process, upload and play a lecture

**Goal.** Schedule a lecture's processing graph on several workers; upload 600 MB over a dropping connection with and without resumable chunks; play a 29-minute lecture over a changing mobile connection at fixed qualities and with adaptive bitrate.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch49_lecture_video/video_lab.py` in the companion repository. Task times are fixed; drops and the bandwidth trace are random with a fixed seed.

The scheduler starts the longest ready task whenever a worker is free:

```python
def schedule(workers):
    """List scheduling: whenever a worker is free, start the longest ready task.
    Returns minutes until 'publish' finishes."""
    done_at, running, free, t = {}, [], workers, 0.0
    remaining = dict(TASKS)
    while remaining or running:
        ready = sorted((d, name) for name, (d, deps) in remaining.items()
                       if all(x in done_at and done_at[x] <= t for x in deps))
        while free and ready:
            d, name = ready.pop()
            heapq.heappush(running, (t + d, name))
            del remaining[name]
            free -= 1
        t, name = heapq.heappop(running)
        done_at[name] = t
        free += 1
    return done_at["publish"]
```

**Steps.**

1. Run `python -m labs.ch49_lecture_video.video_lab`.
2. Compare processing time with the critical path; compare data sent by the two uploads; compare stalls and average quality for the four players.
3. Use fewer workers and bigger chunks: `--workers 2 --chunk-mb 50`.

**Results to expect.**

| Run | Result |
| --- | --- |
| Part A, one task after another | 74 minutes |
| Part A, 4 workers as a graph | 29 minutes, equal to the critical path |
| Part B, start again after a drop | 17,051 MB sent for a 600 MB file |
| Part B, resumable, 5 MB chunks | 619 MB sent |
| Part C, fixed 720p | stalled 1,246 s |
| Part C, fixed 480p | stalled 30 s; average 1.40 Mbit/s |
| Part C, fixed 240p | no stalls; average 0.40 Mbit/s |
| Part C, adaptive | no stalls; average 1.09 Mbit/s; 75 quality changes |
| `--workers 2 --chunk-mb 50` | 42 minutes; 764 MB sent |

The graph cuts processing from 74 to 29 minutes, resuming cuts the upload from 17,051 MB to 619 MB, and adaptive bitrate gives more than twice the quality of 240p without a single stall.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can name the four tasks on the critical path.
- [ ] I can explain why starting again sends so much more than 600 MB.
- [ ] I can say why adaptive bitrate stalls less than fixed 480p yet averages less.

### 49.8 Exercises and review questions

**Recall**

1. How does a processing graph decide which tasks can run at the same time?
2. How does a resumable upload continue after the connection drops?
3. What do renditions, segments and a manifest each do in adaptive bitrate streaming?

**Extend the lab**

4. Run the graph with 1, 2, 3, 4 and 8 workers. When do extra workers stop helping, and why?
5. Upload with 1, 5, 25 and 100 MB chunks, counting 50 KB of overhead per request. Which size sends least in total?
6. Make the player move up a quality only after 1, 3 and 6 good segments in a row. How do quality changes, stalls and average quality move?

**Interview question**

7. "Design a lecture-video platform for universities: lecturers upload from campus, students watch on Wi-Fi and on mobile data."

### 49.9 Summary and further reading

- Model processing as a graph; the critical path is its floor.
- Resumable uploads turn a drop into the cost of one chunk.
- Adaptive bitrate trades a little quality for no stalls; hysteresis trades a little more for fewer jumps.

Further reading: R. Pantos and W. May, RFC 8216, *HTTP Live Streaming*, 2017 (renditions, segments and playlists). The tus resumable upload protocol, tus.io (offsets and resuming). Te-Yuan Huang, Ramesh Johari, Nick McKeown, Matthew Trunnell and Mark Watson, "A Buffer-Based Approach to Rate Adaptation: Evidence from a Large Video Streaming Service", SIGCOMM 2014.

## Chapter 50: A streaming service for local music

*Needs: Chapters 40 and 49. Time: about 1.5 hours to read, 1 hour for the lab.*

### 50.1 The problem

A new service streams music by local artists: gospel, afrobeat, kadongo kamu, bongo flava, hip hop. Listeners use phones on mobile data and want the next song to start at once. The catalogue grows every week, a handful of songs get most of the plays, and the service must suggest songs listeners will like, including new releases nobody has heard yet.

The service must choose what to recommend, what to fetch before it is asked for, and where to store 100,000 songs so that storage does not eat the margin.

### 50.2 Learning goals

By the end of this chapter you will be able to:

- compute item-to-item similarity from plays and use it to recommend;
- measure a recommender against a simple baseline with held-out plays;
- explain the cold-start problem and one way around it;
- prefetch to hide start-up delay without wasting data;
- split a catalogue between storage tiers by cost.

### 50.3 Core ideas

**Item-to-item similarity.** Two songs are similar when the same listeners play both. Cosine similarity divides the number of shared listeners by the square root of the product of each song's listeners, so a hit played by everyone is not similar to everything. A listener's recommendations are the songs with the highest total similarity to what they have played.

**Cold start.** Similarity comes from plays, so a song nobody has played is never recommended. New songs need another route in: a slot for new releases by genre or artist, until they collect plays.

**Prefetch.** While a song plays, the app fetches the start of the song most likely to come next, so it can begin at once. A wrong guess wastes the data fetched.

**Storage tiers.** A hot tier is fast and dear to store; a cold tier is cheap to store but slower and charges per read. Plays follow Zipf's law, so a few thousand songs carry most of the plays.

*Diagram: Keep a song hot while its reads cost more than its storage (music service · phone, two storage tiers and a nightly similarity job)*

### 50.4 Worked example

How similar is a local gospel song A, played by 400 listeners, to two others?

| Pair | Shared listeners | Cosine similarity |
| --- | --- | --- |
| A and B (100 listeners) | 60 | 60 / √(400 × 100) = 0.30 |
| A and C, a national hit (1,000 listeners) | 100 | 100 / √(400 × 1,000) ≈ 0.16 |

C shares more listeners with A but is less similar: almost everyone plays C, so sharing it says little about taste.

### 50.5 Trade-offs in practice

- **Popular or personal.** Popularity is simple and works for new listeners; similarity is better once a listener has history.
- **Exploring or exploiting.** Slots for new releases cost a little accuracy today and give new artists a chance.
- **Prefetch depth.** Whole songs waste data on wrong guesses; the first seconds hide the delay almost as well.
- **Hot tier size.** Too small pays for slow, metered reads; too large pays for storing songs nobody plays.

### 50.6 Common mistakes

- **Raw co-play counts.** Hits dominate every list; normalise by popularity.
- **Testing on the plays you trained on.** Hide some plays and test on those.
- **Prefetching on metered data without a cap.** Listeners pay for songs they never hear.
- **Placing songs in tiers once.** Popularity changes; move songs between tiers on a schedule.

### 50.7 The lab: recommend, prefetch and tier

**Goal.** Recommend 10 songs to 2,000 listeners by popularity and by similarity, scored on hidden plays; start the next song with and without prefetching; price three ways of splitting the catalogue between tiers.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch50_local_music/music_lab.py` in the companion repository. Listeners have one or two favourite genres and mostly play popular songs from them; the last 5 songs each listener played are hidden for testing. Random choices use a fixed seed.

Similarity and recommendation:

```python
def similarity(train):
    """Cosine similarity between songs from how many listeners played both."""
    count, co = Counter(), defaultdict(Counter)
    for songs in train:
        count.update(songs)
        for a in songs:
            for b in songs:
                if a != b:
                    co[a][b] += 1
    return {a: {b: n / math.sqrt(count[a] * count[b]) for b, n in nbrs.items()} for a, nbrs in co.items()}, count


def recommend(heard, sim, count, k=10, method="similar"):
    if method == "popular":
        return [s for s, _ in count.most_common() if s not in heard][:k]
    score = Counter()
    for a in heard:
        for b, w in sim.get(a, {}).items():
            if b not in heard:
                score[b] += w
    return [s for s, _ in score.most_common(k)]
```

**Steps.**

1. Run `python -m labs.ch50_local_music.music_lab`.
2. Compare the hit rates, check how many listeners the new release reaches, compare the three ways of starting the next song, and the three tier splits.
3. Try fewer listeners and a bigger hot tier: `--listeners 500 --hot-songs 10000`.

**Results to expect.**

| Run | Result |
| --- | --- |
| Part A, most popular | hit rate 46.5% |
| Part A, similar songs | hit rate 78.1% |
| Part A, a new release nobody has played | reaches 0 listeners |
| Part B, no prefetch | average start 1.96 s; 31% of starts over 2 s |
| Part B, prefetch whole songs | average start 0.39 s; 7,258 MB wasted |
| Part B, prefetch first 15 s | average start 0.39 s; 454 MB wasted |
| Part C, every song cold / 2,000 hot / every song hot | 4,800 / 2,398 / 16,000 units a month |
| `--listeners 500 --hot-songs 10000` | hit rates 46.2% and 78.8%; 3,082 units a month |

Similarity beats popularity by about 32 points but cannot see a song without plays; prefetching the first 15 s gives the fast start of whole-song prefetch for a sixteenth of the waste; and a hot tier of 2,000 songs halves the bill.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can say why the new release reaches nobody.
- [ ] I can explain why both prefetch modes start equally fast.
- [ ] I can say why 10,000 hot songs cost more than 2,000.

### 50.8 Exercises and review questions

**Recall**

1. How does item-to-item collaborative filtering choose what to recommend?
2. What does prefetching hide, and what does it cost?
3. What makes a hot tier and a cold tier different, and which songs belong in each?

**Extend the lab**

4. Give the tenth recommendation slot to today's afrobeat release, for listeners whose most-played genre is afrobeat. How many does it reach, and what happens to the hit rate?
5. Let the listener pick something else 10%, 20% and 50% of the time. How much do the two prefetch modes waste?
6. Price 500 to 10,000 hot songs. Which is cheapest, and what rule predicts it?

**Interview question**

7. "Design a music streaming service for local artists whose listeners are mostly on mobile data."

### 50.9 Summary and further reading

- Item-to-item similarity from plays beats popularity, once there are plays.
- New songs need a route in that does not depend on plays.
- Prefetch the start of the likely next song, not all of it.
- Put a song in the hot tier while its reads cost more than its storage, and recheck as tastes change.

Further reading: Badrul Sarwar, George Karypis, Joseph Konstan and John Riedl, "Item-based Collaborative Filtering Recommendation Algorithms", WWW 2001. Greg Linden, Brent Smith and Jeremy York, "Amazon.com Recommendations: Item-to-Item Collaborative Filtering", IEEE Internet Computing 7(1), 2003.

## Chapter 51: A photo marketplace for second-hand goods

*Needs: Chapters 45, 46 and 50. Time: about 1.5 hours to read, 1 hour for the lab.*

### 51.1 The problem

A marketplace lets people sell second-hand goods (phones, furniture, school uniforms, motorcycle parts) by posting a few photos and a price. Buyers scroll a feed of listings on their phones and like the ones they want. Millions of listings must be spread across several databases, photos taken on 12-megapixel phones must reach buyers on mobile data, and a listing that goes viral can collect thousands of likes a second.

The marketplace must find any listing's database without a lookup, add databases without moving most of the data, send each phone a photo no larger than it needs, and count likes on a hot listing without a queue building behind one row.

### 51.2 Learning goals

By the end of this chapter you will be able to:

- design a 64-bit id that carries its creation time and its shard;
- separate logical shards from physical databases with a shard map;
- choose and store image variants, and measure what they save;
- explain why one hot counter row limits throughput;
- spread a counter over several rows, or buffer it, and state what each costs.

### 51.3 Core ideas

**Shard-aware ids.** A listing id packs three fields into 64 bits: milliseconds since the service's own epoch, a logical shard number and a sequence within that millisecond. Ids sort by time, and the shard can be read from the id itself.

**Logical shards and a shard map.** There are many more logical shards (8,192) than databases. A small shard map says which database holds each logical shard. Adding a database moves whole logical shards and updates the map; no id changes.

*Diagram: An id carries its shard; a shard map says where the shard lives (a 64-bit listing id and the shard map · 4 databases grow to 5)*

**Image variants.** Each photo is stored in a few sizes (thumbnail, feed, large). A client asks for the smallest that fills its screen.

**Hot counters.** Every like on one listing updates one row, and each update holds that row's lock. One row can take only as many likes a second as it can finish writes. Splitting the counter into several rows spreads the writes; a read adds the rows up.

### 51.4 Worked example

Build the id of a listing created 345 days and 37 seconds after the epoch, on logical shard 1234, as the 8th listing in that millisecond (sequence 7).

| Field | Value | Shifted into place |
| --- | --- | --- |
| Milliseconds | 345 × 86,400,000 + 37,000 = 29,808,037,000 | × 2^23 = 250,047,937,642,496,000 |
| Logical shard | 1234 | × 2^10 = 1,263,616 |
| Sequence | 7 | 7 |
| Id |  | 250,047,937,643,759,623 |

To read the shard back, shift right by 10 and keep the low 13 bits: 1234.

### 51.5 Trade-offs in practice

- **Bits for time, shard and sequence.** More shard bits allow more logical shards; fewer time bits run out sooner.
- **Eager or lazy variants.** Making every size at upload costs storage for photos nobody opens; making them on demand slows the first view.
- **Counter rows.** More rows take more writes a second but make every read add more rows up.
- **Buffering likes.** Adding likes up in memory cuts writes to a few a second but loses the buffer in a crash.

### 51.6 Common mistakes

- **Sharding by id mod the number of databases.** Adding one database moves most rows.
- **Serving originals to phones.** A feed of 30 photos becomes 90 MB.
- **One counter row for a popular item.** Writes queue behind the row lock and the queue never drains.
- **Exact counts where approximate will do.** A like count can lag by a second; an account balance cannot.

### 51.7 The lab: ids, photo sizes and a hot listing

**Goal.** Build and decode shard-aware ids and measure how many rows move when a database is added; compare the data a feed downloads at three photo sizes; count 3,000 likes a second on one listing with one counter row and with eight.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch51_photo_marketplace/marketplace_lab.py` in the companion repository. A phone photo is 4,000 × 3,000 pixels at about 0.25 bytes per pixel. Each like's write holds its row's lock for 1 ms. Random choices use a fixed seed.

The counter simulation:

```python
def likes(rate=3000, seconds=10, shards=1, write_ms=1.0, seed=510):
    """A listing receives `rate` likes a second. Each like is a write to one
    counter row that holds a lock for `write_ms`; with shards, a like goes to a
    random one of `shards` rows and a read sums them. Returns (p99 wait ms,
    likes still queued at the end, rows read per view)."""
    rng = random.Random(seed)
    free_at = [0.0] * shards
    waits, t, end = [], 0.0, seconds * 1000
    while True:
        t += rng.expovariate(rate / 1000)
        if t > end:
            break
        s = rng.randrange(shards)
        start = max(t, free_at[s])
        waits.append(start - t)
        free_at[s] = start + write_ms
    waits.sort()
    queued = sum(max(0.0, f - end) / write_ms for f in free_at)
    return waits[int(0.99 * len(waits))], round(queued), shards
```

**Steps.**

1. Run `python -m labs.ch51_photo_marketplace.marketplace_lab`.
2. Decode the sample id; compare the rows moved by the three ways of adding a database; compare feed sizes and storage; compare one counter row with eight.
3. Double the likes and halve the rows: `--shards 4 --likes-per-s 6000`.

**Results to expect.**

| Run | Result |
| --- | --- |
| Part A, decode id 250047937643759623 | day 345 of 2026, logical shard 1234, sequence 7 |
| Part A, 4 to 5 databases | rows moved: id mod databases 79.9%; shard ranges re-split 49.9%; shard map 20.0% |
| Part B, feed of 30 listings | originals 90.0 MB; 640 px 2.3 MB; thumbnails 0.2 MB |
| Part B, 1 million listings × 4 photos | every variant at upload 13,566 GB; large on first open 12,522 GB |
| Part C, 1 counter row | p99 wait 20,010 ms; 20,214 likes still queued |
| Part C, 8 counter rows | p99 wait 2 ms; 4 likes still queued; a view reads 8 rows |
| `--shards 4 --likes-per-s 6000` | 1 row: 50,128 queued; 4 rows: 20,132 queued, p99 wait 5,052 ms |

A shard map moves a fifth of the rows instead of four-fifths; the feed variant is about a fortieth of the originals; and one row can absorb only 1,000 likes a second, so at 3,000 the queue grows by 2,000 every second.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can decode an id by hand.
- [ ] I can explain why lazy large variants save so little here.
- [ ] I can say how many counter rows 6,000 likes a second need, and why.

### 51.8 Exercises and review questions

**Recall**

1. What does a shard-aware id contain, and what does each part give you?
2. Why store several sizes of each photo?
3. What is a sharded counter, and what does it cost on reads?

**Extend the lab**

4. How many years do 40 bits of milliseconds last, and how many ids a second can one logical shard make?
5. How much storage do the originals take compared with the variants?
6. At 6,000 likes a second, compare 4, 8 and 16 counter rows; then compare buffering likes in memory and writing every 100 ms or 1,000 ms.

**Interview question**

7. "Design a marketplace where people sell second-hand goods with photos, and buyers browse and like listings on their phones."

### 51.9 Summary and further reading

- Put the time and the logical shard in the id; keep a shard map from logical shards to databases.
- Store a few photo sizes and serve the smallest that fills the screen.
- One row takes one write at a time: shard hot counters or buffer them, and choose by what a loss would cost.

Further reading: Instagram Engineering, "Sharding & IDs at Instagram", 2011 (41-bit time, 13-bit logical shard and 10-bit sequence, and thousands of logical shards on few databases). Chapter 46 builds a time-ordered id generator; Chapter 45 compares ways to place keys on nodes.

## Chapter 52: Matching casual workers with nearby jobs

*Needs: Chapters 22 and 44. Time: about 1.5 hours to read, 1 hour for the lab.*

### 52.1 The problem

A service connects households and small businesses with casual workers: a day of laundry, painting a room, a shift on a building site, carrying stock at the market. Employers post a job with a place and a pay; workers within a few kilometres see it and say yes; the employer says yes to a worker; when both have said yes, they are matched and can chat.

Two questions decide whether this works at city scale. How do you find the workers near a job without measuring the distance to every worker in the city? And how do you record a match exactly once when the employer and the worker say yes at the same moment?

### 52.2 Learning goals

By the end of this chapter you will be able to:

- encode a location as a geohash and explain what a shared prefix means;
- find points within a radius using a cell and its neighbours;
- choose a geohash precision for a search radius;
- show how check-then-act loses matches under concurrency;
- record a two-sided match exactly once.

### 52.3 Core ideas

**Geohash.** Halve the range of longitude, then latitude, then longitude, and so on; write 1 for the upper half and 0 for the lower. Every 5 bits become one base-32 character. Each character added shrinks the cell, and points that share a prefix lie in the same cell, so a plain text index on the geohash becomes a location index.

**Neighbours.** A job near the edge of its cell has workers just across the edge. Looking in the job's cell and its 8 neighbours finds every worker within one cell side of the job, so the cell must be at least as large as the search radius.

*Diagram: Search the job's cell and its eight neighbours, never the cell alone (geohash nine-cell search around a job · lab results for 200 jobs)*

**Mutual matches.** A match needs two yeses. Each side's action has two steps: record my yes, and look for the other's. If both sides look before either records, neither sees the other and the match is lost; if both record first, both see the other and the match is announced twice. A match row with a unique key, created by an insert that fails if the row exists, makes it happen once.

### 52.4 Worked example

The first character of the geohash of a job at latitude 0.31, longitude 32.58:

| Bit | Range halved | Point is in | Bit value |
| --- | --- | --- | --- |
| 1 | longitude −180 to 180 | upper half (≥ 0) | 1 |
| 2 | latitude −90 to 90 | upper half (≥ 0) | 1 |
| 3 | longitude 0 to 180 | lower half (< 90) | 0 |
| 4 | latitude 0 to 90 | lower half (< 45) | 0 |
| 5 | longitude 0 to 90 | lower half (< 45) | 0 |

The bits 11000 are 24, and character 24 of the alphabet `0123456789bcdefghjkmnpqrstuvwxyz` is `s`. Carried on to six characters, the geohash is `s8p1v2`. Near the equator, precision 5 cells are 4.89 km square and precision 6 cells 0.61 km by 1.22 km.

### 52.5 Trade-offs in practice

- **Precision.** Larger cells mean more candidates to measure; cells smaller than the radius miss workers.
- **Geohash or a tree.** Geohash works with any ordered key index; a spatial tree (an R-tree or a quadtree) handles any radius but needs its own index.
- **Live locations.** Frequent location reports keep results fresh but cost index updates; update when the cell changes.
- **Exact or approximate location.** Workers' homes should not be shown exactly; a rounded location is enough to rank by distance.

### 52.6 Common mistakes

- **Searching only the job's cell.** Workers across the edge are missed.
- **Fixed precision for every radius.** A 10 km search needs coarser cells than a 1 km search.
- **Check-then-act for matches.** Two simultaneous yeses each see nothing.
- **Announcing from both sides without a unique key.** Both people get two notifications and two chats.

### 52.7 The lab: find nearby workers and record matches

**Goal.** For 200 jobs and 20,000 workers, find the workers within 3 km by scanning everyone, by the job's geohash cell and by the cell and its neighbours; then let 1,000 employer-worker pairs say yes at the same moment under three ways of recording a match.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch52_job_matching/matching_lab.py` in the companion repository. Workers cluster around 12 neighbourhoods of a city near the equator. Random choices use a fixed seed.

The search:

```python
def search(people, posts, radius_km=3.0, precision=5, cells="nine"):
    """For each job, the workers within the radius. 'scan' measures every worker;
    'own' looks only in the job's cell; 'nine' looks in the cell and its eight
    neighbours. Returns (found per job, distance calculations)."""
    index = defaultdict(list)
    for i, p in enumerate(people):
        index[encode(*p, precision)].append(i)
    found, work = [], 0
    for job in posts:
        if cells == "scan":
            candidates = range(len(people))
        else:
            keys = {encode(*job, precision)} if cells == "own" else neighbours(*job, precision)
            candidates = [i for k in keys for i in index[k]]
        work += len(candidates)
        found.append({i for i in candidates if km(job, people[i]) <= radius_km})
    return found, work
```

**Steps.**

1. Run `python -m labs.ch52_job_matching.matching_lab`.
2. Compare workers found, missed and distance calculations for the three searches; compare matches missed and doubled for the three ways of recording.
3. Use cells smaller than the radius: `--precision 6`.

**Results to expect.**

| Run | Result |
| --- | --- |
| Part A, measure every worker | 126,320 found; 4,000,000 distance calculations |
| Part A, the job's cell only | 73,974 found, 52,346 missed; 111,109 calculations |
| Part A, cell and 8 neighbours | 126,320 found, 0 missed; 824,698 calculations |
| Part B, check then write | 683 matches missed |
| Part B, write then check | 0 missed; 683 announced twice |
| Part B, insert the match once | 0 missed; 0 announced twice |
| `--precision 6` | cell and 8 neighbours: 95,648 missed |

Nine cells find everyone with a fifth of the work; one cell misses 41% of the pairs; and of the three ways to record a yes, only the unique match row is both complete and single.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can compute the first character of a geohash by hand.
- [ ] I can say why precision 6 misses workers even with nine cells.
- [ ] I can list an interleaving of the four steps that loses a match.

### 52.8 Exercises and review questions

**Recall**

1. What does a geohash encode, and why does a shared prefix mean nearby?
2. Why search the neighbouring cells?
3. How can two simultaneous yeses produce no match, or two?

**Extend the lab**

4. For radii of 1, 3 and 10 km, choose the finest safe precision and measure the misses and the work.
5. If the two yeses come up to 0.1, 1 and 10 seconds apart, how often does check-then-write miss a match?
6. Workers walk 200 m a minute. How often does a worker's cell change at precisions 5, 6 and 7?

**Interview question**

7. "Design a service that matches casual workers with short jobs near them, where both sides must accept."

### 52.9 Summary and further reading

- A geohash turns a location into a prefix you can index; search the cell and its 8 neighbours, with cells at least the radius.
- Check-then-act loses matches under concurrency; write first and create the match under a unique key.
- Update a moving person's index entry only when their cell changes.

Further reading: Gustavo Niemeyer, geohash.org, 2008 (the geohash and its base-32 alphabet). G. M. Morton, "A Computer Oriented Geodetic Data Base and a New Technique in File Sequencing", IBM, 1966 (the interleaved bits behind it).

## Chapter 53: A question-and-answer forum for farmers

*Needs: Chapters 22 and 42. Time: about 1.5 hours to read, 1 hour for the lab.*

### 53.1 The problem

A forum lets farmers ask questions (why are the maize leaves yellow, which bean seed suits a short rainy season, where to sell tomatoes this week) and get answers from other farmers and from agricultural extension officers. Readers vote answers helpful or not, and comment under answers.

Three ranking and storage problems decide whether the forum is useful: which answer to show first when some have hundreds of votes and some only one; which questions to put on the front page so that it is not frozen with last month's favourites; and how to read a long comment thread without hundreds of database queries.

### 53.2 Learning goals

By the end of this chapter you will be able to:

- explain why net votes and the plain helpful share both rank answers badly;
- rank by the Wilson lower bound or a Bayesian average;
- rank a front page with a time-decay (gravity) formula;
- store comment trees as materialised paths and read them in one query;
- name the cost of each choice.

### 53.3 Core ideas

**Ranking answers.** Net votes (helpful minus not) favours answers that happen to be seen most. The helpful share (helpful divided by all votes) puts an answer with one helpful vote above one with 95 of 100. The Wilson lower bound asks how low the true helpful share could plausibly be, given the votes so far: few votes give a wide interval and a low bound, so an answer must earn its place.

**Ranking the front page.** Total votes keep old questions on top forever. A gravity formula divides votes by a power of the question's age, so a question must keep earning votes to stay on top.

**Comment trees.** Storing only each comment's parent means one query per level, or per comment, to rebuild a thread. A materialised path stores each comment's chain of ancestors as text; sorting by it returns the thread in display order with one query, provided every id is padded to the same width.

*Diagram: Sort by padded path and the thread comes back in display order (a five-comment thread and its materialised paths, padded and unpadded)*

### 53.4 Worked example

Wilson lower bound, with z = 1.96 for 95% confidence:

(p + z²/2n − z √(p(1 − p)/n + z²/4n²)) / (1 + z²/n)

| Answer | Votes | Helpful share p | Wilson lower bound |
| --- | --- | --- | --- |
| A | 1 of 1 | 1.00 | (1 + 1.92 − 1.96 × 0.98) / 4.84 = 0.21 |
| B | 95 of 100 | 0.95 | (0.95 + 0.019 − 1.96 × 0.0239) / 1.038 = 0.89 |

One helpful vote says little: the true share could be as low as 21%. B's hundred votes pin it near 89% or more, so B ranks first.

### 53.5 Trade-offs in practice

- **Caution or exposure.** Wilson buries new answers with no votes; a prior (start every answer at 2 helpful and 2 not) gives them a middle place.
- **Gravity.** Strong gravity keeps the page fresh; weak gravity keeps good questions longer. Questions about planting matter for weeks.
- **Paths or parents.** Paths make reading a thread cheap and moving a comment expensive; parent ids make moves cheap and reads expensive.
- **Exact or cached ranks.** Recomputing on every vote is exact; recomputing every minute is cheaper and rarely noticed.

### 53.6 Common mistakes

- **Sorting by average rating.** One lucky vote beats a hundred good ones.
- **Ranking the front page by total votes.** Last month's questions never leave.
- **Querying for each comment's replies.** A thread of 200 comments takes 201 queries.
- **Unpadded paths.** "10" sorts before "2".

### 53.7 The lab: rank answers and questions, read a thread

**Goal.** Rank 8 answers on each of 1,000 questions by net votes, helpful share and Wilson bound and check how often the truly best answer comes first; rank the front page by total votes and by gravity; read a 200-comment thread by parent id and by materialised path.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch53_farmers_forum/forum_lab.py` in the companion repository. Each answer has a true helpfulness; how many votes it gets depends on when it was posted, not on how good it is. Random choices use a fixed seed.

The ranking scores:

```python
def wilson(up, n, z=1.96):
    """Lower bound of the 95% Wilson interval for the share of helpful votes."""
    if n == 0:
        return 0.0
    p = up / n
    return (p + z * z / (2 * n) - z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / (1 + z * z / n)


def score(up, down, method):
    n = up + down
    if method == "net":
        return up - down
    if method == "ratio":
        return up / n if n else 0.0
    return wilson(up, n)
```

**Steps.**

1. Run `python -m labs.ch53_farmers_forum.forum_lab`.
2. Compare how often each answer ranking puts the best answer first; compare the age of the front page; compare queries and order for the thread.
3. Use fewer questions and paths too narrow for the ids: `--questions 300 --path-width 2`.

**Results to expect.**

| Run | Result |
| --- | --- |
| Part A, 1 of 1 against 95 of 100 | ratio 1.00 vs 0.95; Wilson 0.21 vs 0.89 |
| Part A, best answer first | net 35.1%; ratio 37.9%; Wilson 44.3% |
| Part A, top answers' true helpfulness | net 0.795; ratio 0.777; Wilson 0.818 |
| Part B, median age of the top 10 | by votes 25.3 hours; by gravity 4.6 hours |
| Part C, parent id only | 201 queries |
| Part C, path padded to 6 digits | 1 query; 0 comments out of place |
| Part C, path unpadded | 1 query; 199 comments out of place |
| `--questions 300 --path-width 2` | Wilson 45.3%; padded to 2 digits: 152 out of place |

Wilson puts the best answer first more often than either naive score; gravity keeps the front page about five times fresher; and a padded path reads the whole thread in one query.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can compute a Wilson bound for 1 of 1 by hand.
- [ ] I can explain why ratio puts the best answer first more often than net, yet its top answers are less helpful on average.
- [ ] I can say how wide the padding must be for a thread.

### 53.8 Exercises and review questions

**Recall**

1. What does the Wilson lower bound measure, and why does it help with few votes?
2. How does a gravity formula keep the front page fresh?
3. What is a materialised path, and what must be true of its ids?

**Extend the lab**

4. Rank answers by a Bayesian average with a prior of 2 helpful and 2 unhelpful votes. How does it compare with Wilson, and what happens to answers with no votes?
5. Try gravity 1.2, 1.8 and 2.5. How old is the front page?
6. How deep is the deepest comment, how long is its path, and how many rows change if the largest subtree is moved?

**Interview question**

7. "Design a question-and-answer forum for farmers, with voting, ranked answers and threaded comments."

### 53.9 Summary and further reading

- Rank by how confident you can be, not by the raw share: Wilson bound or a prior.
- Let age pull questions down so the front page moves.
- Store comment paths, padded, and read a thread with one sorted query.

Further reading: Edwin B. Wilson, "Probable Inference, the Law of Succession, and Statistical Inference", Journal of the American Statistical Association 22(158), 1927. Evan Miller, "How Not To Sort By Average Rating", evanmiller.org, 2009.

## Chapter 54: A city alerts and public-complaints board

*Needs: Chapters 22 and 26. Time: about 1.5 hours to read, 1 hour for the lab.*

### 54.1 The problem

A city council runs a public board where residents report problems in a sentence or two: a burst pipe on a named road, rubbish not collected for a week, a transformer that sparks, a drain blocked before the rains. Staff search the reports, residents add to them, and the council wants to see at once when something new is happening across the city, such as flooding after a storm.

With tens of thousands of posts a day, the board needs three things: search that does not read every post, word counts that fit in memory however many distinct words people type, and a way to tell a sudden flood of reports from the everyday background of water, roads and power.

### 54.2 Learning goals

By the end of this chapter you will be able to:

- build an inverted index and answer a query by intersecting posting lists;
- explain why tokens must be normalised before indexing;
- count a stream with a Count-Min Sketch and predict its error;
- separate trending words from common ones;
- size a sketch for the words you care about.

### 54.3 Core ideas

**Inverted index.** For each word, keep the list of posts that contain it (its posting list). A query reads only its words' lists and intersects them, starting with the shortest. Words must be normalised the same way when indexing and when searching: lower case, punctuation removed.

**Count-Min Sketch.** A fixed grid of counters, d rows of w. Each row has its own hash function; a word adds 1 to one counter in each row. A word's count is the smallest of its d counters. Other words sharing a counter can only add to it, so the estimate is never too low; the minimum over rows removes most of the excess. Errors are small next to a common word's count and huge next to a rare word's.

**Trending.** A word that is always common (water, road) is not news. A word is trending when it is common enough to matter and much commoner than its usual rate, for example more than twice its average over the last 24 hours.

*Diagram: A count is the smallest of its counters: it can be too high, never too low (a 2 × 5 Count-Min Sketch after three words · the worked example)*

### 54.4 Worked example

A sketch of 2 rows by 5 counters. Suppose the hashes put water in counters 0 and 2, flood in 3 and 2, and pipe in 3 and 4. After water 7 times, flood 2 times and pipe 3 times:

| Word | Row 1 counter | Row 2 counter | Estimate | True |
| --- | --- | --- | --- | --- |
| water | counter 0 = 7 | counter 2 = 9 | 7 | 7 |
| flood | counter 3 = 5 | counter 2 = 9 | 5 | 2 |
| pipe | counter 3 = 5 | counter 4 = 3 | 3 | 3 |

Flood shares both its counters, so its estimate is too high; pipe shares one but has the other to itself; water's smaller counter is its own. Wider rows mean fewer collisions; more rows mean more chances that one counter is unshared.

### 54.5 Trade-offs in practice

- **Exact or sketched counts.** Exact counts grow with every new word; a sketch is fixed in size and wrong by a bounded amount.
- **Width and depth.** Width sets the size of the error; depth sets how likely the error is to be that small.
- **Floor and ratio.** A low floor catches trends early and also catches noise; a high floor misses small local incidents.
- **Index freshness.** Adding posts to the index at once costs writes; batching makes new posts searchable a little later.

### 54.6 Common mistakes

- **Indexing words as typed.** "Pipe." and "pipe" become different words.
- **Trusting a sketch for rare words.** Their counts are mostly other words' collisions.
- **Calling the most frequent words trends.** They are frequent every hour.
- **Ratio without a floor.** A word seen once, after zero, is infinitely up.

### 54.7 The lab: search, count and spot a trend

**Goal.** Search 48,000 posts by scanning and with an inverted index; count their words exactly and with a Count-Min Sketch; find what is trending in hour 40, when a storm floods part of the city, and in a quiet hour.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch54_city_alerts/alerts_lab.py` in the companion repository. Words follow Zipf's law over a vocabulary of 50,000; people type some words with capitals and punctuation. In hour 40, 15% of posts mention flood, normally a rare word. Random choices use a fixed seed.

The sketch:

```python
class CountMin:
    """d rows of w counters; a word adds 1 to one counter per row and its count is
    the smallest of its d counters, which can only be too high, never too low."""

    def __init__(self, width, depth):
        self.w, self.d = width, depth
        self.rows = [[0] * width for _ in range(depth)]

    def _cols(self, word):
        return [zlib.crc32(f"{r}:{word}".encode()) % self.w for r in range(self.d)]

    def add(self, word, n=1):
        for r, c in enumerate(self._cols(word)):
            self.rows[r][c] += n

    def count(self, word):
        return min(self.rows[r][c] for r, c in enumerate(self._cols(word)))
```

**Steps.**

1. Run `python -m labs.ch54_city_alerts.alerts_lab`.
2. Compare the three searches; compare the sketch's error on common and rare words; compare the two ways of ranking trends in hours 40 and 30.
3. Shrink the sketch: `--width 500 --depth 4`.

**Results to expect.**

| Run | Result |
| --- | --- |
| Part A, scan every post | 169 found; 48,000 posts read |
| Part A, inverted index | 169 found; 6,878 postings read |
| Part A, index without lower-casing | 76 found |
| Part B, exact counts | 33,621 entries |
| Part B, sketch 4 × 2,000 | 8,000 counters; common words +0.98%; rare words +2,474% |
| Part C, hour 40 by count | water, road, power |
| Part C, hour 40 against the last 24 hours | flood, w198, w118 |
| Part C, hour 30 against the last 24 hours | w90, w28, w25 |
| `--width 500 --depth 4` | common words +4.58%; rare words +14,718% |

The index reads a seventh of what a scan reads and finds the same posts; the sketch counts common words to within 1% in a quarter of the space; and ranking against the usual rate surfaces the flood, along with noise that a floor removes (exercise 5).

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can say why the index without lower-casing finds fewer posts.
- [ ] I can explain why rare words are overcounted so badly.
- [ ] I can say why water is not trending.

### 54.8 Exercises and review questions

**Recall**

1. How does an inverted index answer a two-word query?
2. Why is a Count-Min Sketch estimate never too low?
3. What makes a word trending rather than just common?

**Extend the lab**

4. Try sketches of 4 × 500, 4 × 2,000, 4 × 8,000 and 1 × 8,000. How do the errors move?
5. Require at least 30 mentions this hour and at least twice the usual rate. What trends in hours 40 and 30?
6. Compare the postings read for "burst pipe", "water road" and "flood bridge". How big is the whole index?

**Interview question**

7. "Design a city board where residents report problems, staff search the reports, and the council sees emerging incidents as they happen."

### 54.9 Summary and further reading

- Normalise, then index: a query reads posting lists, not posts.
- A Count-Min Sketch counts heavy hitters in fixed space; never trust it for rare items.
- A trend is common enough and much commoner than usual: use a floor and a ratio.

Further reading: Graham Cormode and S. Muthukrishnan, "An Improved Data Stream Summary: The Count-Min Sketch and its Applications", Journal of Algorithms 55(1), 2005. Christopher Manning, Prabhakar Raghavan and Hinrich Schütze, *Introduction to Information Retrieval*, Cambridge University Press, 2008 (inverted indexes and tokenisation).

## Chapter 55: An online shop's back-to-school flash sale

*Needs: Chapters 37, 44 and 51. Time: about 1.5 hours to read, 1 hour for the lab.*

### 55.1 The problem

The week before term starts, an online shop announces 500 school bags at half price from 08:00. Thousands of parents open the app at 07:59 and press Buy in the same second. The shop must not promise more bags than it has, must not lock bags away in carts that parents abandon, and must not charge a parent's mobile-money wallet for a bag that will never arrive, or charge it twice.

Inventory under contention, holds that expire and a checkout that spans three systems (stock, payment, delivery) are the heart of any flash sale.

### 55.2 Learning goals

By the end of this chapter you will be able to:

- show how read-then-write oversells and fix it with an atomic conditional update;
- choose how long a cart may hold an item;
- design a checkout as a saga with compensating steps;
- make payment retries safe with an idempotency key;
- order a saga's steps to minimise compensation.

### 55.3 Core ideas

**Lost updates.** A buyer's request reads the stock, decides there is a bag and writes back one less. If another request read the same stock in between, one write overwrites the other and two buyers get one bag. The check and the decrement must be one atomic step: `UPDATE stock SET n = n - 1 WHERE item = ? AND n > 0`, then see whether a row changed.

**Holds that expire.** Putting a bag in a cart holds it so that the buyer can pay. A hold that never ends locks bags in abandoned carts; one that ends before a normal payment completes refuses paying customers.

**Sagas.** Checkout spans stock, the mobile-money provider and the delivery service; no single transaction covers them. A saga runs the steps one at a time and gives each a compensating step. When a step fails, the compensations of the steps already done run in reverse order.

*Diagram: Each checkout step has an undo; a failure runs the undos backwards (checkout saga · three steps and their compensations)*

**Idempotent retries.** A payment request can time out after the money has moved. Retrying with the same idempotency key lets the provider recognise the retry and not charge again (Chapter 44).

### 55.4 Worked example

Two bags left; three buyers A, B and C read the stock 1 ms apart and write 5 ms after reading.

| Time (ms) | Read-then-write | Conditional update |
| --- | --- | --- |
| 0, 1, 2 | A, B and C each read 2 | A, B and C each read 2 |
| 5 | A writes 2 − 1 = 1 | A: 2 > 0, so 2 → 1 |
| 6 | B writes 2 − 1 = 1 | B: 1 > 0, so 1 → 0 |
| 7 | C writes 2 − 1 = 1 | C: 0, refused |
| Result | 3 bags promised; stock shows 1 | 2 bags promised; stock shows 0 |

Read-then-write promised three bags and still shows one left. The conditional update checks the stock as it is at the moment of writing.

### 55.5 Trade-offs in practice

- **Atomic update or lock.** A conditional update is short; a lock held during payment would serialise every buyer.
- **Hold length.** Long enough for the slowest normal payment; any longer keeps abandoned bags off sale.
- **Orchestrated or choreographed saga.** One orchestrator that calls each step is easy to follow and to resume; services reacting to each other's events have no centre but are harder to trace.
- **Step order.** Put the step most likely to fail and cheapest to undo first.

### 55.6 Common mistakes

- **Checking stock in the app, then writing.** The gap between them oversells.
- **Holds without expiry.** The sale ends with bags in abandoned carts.
- **Charging before reserving.** Every buyer after the last bag needs a refund.
- **Retrying payments without a key.** A lost reply becomes a double charge.

### 55.7 The lab: sell 500 bags safely

**Goal.** Sell 500 bags to 20,000 buyers in the first second with read-then-write and with a conditional update; hold bags in carts with no expiry and with expiring holds; run 10,000 checkouts with and without a saga and with and without idempotent retries.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch55_flash_sale/sale_lab.py` in the companion repository. Part A replays reads and writes in time order; in Part B 30% of carts are abandoned and payers take 2 to 8 minutes; in Part C 10% of payments are refused, 2% time out after charging and 3% of orders find no delivery slot. Random choices use a fixed seed.

The stock in Part A:

```python
def sell(stock=500, buyers=20_000, window_ms=1000, work_ms=5, method="read-then-write", seed=55):
    """Each buyer reads the stock when they arrive and writes it `work_ms` later.
    'read-then-write' writes (what I read - 1) if I read more than 0;
    'conditional' does UPDATE stock SET n = n - 1 WHERE n > 0 at write time.
    Returns (bags promised to buyers, stock shown at the end)."""
    rng = random.Random(seed)
    arrivals = sorted(rng.uniform(0, window_ms) for _ in range(buyers))
    events = []                                         # (time, kind, buyer)
    for i, t in enumerate(arrivals):
        events.append((t, 0, i))                        # read
        events.append((t + work_ms, 1, i))              # write
    events.sort()
    n, read, sold = stock, {}, 0
    for _, kind, i in events:
        if kind == 0:
            read[i] = n
        elif method == "read-then-write":
            if read[i] > 0:
                n = read[i] - 1                          # overwrites whatever others wrote meanwhile
                sold += 1
        else:
            if n > 0:
                n -= 1
                sold += 1
    return sold, n
```

**Steps.**

1. Run `python -m labs.ch55_flash_sale.sale_lab`.
2. Compare bags promised in Part A; bags sold, buyers turned away and late payments in Part B; bad end states in Part C.
3. Fewer buyers and a shorter hold: `--buyers 1000 --hold-min 5`.

**Results to expect.**

| Run | Result |
| --- | --- |
| Part A, read-then-write | 20,000 bags promised; stock shows 301 |
| Part A, conditional update | 500 promised; stock shows 0 |
| Part B, holds never end | 355 sold; 1,500 told sold out |
| Part B, 10-minute hold | 500 sold; 1,294 told sold out; 0 late payments |
| Part B, 3-minute hold | 216 sold; 1,203 payments too late |
| Part C, no compensation | 1,229 bags stuck; 244 charged without an order; 226 charged twice |
| Part C, saga, plain retry | 0 stuck; 0 without an order; 226 charged twice |
| Part C, saga, idempotent retry | 0; 0; 0 |
| `--buyers 1000 --hold-min 5` | read-then-write: 1,000 promised; 5-minute hold: 489 sold, 492 too late |

Every read-then-write buyer was promised a bag; the conditional update promised exactly 500. A hold must outlast payment but not much longer. The saga leaves nothing stuck, and only the idempotency key stops double charges.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can trace the worked example for read-then-write.
- [ ] I can say why holds that never end sell fewer bags.
- [ ] I can say which bad state the saga fixes and which the key fixes.

### 55.8 Exercises and review questions

**Recall**

1. What is a lost update, and what one statement prevents it for stock?
2. Why must a cart hold expire, and how long should it last?
3. What is a saga, and what happens when its third step fails?

**Extend the lab**

4. How small a gap between read and write still oversells? Try 0.1 ms and 1 ms with 20,000 buyers, and 5 ms with 600 buyers over a minute.
5. Try holds of 5, 8, 10, 15 and 30 minutes. Which sells most?
6. With 2,000 checkouts for 500 bags, compare reserving then charging with charging then reserving. How many refunds does each need?

**Interview question**

7. "Design the checkout for a flash sale of 500 discounted items to tens of thousands of buyers paying by mobile money."

### 55.9 Summary and further reading

- Decrement stock with one atomic conditional update.
- Hold items for as long as payment takes, then release them.
- Run checkout as a saga with compensations, and retry payments with an idempotency key.

Further reading: Hector Garcia-Molina and Kenneth Salem, "Sagas", SIGMOD 1987 (long-lived transactions as steps with compensations). Chapter 44 covers idempotency keys and the outbox pattern.

## Chapter 56: A streaming service for local films

*Needs: Chapters 40, 45 and 49. Time: about 1.5 hours to read, 1 hour for the lab.*

### 56.1 The problem

A service streams films made in the region: dramas, comedies and series in five languages. Viewers in each region mostly watch films in their own language, and every week a few new releases take a large share of views. Carrying every stream from one central origin across the backbone at 21:00 is slow and expensive, so the service places servers inside internet providers in each region, with room for a tenth of the catalogue.

Two decisions shape the service: what to put on each region's servers before tomorrow's viewers arrive, and which of a city's servers each viewer should use.

### 56.2 Learning goals

By the end of this chapter you will be able to:

- fill edge servers overnight from a forecast instead of on demand;
- show why a forecast needs known future events, such as releases;
- steer viewers to a server that has the film and has room;
- decide which films to copy to every server and which to split;
- compare off-peak and peak-time copying.

### 56.3 Core ideas

**Predictive fill.** At night the links into each provider are idle. The service decides which films a region will watch tomorrow, using yesterday's regional views plus scheduled releases, and copies them to the region's servers then. On-demand caching copies a film on its first miss instead, at peak time, and evicts something that may be wanted again.

**Steering.** When a viewer presses play, a steering service returns a server that has the film and spare capacity, preferring one close to the viewer; the player falls back to others, then to the origin.

**Hot set and long tail.** Servers in one city can hold the same films (simple, but the city then has only 300 films) or different ones (more films, but a hit film's viewers all land on one server). Copying the few films that would overload a server to every server and splitting the rest gets most of both.

*Diagram: Copy the few hottest films to every server; split the rest (steering in one city · four servers, a shared hot set and a split long tail)*

### 56.4 Worked example

How much load does the most popular film bring, if the 1,200 most watched films are split across 4 servers by hash, with 3,600 streams in the city?

| Quantity | Value |
| --- | --- |
| The top film's expected streams | 967 of 3,600 |
| The next four films | 242, 107, 97 and 69 |
| Expected streams on the server that holds the top film | 1,733 |
| Expected streams on the other three | 432, 444 and 775 |
| Capacity per server | 1,000 |

The server with the top film is asked for 733 more streams than it can carry while the others have room (the lab's expected\_load function computes these figures). Put the top film on every server and its 967 streams spread over all four.

### 56.5 Trade-offs in practice

- **Forecast or react.** A forecast fills at night and can include releases; reacting needs no forecast but copies at peak.
- **Replicate or split.** Copies everywhere spread load; splitting stores more distinct films.
- **Steering precision.** Steering on live load needs fresh reports from every server; steering on location alone is simple and overloads.
- **Disk or forecast.** A better forecast can be worth as much as a bigger disk.

### 56.6 Common mistakes

- **Filling from yesterday only.** Tomorrow's releases are missing.
- **National top lists for regional servers.** Each region watches its own languages.
- **Steering to the nearest server only.** It fills while others idle.
- **Splitting the hottest films.** One server carries a hit alone.

### 56.7 The lab: fill the servers and steer viewers

**Goal.** Fill a region's servers four ways and measure the share of tomorrow's views they serve; steer 3,600 concurrent streams in a city with four servers four ways and count the streams sent to the origin.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch56_film_streaming/film_lab.py` in the companion repository. 3,000 films in 5 languages; each region watches its own language five times as much; 10 releases take a quarter of tomorrow's views. Each server holds 300 films and 1,000 streams. Random choices use a fixed seed.

The steering loop:

```python
    load = [0] * servers
    to_origin = 0
    for _ in range(streams):
        film = rng.choices(range(FILMS), weights=weights)[0]
        home = rng.choices(range(servers), weights=near)[0]
        have = [s for s in range(servers) if film in holds[s]]
        if policy == "nearest":
            choice = home if film in holds[home] and load[home] < slots else None
        else:
            free = [s for s in have if load[s] < slots]
            choice = min(free, key=lambda s: (load[s], s != home)) if free else None
        if choice is None:
            to_origin += 1
        else:
            load[choice] += 1
    return to_origin, len(set().union(*holds))
```

**Steps.**

1. Run `python -m labs.ch56_film_streaming.film_lab`.
2. Compare the four fills, then the four ways of placing films and steering viewers.
3. Double the servers' disks and lower the load: `--capacity 600 --streams 3000`.

**Results to expect.**

| Run | Result |
| --- | --- |
| Part A, on-demand caching | 74.8% of views served locally |
| Part A, yesterday's national top 300 | 54.6% |
| Part A, yesterday's regional top 300 | 57.1% |
| Part A, regional top 290 + 10 releases | 81.8% |
| Part B, nearest server, same 300 films | 851 streams to the origin; 300 films in the city |
| Part B, least-loaded server, same 300 films | 690; 300 films |
| Part B, 1,200 films split by hash | 900; 1,200 films |
| Part B, top 60 everywhere + the rest split | 259; 1,020 films |
| `--capacity 600 --streams 3000` | regional + releases 87.9%; hot set + split: 53 to the origin, 2,220 films |

Releases make the difference in Part A: without them, a forecast is worse than reacting. In Part B, the hot set plus split sends under two-fifths as many streams to the origin as the best same-everywhere layout, with more than three times the films.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can say why the national top 300 does worst.
- [ ] I can explain why splitting all films by hash sends more streams to the origin than keeping the same films everywhere.
- [ ] I can say what on-demand caching costs that the hit rate does not show.

### 56.8 Exercises and review questions

**Recall**

1. What is predictive fill, and when does it run?
2. Why does a film missing from a region's servers cost more than a local one?
3. What does a steering service choose, and from what?

**Extend the lab**

4. Try servers that hold 150, 300 and 600 films. How do on-demand caching and the regional fill compare?
5. Copy the top 20, 60 or 150 films to every server. Which sends fewest streams to the origin?
6. How many GB does the overnight fill copy, against the GB on-demand caching copies at peak time?

**Interview question**

7. "Design a film-streaming service for viewers across several regions, with servers inside internet providers."

### 56.9 Summary and further reading

- Fill regional servers overnight from regional views plus known releases.
- Steer each viewer to a server that has the film and room, not just the nearest.
- Replicate the few films that would overload one server; split the long tail.

Further reading: Erik Nygren, Ramesh Sitaraman and Jennifer Sun, "The Akamai Network: A Platform for High-Performance Internet Applications", ACM SIGOPS Operating Systems Review 44(3), 2010 (mapping users to servers). Chapter 40 covers caches, shields and revalidation.

## Chapter 57: Booking guesthouses near national parks

*Needs: Chapters 12, 22 and 55. Time: about 1.5 hours to read, 1 hour for the lab.*

### 57.1 The problem

Family-run guesthouses near the national parks have a few rooms each and little time for paperwork. A booking site lists them; visitors search a park area for rooms free on their dates and book one to four nights. In the dry season the most popular weeks sell out within seconds of opening, many visitors search at once, and some who book never arrive.

The site must never sell one room-night twice, must not leave nights held by bookings that failed halfway, must answer searches over thousands of rooms quickly, and must decide whether to accept a few more bookings than rooms.

### 57.2 Learning goals

By the end of this chapter you will be able to:

- prevent double booking with a unique key on room and night;
- show why a multi-night booking must be one transaction;
- search availability with bitmaps, one operation per room;
- find every possible stay in a room's year with shifts and ORs;
- choose how far to overbook from no-show rates and costs.

### 57.3 Core ideas

**One row per room-night.** Store availability as rows keyed by (room, night) with a unique constraint. A second insert for the same room-night fails instead of silently overwriting.

**All nights or none.** A three-night booking inserts three rows. If the third clashes, the first two must be undone; inserting them in one transaction does that automatically. Inserting them one at a time leaves orphan nights that block other guests.

*Diagram: Take all of a booking's nights at once, or none (two bookings for one room · night by night against one transaction)*

**Availability bitmaps.** For search, keep one bit per room per night (1 = taken). A stay is free when the room's bitmap AND a mask of the stay's nights is zero. A year for 12,000 rooms fits in about half a megabyte.

**Overbooking.** If a tenth of guests never arrive, a full house leaves rooms empty. Accepting a few more bookings fills them, at the risk of turning away a guest who arrives to no room.

### 57.4 Worked example

A room's bitmap for nights 0 to 7, night 0 on the right; nights 1, 2 and 6 are taken.

|  | Night 7 … 0 | Result |
| --- | --- | --- |
| Room | 0100 0110 |  |
| Stay, nights 3 to 5 | 0011 1000 |  |
| Room AND stay | 0000 0000 | zero: free |
| Stay, nights 5 to 7 | 1110 0000 |  |
| Room AND stay | 0100 0000 | not zero: night 6 is taken |

The mask for k nights from night f is ((1 << k) − 1) << f; one AND answers for the whole stay.

### 57.5 Trade-offs in practice

- **Rows or bitmaps.** Rows with a unique key are the truth; bitmaps are a fast copy for search, rebuilt from booking events and re-checked at booking time.
- **Holding or refusing.** A hold during payment avoids losing the room but blocks it; refusing a clashing request and retrying another room is simpler.
- **Overbooking.** Fewer empty rooms against angry guests; set it from the measured no-show rate.
- **One site or many.** Guesthouses list on several sites; without a shared calendar, two sites can sell the same night.

### 57.6 Common mistakes

- **Checking availability, then inserting.** The gap sells nights twice.
- **Inserting nights one by one.** A clash leaves orphans.
- **Searching the booking table for every query.** Thousands of rooms times every booking.
- **Overbooking by a fixed number.** The right number depends on the no-show rate and the costs.

### 57.7 The lab: book, search and overbook

**Goal.** Take 1,000 booking requests for 10 rooms within one second three ways; search 1,800 rooms for a 3-night stay by booking lists and by bitmaps; compute empty rooms and turned-away guests for 20, 22 and 24 bookings on 20 rooms.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch57_guesthouse_booking/booking_lab.py` in the companion repository. In Part A each request reads availability and writes 5 ms later. Part B's rooms are about 60% booked over a year. Part C's figures are exact expectations. Random choices use a fixed seed.

The two searches:

```python
def search(lists, bitmaps, first, k, room_ids, method):
    """Rooms free for k nights from `first`. Returns (free rooms, comparisons)."""
    free, work = [], 0
    if method == "list":
        last = first + k - 1
        for r in room_ids:
            ok = True
            for a, b in lists[r]:
                work += 1
                if a <= last and b >= first:
                    ok = False
                    break
            if ok:
                free.append(r)
    else:
        mask = ((1 << k) - 1) << first
        for r in room_ids:
            work += 1
            if bitmaps[r] & mask == 0:
                free.append(r)
    return free, work
```

**Steps.**

1. Run `python -m labs.ch57_guesthouse_booking.booking_lab`.
2. Compare doubles, orphans and bookings in Part A; free rooms and comparisons in Part B; empty rooms and turned-away guests in Part C.
3. Triple the requests and double the no-shows: `--requests 3000 --no-show 0.2`.

**Results to expect.**

| Run | Result |
| --- | --- |
| Part A, check then insert | 157 bookings; 90 room-nights sold twice |
| Part A, night by night | 116 bookings; 17 orphan room-nights |
| Part A, one transaction | 123 bookings; no doubles, no orphans |
| Part B, booking lists | 277 rooms free; 107,345 comparisons |
| Part B, bitmaps | 277 rooms free; 1,800 comparisons; 535 KB for 12,000 rooms |
| Part C, 20 / 22 / 24 bookings | empty 2.00 / 0.64 / 0.12; turned away 0.00 / 0.44 / 1.72 |
| `--requests 3000 --no-show 0.2` | 247 sold twice; 49 orphans; 134 clean bookings; 24 bookings: 1.22 empty, 0.42 turned away |

Only the transaction is both safe and clean; bitmaps answer the search with 60 times fewer comparisons; and two extra bookings on 20 rooms cut empty rooms by two-thirds at the cost of turning away fewer than one guest in two nights.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can trace how an orphan night is left behind.
- [ ] I can work the bitmap example by hand.
- [ ] I can say why 24 bookings is too many at 10% no-shows.

### 57.8 Exercises and review questions

**Recall**

1. How does a unique key prevent double booking?
2. Why must a multi-night booking be one transaction?
3. How does a bitmap answer "is this room free for these nights?"

**Extend the lab**

4. When a transaction is refused, read again and try another free room. How many more bookings are made?
5. Find every night a 3-night stay could start in each of 1,800 rooms by shifting and ORing bitmaps. How many steps, against checking night by night?
6. An empty room costs 60 and a turned-away guest 150. How many bookings should 20 rooms accept at 10% and at 20% no-shows?

**Interview question**

7. "Design a booking site for small guesthouses near national parks that never double-books a room."

### 57.9 Summary and further reading

- Key availability by (room, night) and take a booking's nights in one transaction.
- Search with bitmaps; book against the rows.
- Overbook from measured no-shows and the costs of each kind of mistake.

Further reading: Jim Gray and Andreas Reuter, *Transaction Processing: Concepts and Techniques*, Morgan Kaufmann, 1992 (atomic transactions). Chapter 55 covers holds that expire and checkout sagas.

## Chapter 58: A coding-practice judge for university courses

*Needs: Chapters 26 and 37. Time: about 1.5 hours to read, 1 hour for the lab.*

### 58.1 The problem

A computer science department wants students to practise programming between lectures. Lecturers post small problems with hidden tests; students submit programs and get a verdict within seconds. The night before an assignment is due, hundreds of students submit at once, and a few resubmit again and again.

Every submission is code written by someone else, run on the department's machines. Some loop forever, some eat all the memory, some print without end, and the occasional clever one goes looking for the expected answers. The judge must give a fair verdict to all of them and keep the queue moving.

### 58.2 Learning goals

By the end of this chapter you will be able to:

- name the verdicts a judge returns and what causes each;
- limit a program's time, memory and output with operating-system limits;
- keep hidden tests out of a submission's reach;
- explain why process limits are not a full sandbox;
- protect a queue from one heavy user with fair share and rate limits.

### 58.3 Core ideas

**Verdicts.** Accepted: every test's output matches. Wrong Answer: some output differs. Time Limit Exceeded: the program ran too long. Runtime Error: it crashed, or a limit stopped it. Many judges add Memory Limit and Output Limit Exceeded.

**Limits.** The operating system can cap a process's CPU time, address space and file size before it starts (`setrlimit` on Unix). The judge also enforces a wall-clock timeout, because a program blocked on input uses no CPU.

**Nothing worth reading.** The program runs in an empty folder and receives its input on standard input; the expected outputs stay with the judge, which compares outside. Process limits do not stop a program from opening other files or the network; production judges run each program in a throwaway container or virtual machine with no network and a read-only file system.

*Diagram: The program sees its input and nothing else; the judge compares outside (a judge worker · tests kept outside, the program inside a sandbox with limits)*

**Fair share.** Taking runs first come, first served lets one student's many resubmissions delay everyone else. Taking the next run from the student with the fewest runs waiting, and limiting each student to a run a minute, keeps the queue fair.

### 58.4 Worked example

How many workers does the last quarter-hour before the deadline need? 300 students submit 3 runs each, at times before the deadline that are exponential with a mean of 15 minutes; one student adds 200 runs; each run takes 6 s.

| Quantity | Value |
| --- | --- |
| Share of runs in the last 15 minutes | 1 − e^(−1) = 0.632 |
| Runs in the last 15 minutes | 300 × 3 × 0.632 + 200 ≈ 769 |
| Worker-seconds needed | 769 × 6 ≈ 4,613 |
| Workers needed to keep up | 4,613 / 900 ≈ 5.1 |

With 4 workers the queue grows for the whole quarter-hour; with 6 it does not (exercise 5).

### 58.5 Trade-offs in practice

- **Process limits or full isolation.** Limits are cheap and stop accidents; only a container or virtual machine stops deliberate mischief.
- **Strict or generous time limits.** Strict limits separate fast from slow algorithms but punish slow machines; set them from the reference solution, measured on the judge.
- **Stop at the first failure.** Faster, and tells the student less about later tests.
- **Fair share or first come.** Fair share protects most students; a heavy user waits longer.

### 58.6 Common mistakes

- **Writing expected outputs where the program can read them.** It prints them back.
- **Only a wall-clock timeout.** Memory and output are not limited.
- **Trusting process limits as a sandbox.** The program can still read files and reach the network.
- **One queue, first come, first served.** One student's resubmissions delay a whole class.

### 58.7 The lab: judge seven programs and a deadline queue

**Goal.** Run seven submissions for one problem under a naive judge and a careful one and compare verdicts; simulate the hour before a deadline with first-come and fair-share queues.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch58_coding_judge/judge_lab.py` in the companion repository. Part A really runs each program in a new process; its limits need Linux (the memory and output rows can differ on macOS, and Windows has no `resource` module). Part B is a simulation with a fixed seed.

The careful judge's limits, set in the child process before the program starts:

```python
def limits(cpu_s, mem_mb, out_bytes):
    def apply():                                       # runs in the child before the program starts
        if resource is not None:
            resource.setrlimit(resource.RLIMIT_CPU, (cpu_s, cpu_s))
            if mem_mb:
                resource.setrlimit(resource.RLIMIT_AS, (mem_mb * 2**20, mem_mb * 2**20))
            resource.setrlimit(resource.RLIMIT_FSIZE, (out_bytes, out_bytes))
    return apply
```

**Steps.**

1. Run `python -m labs.ch58_coding_judge.judge_lab`.
2. Compare the two judges' verdicts on each submission; compare waiting times in the two queues.
3. Double the workers and the heavy resubmitter: `--workers 8 --spammer-runs 500`.

**Results to expect.**

| Run | Result |
| --- | --- |
| correct | Accepted by both |
| skips negatives | Wrong Answer on test 2 from both |
| infinite loop | Time Limit Exceeded on test 1 from both |
| crashes | Runtime Error on test 1 from both |
| eats memory | naive: Wrong Answer on test 1; careful: Runtime Error on test 1 |
| floods output | naive: Runtime Error on test 1; careful: Output Limit Exceeded on test 1 |
| reads the answers | naive: Accepted; careful: Runtime Error on test 1 |
| Part B, first come | other students wait 24 s (median), 286 s (worst) |
| Part B, fair share | other students wait 3 s (median), 299 s (worst) |
| `--workers 8 --spammer-runs 500` | median 0 s; worst 21 s first come, 5 s fair share |

The naive judge gave Accepted to a program that solved nothing, and a misleading verdict to the memory hog and the output flood; only the lab's own safety cap stopped the flood at all. Fair share cuts the typical wait eightfold when workers are short; more workers fix the rest.

**Check your work.**

- [ ] My verdicts match the table (on Linux).
- [ ] I can say how the cheating program got Accepted.
- [ ] I can say why the careful judge still needs a wall-clock timeout.
- [ ] I can explain why the worst wait grows slightly with fair share.

### 58.8 Exercises and review questions

**Recall**

1. Name four verdicts and what causes each.
2. Why is a student's program untrusted code, and what must a judge limit?
3. What does fair share change in the queue?

**Extend the lab**

4. Run all five tests without stopping at the first failure for the program that skips negatives and for one that reads only the first 10 numbers. How many tests does each pass?
5. Try 4, 6 and 8 workers with both queues. When does the queue stop mattering?
6. Limit each student to one run a minute. How long do other students wait?

**Interview question**

7. "Design an online judge for university programming courses that runs untrusted student code safely and gives verdicts within seconds."

### 58.9 Summary and further reading

- Limit time, memory and output; enforce a wall-clock timeout as well.
- Give the program its input and nothing else; compare outside.
- Process limits stop accidents; a throwaway container or VM stops mischief.
- Queue fairly per student, and add workers before deadlines.

Further reading: Szymon Wasik, Maciej Antczak, Jan Badura, Artur Laskowski and Tomasz Sternal, "A Survey on Online Judge Systems and Their Applications", ACM Computing Surveys 51(1), 2018.

## Chapter 59: A publishing platform for community journalists

*Needs: Chapters 40, 51 and 54. Time: about 1.5 hours to read, 1 hour for the lab.*

### 59.1 The problem

A platform helps community reporters (teachers, health workers, youth groups) publish local news: a road finally repaired, a clinic's new opening hours, a school's exam results. Writers draft in the browser and edit their stories many times; editors compare versions before publishing; readers clap for stories they value and get suggestions for related ones.

The platform must keep every revision without storing the whole story each time, must turn writers' text into web pages without letting anyone plant code in readers' browsers, must suggest stories that are actually related, and must stop one enthusiastic reader from deciding what is popular.

### 59.2 Learning goals

By the end of this chapter you will be able to:

- store revisions as differences with periodic full copies;
- render user-written text safely by escaping first and allowing a short list of markup;
- explain why filtering out bad HTML is weaker than escaping everything;
- find related stories with TF-IDF and cosine similarity;
- cap reactions so one reader cannot dominate a ranking.

### 59.3 Core ideas

**Differences and keyframes.** Most edits change a paragraph or two. Storing each revision as the operations that turn the previous one into it (keep these paragraphs, insert those) is small; rebuilding a late revision means applying many of them. A full copy every few revisions bounds the work.

*Diagram: Store a full copy now and then, and differences in between (revision storage · full copies every 10 revisions, differences between)*

**Escape first, then add markup.** A writer's text is untrusted. If the renderer passes HTML through, a story can carry a script that runs in every reader's browser (stored cross-site scripting). Escaping every <, >, & and quote first makes any HTML in the text show as text; the renderer then adds only its own tags, and only http and https links.

**TF-IDF.** A word's weight in a story is how often it appears there times the logarithm of how rare it is across all stories (its inverse document frequency). Words in every story weigh nothing; words specific to a topic weigh a lot. Two stories are related when the cosine of their weight vectors is high.

**Capped applause.** Letting a reader clap many times expresses enthusiasm; capping claps per reader, or counting readers rather than claps, keeps one person from deciding the ranking.

### 59.4 Worked example

Inverse document frequency in the lab's 2,000 stories (idf = ln(2,000 / stories containing the word)):

| Word | Stories containing it | idf |
| --- | --- | --- |
| the | 1,993 | 0.00 |
| council | 1,273 | 0.45 |
| water7 (a water-topic word) | 127 | 2.76 |

A story that says "the" ten times and "water7" once still gets almost all its weight from "water7": counting shared words would match it with every story that says "the".

### 59.5 Trade-offs in practice

- **Keyframe interval.** More full copies cost storage; fewer make old revisions slower to rebuild.
- **Markup language.** A small markup (bold, links, headings) is easy to render safely; accepting HTML means writing or trusting a sanitiser.
- **TF-IDF or embeddings.** TF-IDF is cheap and explainable; learned embeddings also match synonyms and other languages.
- **Claps or readers.** Claps show depth of feeling; readers resist manipulation.

### 59.6 Common mistakes

- **Removing "\<script>" and calling it safe.** Event attributes, javascript: and data: links remain.
- **Escaping after adding markup.** Your own tags are escaped too, or the writer's are not.
- **Comparing stories by shared words.** Common words decide the match.
- **Uncapped claps.** One account can lift any story to the top.

### 59.7 The lab: revisions, safe pages and related stories

**Goal.** Store 50 revisions of a story in full and as differences; render six pieces of writer text, five of them attacks, naively and safely; find related stories for 200 of 2,000 stories by shared words and by TF-IDF.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch59_community_news/news_lab.py` in the companion repository. Differences come from `difflib`; the danger check parses each page with `html.parser`, as a browser would, so escaped text does not count. Stories are short and 60% everyday words. Random choices use a fixed seed.

The safe renderer:

```python
def render_safe(text):
    """Escape every HTML character first, then add only our own tags; links
    only to http and https addresses."""
    text = html.escape(text, quote=True)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)

    def link(m):
        label, url = m.group(1), m.group(2)
        if not re.match(r"https?://", url):
            return label
        return f'<a href="{url}" rel="nofollow noopener">{label}</a>'
    return re.sub(r"\[(.+?)\]\((.+?)\)", link, text)
```

**Steps.**

1. Run `python -m labs.ch59_community_news.news_lab`.
2. Compare the storage of the two ways of keeping revisions; count dangerous pages from each renderer; compare the two ways of finding related stories.
3. Use fewer full copies and fewer queries: `--keyframe-every 25 --queries 50`.

**Results to expect.**

| Run | Result |
| --- | --- |
| Part A, full copy of every revision | 923,980 bytes |
| Part A, differences with a full copy every 10 | 119,343 bytes; 9 differences to rebuild the latest |
| Part B, naive renderer | 5 of 6 pages carry markup the browser would run |
| Part B, safe renderer | 0 of 6; bold and the real link still rendered |
| Part C, shared words | 52.7% of the top 5 on the same topic |
| Part C, TF-IDF cosine | 82.0% |
| `--keyframe-every 25 --queries 50` | 65,035 bytes, 24 differences; 43.6% and 78.0% on topic |

Differences store the history in an eighth of the space; escaping first stops all five attacks while keeping legitimate formatting; and TF-IDF finds related stories far more reliably than counting shared words.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can say which of the six texts the naive renderer let through, and why.
- [ ] I can explain why "the" contributes almost nothing in TF-IDF.
- [ ] I can say what the keyframe interval trades.

### 59.8 Exercises and review questions

**Recall**

1. How are revisions stored as differences, and why keep occasional full copies?
2. Why must a renderer escape writers' text before adding its own markup?
3. What do the TF and the IDF in TF-IDF each measure?

**Extend the lab**

4. Store a full copy every 1, 5, 10, 25 and 50 revisions. How do storage and rebuild cost move?
5. Try three attacks aimed at the safe renderer's own markup: a link that tries to close its quote, a data: link and an svg inside bold text.
6. A superfan claps 5,000 times for the least-read story. Where does it rank by total claps, by claps capped at 50 per reader, and by readers who clapped?

**Interview question**

7. "Design a publishing platform for community journalists with revision history, safe rich text, related stories and reader applause."

### 59.9 Summary and further reading

- Keep revisions as differences with a full copy every few.
- Escape everything the writer typed, then add only your own markup and safe links.
- Weight words by rarity before comparing stories.
- Cap reactions per reader.

Further reading: OWASP, "Cross Site Scripting Prevention Cheat Sheet", cheatsheetseries.owasp.org (output encoding and safe sinks). Gerard Salton and Christopher Buckley, "Term-weighting Approaches in Automatic Text Retrieval", Information Processing & Management 24(5), 1988.

## Chapter 60: A shared editor for district planning documents

*Needs: Chapters 19, 24 and 48. Time: about 2 hours to read, 1 hour for the lab.*

### 60.1 The problem

A district's five-year development plan is written by officers from health, education, works and planning, in the district headquarters and in sub-county offices with patchy internet. They edit the same document at the same time, and some work offline for an afternoon and sync when the connection returns.

The editor must show every officer the same document once all edits have arrived, without locking sections, without losing anyone's work, and without a central server deciding every keystroke for officers who are offline.

### 60.2 Learning goals

By the end of this chapter you will be able to:

- show why applying concurrent edits by position makes copies diverge;
- transform one edit against another so copies converge (OT);
- build a sequence CRDT where characters carry ids and ties are broken by id;
- explain tombstones and why they accumulate;
- choose between OT with a server and a CRDT for offline work.

### 60.3 Core ideas

**Positions move.** An edit says "insert X at 1" or "delete at 3". If another officer edited earlier in the text at the same time, those positions now point at different characters. Applying the remote edit as sent damages the text, and differently on each side.

**Operational transformation.** Before applying a remote edit, rewrite it against each local edit it did not know about: shift it right past an earlier insert, left past an earlier delete; two deletes of the same character become one; two inserts at the same place are ordered by site. With a server that orders all edits, OT is the classic design for live editing.

*Diagram: Transform the other officer's edit before applying it (two concurrent edits to PLAN · as sent and transformed)*

**Sequence CRDTs.** Give every character a unique id (a counter and the site) and say which character it was inserted after. When several characters are inserted after the same one, put the larger id first. Every replica that has seen the same edits builds the same sequence, in whatever order the edits arrived, as long as each site's edits arrive in order. Deleting only marks a character as a tombstone, because later edits may still refer to it.

### 60.4 Worked example

The text is PLAN. Officer 1 inserts X at position 1; at the same moment officer 2 deletes position 3 (the N).

| Step | Officer 1's copy | Officer 2's copy |
| --- | --- | --- |
| Own edit | insert X at 1: PXLAN | delete at 3: PLA |
| Other's edit, as sent | delete at 3: PXLN (removes A) | insert X at 1: PXLA |
| Other's edit, transformed | the insert at 1 came first, so delete at 4: PXLA | the delete was after 1, so unchanged: PXLA |

Applied as sent, the copies end PXLN and PXLA; transformed, both PXLA.

### 60.5 Trade-offs in practice

- **OT or CRDT.** OT keeps operations small and suits a central server; a CRDT merges anywhere, offline included, at the cost of ids and tombstones.
- **Tombstones.** They make merging safe and grow without bound; removing them needs every replica to have seen the delete.
- **Granularity.** Character-level edits merge precisely; paragraph-level edits are cheaper and conflict more.
- **Intent.** Both methods converge, but convergence is not always what both officers meant; comments and highlighted changes help people notice.

### 60.6 Common mistakes

- **Applying remote edits by position.** Copies diverge.
- **Locking whole sections.** An offline officer blocks everyone.
- **Ties broken by arrival order.** Replicas that heard edits in different orders disagree forever.
- **Never collecting tombstones.** The document grows with every delete.

### 60.7 The lab: merge edits by OT and by CRDT

**Goal.** Apply 1,000 pairs of concurrent edits as sent and transformed; run three replicas of a sequence CRDT for 200 rounds with and without the id rule for ties.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch60_shared_editor/editor_lab.py` in the companion repository. Part A edits single characters; Part B has each replica make 5 edits a round and receive the others' edits interleaved, each site's in its own order. Random choices use a fixed seed.

The transformation:

```python
def transform(a, b):
    """Rewrite op a so that it has the same effect after op b has been applied."""
    if a is None:
        return None
    if a[0] == "ins":
        _, pa, ch, sa = a
        if b[0] == "ins":
            _, pb, _, sb = b
            if pb < pa or (pb == pa and sb < sa):       # b went in before a: shift right
                return ("ins", pa + 1, ch, sa)
            return a
        _, pb = b[:2]
        return ("ins", pa - 1, ch, sa) if pb < pa else a
    _, pa = a[:2]
    if b[0] == "ins":
        _, pb, _, _ = b
        return ("del", pa + 1) if pb <= pa else a
    _, pb = b[:2]
    if pb == pa:
        return None                                    # both deleted the same character
    return ("del", pa - 1) if pb < pa else a
```

**Steps.**

1. Run `python -m labs.ch60_shared_editor.editor_lab`.
2. Compare the pairs that end different with and without transformation; compare the rounds that end in disagreement with and without the id rule.
3. Fewer pairs, more replicas: `--pairs 300 --replicas 5`.

**Results to expect.**

| Run | Result |
| --- | --- |
| Part A, apply as sent | 853 of 1,000 pairs end with different text |
| Part A, transform first | 0 |
| Part B, new character straight after its neighbour | replicas disagree after all 200 rounds |
| Part B, siblings ordered by id | replicas agree after every round |
| Part B, the document | 1,242 visible characters; 876 tombstones; 2,118 ids kept |
| `--pairs 300 --replicas 5` | 250 of 300 differ as sent, 0 transformed; 5 replicas agree; 2,031 visible, 1,479 tombstones |

Almost every concurrent pair needs transforming, and a CRDT without a deterministic rule for ties never converges. With the rule, any number of replicas agree, carrying tombstones nearly as numerous as the text.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can work the PLAN example by hand.
- [ ] I can say why arrival order cannot break ties.
- [ ] I can say why tombstones cannot simply be deleted.

### 60.8 Exercises and review questions

**Recall**

1. How does OT rewrite a remote insert or delete?
2. How does a sequence CRDT place a character so that every replica agrees?
3. What is a tombstone, and why is it kept?

**Extend the lab**

4. Which kinds of concurrent pair (insert/insert, insert/delete, delete/delete) diverge without transformation, and how often?
5. After 200 rounds, compare visible characters and tombstones when 30% and 50% of edits are deletes.
6. Take one replica offline for 50 rounds while all three keep editing. Do they agree after it reconnects, and how many edits does it exchange?

**Interview question**

7. "Design a collaborative editor for planning documents used by officers who are sometimes offline for hours."

### 60.9 Summary and further reading

- Concurrent edits by position must be transformed, or carry ids.
- OT suits live editing through a server; a CRDT merges anywhere, including after a long time offline.
- Break ties by id, never by arrival order; collect tombstones only when every replica has seen them.

Further reading: C. A. Ellis and S. J. Gibbs, "Concurrency Control in Groupware Systems", SIGMOD 1989 (operational transformation). Hyun-Gul Roh, Myeongjae Jeon, Jin-Soo Kim and Joonwon Lee, "Replicated Abstract Data Types: Building Blocks for Collaborative Applications", Journal of Parallel and Distributed Computing 71(3), 2011 (RGA). Marc Shapiro, Nuno Preguiça, Carlos Baquero and Marek Zawirski, "Conflict-free Replicated Data Types", SSS 2011.

## Chapter 61: File sync for clinics with poor connectivity

*Needs: Chapters 20, 43 and 49. Time: about 1.5 hours to read, 1 hour for the lab.*

### 61.1 The problem

Health centres in a district keep their registers, monthly reports and scanned forms in shared folders. Each centre's folders sync to the district office over a slow, metered link that drops several times a day. Records officers edit a 2 MB register by adding a few lines, and every centre holds a copy of the same national guidelines. Staff move between centres, and patients' files must be open only to the staff who care for them.

The sync service must send as little as possible after a small edit, store shared content once, and change who can open thousands of files reliably when one person's role changes.

### 61.2 Learning goals

By the end of this chapter you will be able to:

- explain why fixed-size chunks upload almost everything after an insert;
- split files at content-defined boundaries with a rolling hash;
- deduplicate chunks across files and sites by their hashes;
- compare copying permissions onto files with inheriting them from folders;
- combine inherited allow rules with an explicit deny.

### 61.3 Core ideas

**Chunks and hashes.** The client splits each file into chunks and hashes each one. It sends the list of hashes; the server answers with the hashes it lacks, and only those chunks travel.

**Content-defined boundaries.** If chunks are cut every 8 KB, inserting 100 bytes shifts every later chunk, and none of them match any more. If chunks end wherever a rolling hash of the last few bytes matches a pattern, boundaries move with the content: only the chunk with the insert changes.

*Diagram: Cut where the content says, and an insert changes one chunk (fixed and content-defined chunks before and after an insert)*

**Inherited permissions.** Rules live on folders (allow this group, deny that person); a file's access comes from the nearest rule on the way up. Changing a folder's rule changes access for everything below at once. Copying rules onto every file makes checks one lookup, but every change becomes a job over thousands of files, and a job that stops half way leaves access wrong.

### 61.4 Worked example

Insert 100 bytes at offset 10,000 of a 2,000,000-byte file cut into fixed 8,192-byte chunks.

| Chunk | Bytes before | After the insert |
| --- | --- | --- |
| 1 | 0 to 8,191 | unchanged: on the server |
| 2 | 8,192 to 16,383 | holds the insert: new |
| 3 onwards | 16,384 onwards | every byte 100 places later: none match |
| To upload |  | 2,000,100 − 8,192 = 1,991,908 bytes |

With content-defined chunks, the chunk holding the insert changes and the boundary after it is found again by the content: the lab uploads 15,017 bytes.

### 61.5 Trade-offs in practice

- **Chunk size.** Smaller chunks send less after an edit but make longer chunk lists for every file and every sync.
- **Deduplication.** Storing chunks once saves storage across sites; deleting a file means counting which chunks are still referenced.
- **Inherited or copied permissions.** Inheritance makes changes atomic and checks a short walk; copies make checks one lookup and changes a risky job.
- **Offline conflicts.** Two centres editing the same file offline produce two versions; merging spreadsheets automatically is rarely safe.

### 61.6 Common mistakes

- **Fixed offsets for chunks.** One insert re-uploads the file.
- **Whole-file sync on metered links.** A one-line edit costs the whole file.
- **Copying permissions onto files.** A failed update leaves former staff with access.
- **No deny rule.** A confidential folder inherits the clinic's allow.

### 61.7 The lab: chunk a register and revoke access

**Goal.** Insert 100 bytes into a 2 MB register and measure what fixed and content-defined chunks must upload; revoke a nurse's access to a clinic's 1,000 files with copied and with inherited permissions, when the copy job stops at 60%.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch61_clinic_sync/sync_lab.py` in the companion repository. Chunks are hashed with SHA-256; the rolling hash is a gear hash with a seeded table. The folder tree has 20 clinics, 5 departments, 50 patients and 4 files per patient.

The content-defined chunker:

```python
def cdc_chunks(data, mask_bits=13, min_size=2048, max_size=65536):
    """Content-defined chunking with a gear rolling hash: a chunk ends where the
    hash of the last bytes has its low `mask_bits` bits all zero (about every
    8 KB), so boundaries move with the content, not with offsets."""
    mask = (1 << mask_bits) - 1
    chunks, start, h = [], 0, 0
    for i, b in enumerate(data):
        h = ((h << 1) + GEAR[b]) & 0xFFFFFFFF
        length = i + 1 - start
        if (length >= min_size and h & mask == 0) or length >= max_size:
            chunks.append(data[start:i + 1])
            start, h = i + 1, 0
    if start < len(data):
        chunks.append(data[start:])
    return chunks
```

**Steps.**

1. Run `python -m labs.ch61_clinic_sync.sync_lab`.
2. Compare bytes to upload for the two chunkers; compare records changed, files still open and lookups for the two permission models.
3. Insert more and let the copy job get further: `--insert 5000 --failure-after 0.9`.

**Results to expect.**

| Run | Result |
| --- | --- |
| Part A, fixed 8 KB chunks | upload 1,991,908 of 2,000,100 bytes |
| Part A, content-defined chunks | upload 15,017 bytes |
| Part B, copied permissions | 600 records changed; 400 files still open to the nurse; 10,000 lookups |
| Part B, inherited permissions | 1 record changed; 0 files still open; 50,000 lookups |
| `--insert 5000 --failure-after 0.9` | fixed 1,996,808 bytes; content-defined 19,917; copied: 100 files still open |

Content-defined chunks send less than 1% of what fixed chunks send after the same edit. Inheritance turns a thousand-file job that can fail half way into one change, for the price of walking five folders per check, which a cache makes cheap.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can work out the fixed-chunk upload by hand.
- [ ] I can say why content-defined boundaries survive an insert.
- [ ] I can say how the nurse keeps access to 400 files.

### 61.8 Exercises and review questions

**Recall**

1. How does content-defined chunking decide where a chunk ends?
2. How do chunk hashes save upload and storage?
3. How are inherited permissions evaluated, and what does a change cost?

**Extend the lab**

4. Try average chunks of about 2, 8 and 32 KB. What does the edit cost, and how long are the chunk lists?
5. Twenty clinics hold the same 1 MB guideline with their own name stamped on the first page. How much does the district store as whole files, fixed chunks and content-defined chunks?
6. Add a deny rule for the nurse on one confidential patient folder in clinic 4, where the nurse is allowed. Which files can the nurse open?

**Interview question**

7. "Design file sync for health centres on slow, metered links, with patient files that only the right staff may open."

### 61.9 Summary and further reading

- Cut chunks where the content says; upload only chunks the server lacks.
- Deduplicate by chunk hash across files and sites.
- Keep permissions on folders and inherit them, with explicit deny for exceptions.

Further reading: Athicha Muthitacharoen, Benjie Chen and David Mazières, "A Low-bandwidth Network File System", SOSP 2001. Wen Xia and others, "FastCDC: a Fast and Efficient Content-Defined Chunking Approach for Data Deduplication", USENIX ATC 2016.

## Chapter 62: A route planner for motorcycle-taxi deliveries

*Needs: Chapters 4 and 52. Time: about 1.5 hours to read, 1 hour for the lab.*

### 62.1 The problem

A delivery service uses motorcycle taxis to carry parcels across a city: documents to offices, medicine to homes, spare parts to garages. Riders use cheap phones with little data. The app must show a map without downloading the whole city every day, find the fastest route through streets whose speeds range from a fast main road to a crowded market lane, and change the route when a road ahead jams.

The chapter covers the three pieces under every routing app: map tiles, shortest paths on a road graph, and rerouting.

### 62.2 Learning goals

By the end of this chapter you will be able to:

- compute which map tiles cover an area at a zoom level, and what they cost;
- find the fastest route with Dijkstra's algorithm;
- speed it up with A\* and an admissible estimate;
- show what an overestimating estimate does;
- decide when rerouting is worth it.

### 62.3 Core ideas

**Tiles.** The world map is cut into square tiles: 1 at zoom 0, 4 at zoom 1, 4^z at zoom z. A tile's x comes from longitude, its y from latitude through the Web Mercator projection. A phone fetches only the tiles on screen, and can keep a city's tiles for offline use.

**Dijkstra.** Treat junctions as nodes and street segments as edges weighted by travel time. Repeatedly take the junction with the smallest time from the start and relax its neighbours; when the goal comes off the queue, its time is the fastest.

**A\* search.** Order the queue by time so far plus an estimate of the time left. If the estimate never exceeds the true time (straight-line distance at the fastest possible speed), A\* still finds the fastest route but explores far fewer junctions. If it can exceed it, A\* may stop with a slower route.

*Diagram: A good estimate explores less and still finds the fastest route (what Dijkstra and A\* explore · with an honest and an overestimating heuristic)*

**Rerouting.** Live speeds change: a lorry blocks a lane, a market day fills a street. When the road ahead slows, search again from where the rider is, and suggest the new route if it saves enough to be worth turning.

### 62.4 Worked example

The tile at zoom 15 for a point at latitude 0.3136, longitude 32.5811 (n = 2^15 = 32,768 tiles across):

| Step | Value |
| --- | --- |
| x = (longitude + 180) / 360 × n | 212.5811 / 360 × 32,768 = 19,349.6 → 19349 |
| y = (1 − asinh(tan(latitude)) / π) / 2 × n | (1 − 0.00547 / π) / 2 × 32,768 = 16,355.5 → 16355 |
| Tile | zoom 15, x 19349, y 16355 |

Near the equator a zoom-15 tile is about 1.2 km across, so a 28 km by 33 km city needs 644 of them.

### 62.5 Trade-offs in practice

- **Zoom levels offline.** Each zoom costs four times the last; keep high zoom only where riders need detail.
- **Estimate strength.** A higher admissible estimate explores less; a too-high one returns slower routes.
- **Live speeds.** Fresh speeds make better routes but need location reports from many riders and a graph that updates.
- **Reroute threshold.** Rerouting for tiny gains makes riders distrust the app; for big ones it saves real time.

### 62.6 Common mistakes

- **Shortest distance instead of fastest time.** A short market lane can be the slowest way.
- **An estimate at an average speed.** It overestimates on fast roads and misses the best route.
- **Downloading every zoom.** An offline map at zoom 17 is 200 MB.
- **Rerouting from the start of the trip.** Search from where the rider is now.

### 62.7 The lab: tiles, routes and a jam

**Goal.** Count the tiles a city needs; route 100 trips on a 60 × 60 street grid with Dijkstra, A\* with an honest estimate and A\* with an overestimate; jam a road half way along each trip and compare riding on with rerouting.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch62_boda_routes/route_lab.py` in the companion repository. Junctions are 200 m apart; every tenth street is a 40 km/h main road; others run at 12 to 25 km/h; 10% of segments are missing. Random choices use a fixed seed.

The search, Dijkstra or A\*:

```python
def route(edges, start, goal, assumed_kmh=None, spacing_m=200):
    """Dijkstra when assumed_kmh is None; otherwise A* with the straight-line
    distance driven at assumed_kmh as the estimate of time left.
    Returns (minutes, path, junctions taken off the queue)."""
    def h(n):
        if assumed_kmh is None:
            return 0.0
        d = math.dist(n, goal) * spacing_m / 1000
        return d / assumed_kmh * 60
    best = {start: 0.0}
    prev, done, explored = {}, set(), 0
    queue = [(h(start), 0.0, start)]
    while queue:
        _, g, n = heapq.heappop(queue)
        if n in done:
            continue
        done.add(n)
        explored += 1
        if n == goal:
            path = [n]
            while path[-1] != start:
                path.append(prev[path[-1]])
            return g, path[::-1], explored
        for m, w in edges.get(n, []):
            ng = g + w
            if ng < best.get(m, float("inf")):
                best[m], prev[m] = ng, n
                heapq.heappush(queue, (ng + h(m), ng, m))
    return float("inf"), [], explored
```

**Steps.**

1. Run `python -m labs.ch62_boda_routes.route_lab`.
2. Note the tile count; compare junctions explored and routes missed by the three searches; compare riding on with rerouting.
3. One zoom closer and a milder jam: `--zoom 16 --jam-factor 3`.

**Results to expect.**

| Run | Result |
| --- | --- |
| Part A, zoom 15 | 644 tiles, about 13 MB; centre point in tile (19349, 16355) |
| Part B, Dijkstra | 1,624 junctions explored per trip; always fastest |
| Part B, A\* at 40 km/h | 727 junctions per trip; always fastest |
| Part B, A\* at 20 km/h | 161 junctions per trip; 74 trips slower, 73.6 minutes lost in all |
| Part C, ride on through the jam | 19.5 minutes a trip |
| Part C, reroute | 18.1 minutes a trip; helped on 94 trips |
| `--zoom 16 --jam-factor 3` | 2,530 tiles, about 49 MB; ride on 17.6, reroute 17.4 minutes; helped on 27 trips |

The honest estimate halves the work and loses nothing; the overestimate cuts the work tenfold but sends riders the slow way on three trips in four. A bad jam is worth rerouting around; a mild one barely is.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can compute a tile's x by hand.
- [ ] I can say why 40 km/h is the right speed for the estimate.
- [ ] I can say why rerouting helps less for a milder jam.

### 62.8 Exercises and review questions

**Recall**

1. How are map tiles numbered, and how does the count grow with zoom?
2. How does A\* differ from Dijkstra?
3. What makes an A\* estimate admissible?

**Extend the lab**

4. How many tiles, and how many MB, does the city need at zooms 13 to 17?
5. Run A\* assuming 30, 40 and 60 km/h. How much does each explore, and does any miss the fastest route?
6. Jam the road 1.5, 2, 4, 8 and 16 times slower. When does rerouting pay?

**Interview question**

7. "Design a routing app for motorcycle-taxi riders on cheap phones with little data."

### 62.9 Summary and further reading

- Map tiles are cheap per screen and expensive per zoom: choose offline zooms carefully.
- Dijkstra finds the fastest route; A\* with an estimate that never overestimates finds it with less work.
- Reroute from where the rider is, when the saving is worth it.

Further reading: Peter Hart, Nils Nilsson and Bertram Raphael, "A Formal Basis for the Heuristic Determination of Minimum Cost Paths", IEEE Transactions on Systems Science and Cybernetics 4(2), 1968. Edsger Dijkstra, "A Note on Two Problems in Connexion with Graphs", Numerische Mathematik 1, 1959.

## Chapter 63: A replicated queue for mobile-money settlement

*Needs: Chapters 19, 26 and 34. Time: about 1.5 hours to read, 1 hour for the lab.*

### 63.1 The problem

When a customer of one mobile-money provider sends money to a customer of another, the two providers owe each other. Every such transfer becomes a settlement message on a queue; at the end of the day the settlement engine adds them up and the providers settle the balance through the bank. A message lost from the queue is money nobody accounts for.

The queue keeps each partition on three machines, a leader and two followers. The design must say when a message counts as safely written, what happens when the leader dies, and what to do when the followers fall behind.

### 63.2 Learning goals

By the end of this chapter you will be able to:

- explain the in-sync replica set and how a follower leaves it;
- compare acknowledging after the leader's write with acknowledging after all in-sync followers;
- show what a clean and an unclean leader election lose;
- use a minimum in-sync size to trade availability for durability;
- size the lag limit and the cost of a distant follower.

### 63.3 Core ideas

**Leader and followers.** Producers write to a partition's leader; followers copy its log in order. A follower that falls further behind than a limit (here 500 ms) leaves the in-sync set; it rejoins when it catches up.

**When to acknowledge.** With acks=1 the leader answers as soon as it has written the message: fast, but the message exists in one place until a follower copies it. With acks=all the leader answers when every in-sync follower has the message: any of them can take over without losing it.

*Diagram: Acknowledge only what an in-sync follower already holds (what each replica holds when the leader dies · acks=1, acks=all, unclean election)*

**Clean elections.** When the leader dies, only an in-sync follower may replace it. Electing a follower that was out of sync (an unclean election) keeps the partition available but throws away everything it had not copied, including acknowledged messages.

**Minimum in-sync size.** If the in-sync set shrinks to the leader alone, acks=all means "acknowledged by one machine". Requiring at least two in-sync replicas makes the leader refuse writes instead, so producers wait and retry rather than trusting a single copy.

### 63.4 Worked example

One message a millisecond. Follower A copies each message 5 ms after the leader writes it; follower B fell 2,000 ms behind at 3 s. The leader dies at 8,000 ms.

| Case | Acknowledged before the crash | Held by the new leader | Lost |
| --- | --- | --- | --- |
| acks=1, A takes over | messages 0 to 7,999 | up to 7,995 | 7,996 to 7,999: 4 |
| acks=all, A takes over | up to 7,995 (A had them) | up to 7,995 | 0 |
| acks=all, B takes over | up to 7,995 | up to 6,000 | 6,001 to 7,995: 1,995 |

The only safe pairing is acknowledging after the in-sync followers and electing only an in-sync follower.

### 63.5 Trade-offs in practice

- **acks=1 or acks=all.** One write's latency against waiting for the slowest in-sync follower.
- **Lag limit.** Tight: slow followers drop out and writes stay fast; loose: every write waits for them.
- **Minimum in-sync size.** Higher protects acknowledged data and refuses writes sooner when replicas fail.
- **Distant followers.** A replica in another site survives a site loss and adds its round trip to every acknowledgement.

### 63.6 Common mistakes

- **acks=1 for money.** The last few milliseconds before a crash vanish.
- **Allowing unclean elections.** Availability bought with acknowledged messages.
- **Minimum in-sync of 1 with acks=all.** It quietly becomes acks=1 when followers lag.
- **No alert on in-sync set shrinkage.** The first sign of trouble is a lost day's settlement.

### 63.7 The lab: acknowledge, crash and elect

**Goal.** Write one message a millisecond for 8 seconds, with follower B falling behind at 3 s and the leader dying at 8 s; compare acks=1, acks=all with a clean election and acks=all with an unclean one; then let both followers fall behind and compare minimum in-sync sizes of 1 and 2.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch63_settlement_queue/queue_lab.py` in the companion repository. Each follower's lag is a function of time; a follower more than 500 ms behind is out of sync. The model is deterministic.

The heart of the simulation:

```python
    followers = followers or {"A": normal, "B": slow_from(3000)}
    acked, lost, refused, waits = 0, 0, 0, []
    in_sync_at_crash = [f for f, lag in followers.items() if lag(crash_ms) <= lag_limit]
    if election == "clean" and in_sync_at_crash:
        new_leader = min(in_sync_at_crash, key=lambda f: followers[f](crash_ms))
    else:
        new_leader = list(followers)[-1]               # unclean: whichever follower is chosen
    for t in range(messages):
        if t >= crash_ms:
            break
        isr = [f for f, lag in followers.items() if lag(t) <= lag_limit]
        if acks == "1":
            ack_at = t
        else:
            if 1 + len(isr) < min_isr:
                refused += 1
                continue
            ack_at = t + max((followers[f](t) for f in isr), default=0.0)
        if ack_at > crash_ms:
            continue                                   # the producer never heard back, and will retry
        acked += 1
        waits.append(ack_at - t)
        if t + followers[new_leader](t) > crash_ms:
            lost += 1                                  # acknowledged, yet the new leader never got it
    waits.sort()
```

**Steps.**

1. Run `python -m labs.ch63_settlement_queue.queue_lab`.
2. Compare acknowledged and lost messages, and acknowledgement times, in Part A; compare lost and refused writes in Part B.
3. Crash earlier, with a smaller lag: `--crash-ms 6000 --slow-lag-ms 800`.

**Results to expect.**

| Run | Result |
| --- | --- |
| Part A, acks=1 | 8,000 acknowledged; 4 lost; acknowledged at once |
| Part A, acks=all, clean election | 7,996 acknowledged; 0 lost; 5 ms to acknowledge |
| Part A, acks=all, unclean election | 7,996 acknowledged; 1,995 lost |
| Part B, minimum in-sync 1 | 8,000 acknowledged; 1,999 lost; 0 refused |
| Part B, minimum in-sync 2 | 5,000 acknowledged; 0 lost; 3,000 refused |
| `--crash-ms 6000 --slow-lag-ms 800` | acks=1: 4 lost; unclean: 795 lost; minimum 1: 799 lost; minimum 2: 1,000 refused, 0 lost |

acks=all with clean elections loses nothing for 5 ms per message. Unclean elections and a minimum in-sync size of 1 both trade acknowledged money for availability; a minimum of 2 trades availability instead.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can say which 4 messages acks=1 loses.
- [ ] I can explain why acks=all waits only 5 ms although B is 2 s behind.
- [ ] I can say what producers do with the 3,000 refused writes.

### 63.8 Exercises and review questions

**Recall**

1. What is the in-sync replica set, and how does a follower leave it?
2. When is a message acknowledged under acks=1 and acks=all, and what can each lose?
3. What does a minimum in-sync size do when followers fall behind?

**Extend the lab**

4. Count a follower in sync while it is within 500 ms and within 3,000 ms. How long do acknowledgements take?
5. With an unclean election, kill the leader at 3.2, 5 and 8 s. How much is lost?
6. Put follower A in a recovery site 40 ms away. What do acks=all with minimum 2, and acks=1, cost and lose?

**Interview question**

7. "Design the queue that carries settlement messages between mobile-money providers so that no acknowledged message is ever lost."

### 63.9 Summary and further reading

- Acknowledge after every in-sync follower has the message, and elect only in-sync followers.
- Require at least two in-sync replicas; prefer refusing writes to trusting one copy.
- Keep the lag limit tight, alert when the in-sync set shrinks, and place one replica in another site.

Further reading: Apache Kafka documentation, "Replication" in the design section, kafka.apache.org (in-sync replicas, acks and unclean leader election). Jay Kreps, Neha Narkhede and Jun Rao, "Kafka: a Distributed Messaging System for Log Processing", NetDB 2011.

## Chapter 64: Monitoring and alerting for a mobile network's cell towers

*Needs: Chapters 10, 26 and 36. Time: about 1.5 hours to read, 1 hour for the lab.*

### 64.1 The problem

A mobile operator runs 5,000 cell towers, many on hilltops reached by a long drive. Each tower reports about 20 metrics every 10 seconds: cabinet temperature, battery voltage, generator fuel, traffic, dropped calls. The network operations centre must keep this history, draw charts over days or years, and raise an alert when a tower is about to fail, without waking engineers for noise.

That is 10,000 points a second, forever, and a stream of alerting decisions on noisy readings.

### 64.2 Learning goals

By the end of this chapter you will be able to:

- compress a time series with delta-of-delta timestamps and XOR values;
- explain why readings stored as scaled integers compress far better than decimal floats;
- plan retention with raw points and rollups, and keep what alerts need;
- write alert rules with a hold period and hysteresis;
- pick the rollup a chart should read.

### 64.3 Core ideas

**Delta-of-delta timestamps.** Readings arrive every 10 seconds, so the gap between timestamps barely changes. Storing the change in the gap costs one bit when it is zero and a few bits when the clock jitters.

**XOR values.** Consecutive readings are close. The XOR of their 64-bit patterns has long runs of zeros at both ends; storing only the bits between them, and reusing the previous window when it fits, makes most values a few bits. Decimal readings such as 38.3 have long, messy binary fractions, so the same readings stored as whole tenths (383) compress much better.

**Rollups.** Old raw points are replaced by per-window summaries (minimum, maximum, sum and count), which still draw averages and extremes. The maximum matters: an average hides short spikes.

*Diagram: Keep raw points for days and rollups for years (retention tiers for tower metrics · raw, 5-minute and hourly)*

**Alert rules.** Alerting on every high reading fires on noise and again on every wobble. A hold period (high for 5 minutes) ignores noise; hysteresis (clear only below a lower threshold) stops one problem from alerting again and again.

### 64.4 Worked example

Timestamps 0, 10, 20, 31, 41 seconds, and two readings stored as floats and as tenths.

| Item | Stored as | Bits |
| --- | --- | --- |
| Gaps 10, 10, 11, 10 | changes 0, +1, −1 | 1, then 2 + 7, then 2 + 7 |
| 38.3 then 38.4, as floats | XOR: 19 leading zeros, 0 trailing | 45 meaningful bits |
| 383 then 384, as tenths | XOR: 12 leading zeros, 44 trailing | 8 meaningful bits |

The same reading costs about a sixth as many bits when it is stored as a whole number of tenths.

### 64.5 Trade-offs in practice

- **Raw retention.** Longer raw history helps investigations and costs storage linearly.
- **Rollup windows.** Finer windows draw better charts and cost more.
- **Hold period.** Longer holds mean fewer false alerts and later true ones.
- **Hysteresis gap.** Wider gaps stop flapping and can keep a recovered tower in alert for longer.

### 64.6 Common mistakes

- **Storing decimal readings as floats.** They compress poorly.
- **Rolling up with averages only.** Spikes disappear.
- **Alerting on single readings.** Noise pages engineers at night.
- **No alert for silence.** A tower that stops reporting looks perfectly healthy.

### 64.7 The lab: compress, roll up and alert

**Goal.** Compress a day of one tower's temperature three ways and decode it; price two retention plans and look inside one 5-minute window; run three alert rules over a day in which a cooling fan fails.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch64_tower_monitoring/monitor_lab.py` in the companion repository. The encoder follows the delta-of-delta and XOR scheme bit for bit, and the decoder reverses it. The fan failure leaves the temperature hovering just above the 70-degree threshold. Random choices use a fixed seed.

The alert rules:

```python
def alerts(values, rule, high=70, low=66, hold=30):
    """'instant': alert whenever a reading is above `high`. 'sustained': only
    after `hold` readings in a row above it (5 minutes). 'hysteresis':
    sustained, and the alert clears only when readings fall below `low`.
    Returns (alerts raised before the fault, alerts raised after it, minutes
    from the fault to the first alert after it)."""
    firing, run, raised = False, 0, []
    for i, x in enumerate(values):
        run = run + 1 if x > high else 0
        if not firing:
            if (rule == "instant" and x > high) or (rule != "instant" and run >= hold):
                firing = True
                raised.append(i)
        else:
            clear = x < low if rule == "hysteresis" else x <= high
            if clear:
                firing = False
    before = sum(i < 5400 for i in raised)
    after = [i for i in raised if i >= 5400]
    return before, len(after), (after[0] - 5400) * 10 / 60 if after else None
```

**Steps.**

1. Run `python -m labs.ch64_tower_monitoring.monitor_lab`.
2. Compare bytes per point for the three encodings; compare the two retention plans and the spike's average and maximum; compare false alerts, alerts after the fault and delay for the three rules.
3. Raise the threshold and shorten the hold: `--high 72 --hold 12`.

**Results to expect.**

| Run | Result |
| --- | --- |
| Part A, degrees as floats | 54,741 bytes; 6.34 bytes a point |
| Part A, tenths as integers | 11,384 bytes; 1.32 bytes a point |
| Part A, random numbers | 71,590 bytes; 8.29 bytes a point; all decode exactly |
| Part B, raw for 2 years | 883 GB |
| Part B, raw 7 days, 5-minute 90 days, hourly 2 years | 33 GB |
| Part B, a 30 s spike | window average 46.4%; maximum 96.0% |
| Part C, instant | 7 false alerts; 296 alerts after the fault; first after 11.7 minutes |
| Part C, sustained | 0 false; 16 after; first after 30.7 minutes |
| Part C, hysteresis | 0 false; 2 after; first after 30.7 minutes |
| `--high 72 --hold 12` | instant: 645 alerts after the fault; sustained 20 and hysteresis 4, first after 327.5 minutes |

Whole tenths compress to about a byte a point; tiered retention keeps two years for a twenty-seventh of the space; and a hold plus hysteresis turns 303 pages into 2.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can count the bits for the worked example's timestamps.
- [ ] I can explain why random numbers barely compress.
- [ ] I can say why the instant rule alerts 296 times for one fault.

### 64.8 Exercises and review questions

**Recall**

1. How are timestamps and values encoded, and why does it work for monitoring data?
2. What does a rollup keep, and why the maximum?
3. What do a hold period and hysteresis each prevent?

**Extend the lab**

4. How many bytes do a day's timestamps take when the reporting clock is a second off on 0%, 2% and 20% of reports?
5. Use holds of 1, 5 and 15 minutes with hysteresis. How do false alerts, repeats and delay change?
6. How many points does a 30-day chart read from raw points, 5-minute rollups and hourly rollups?

**Interview question**

7. "Design monitoring and alerting for 5,000 cell towers reporting 20 metrics every 10 seconds."

### 64.9 Summary and further reading

- Delta-of-delta timestamps and XOR values shrink regular, slowly changing series to about a byte a point; store readings as scaled integers.
- Keep raw points for days and min/max/sum/count rollups for years.
- Alert on sustained conditions, with hysteresis, and alert on silence too.

Further reading: Tuomas Pelkonen and others, "Gorilla: A Fast, Scalable, In-Memory Time Series Database", PVLDB 8(12), 2015. Betsy Beyer, Chris Jones, Jennifer Petoff and Niall Murphy (eds.), *Site Reliability Engineering*, O'Reilly, 2016, chapter 6, "Monitoring Distributed Systems".

## Chapter 65: A community voice-chat and call-in platform

*Needs: Chapters 24, 45 and 48. Time: about 1.5 hours to read, 1 hour for the lab.*

### 65.1 The problem

Community radio presenters want to host live voice rooms on phones: a morning show where listeners call in about farming prices, a youth debate, a church choir rehearsal. A popular show has tens of thousands of listeners and a handful of speakers; a committee meeting has ten people who all speak. Most people join on mobile data with a weak uplink.

The platform must decide where each listener's connection lives, how audio travels between speakers, and how to send a show to thousands of listeners without its bill growing with speakers times listeners.

### 65.2 Learning goals

By the end of this chapter you will be able to:

- place long-lived connections on gateways so room messages touch few servers;
- explain hot rooms and spill placement;
- compare mesh, forwarding (SFU) and mixing (MCU) topologies for a group call;
- size the egress of a large show and cut it by mixing or forwarding the loudest speakers;
- say when relays are needed.

### 65.3 Core ideas

**Gateways and rooms.** Each listener holds one connection to a gateway. A message to a room ("Speaker 3 is live") must reach every gateway with one of the room's listeners. Hashing users spreads load evenly but puts every big room on every gateway; hashing rooms keeps a room on one gateway until a hit show overloads it. Placing by room and spilling to the next gateway when one is full gets close to both.

**Mesh, SFU and MCU.** In a mesh every phone sends its audio to every other, so uplink grows with the call. A selective forwarding unit (SFU) receives one stream from each phone and forwards copies, so uplink stays at one stream and the server never decodes. A mixing server (MCU) decodes everyone and sends each phone one mix, cheap for phones and expensive for the server.

*Diagram: Who sends how much: mesh, forwarding server, mixing server (three ways to carry a group call · mesh, SFU, MCU)*

**Big shows.** Listeners only receive. Sending every listener every speaker multiplies egress by the number of speakers; sending only the loudest one or two, or one mixed stream, keeps it close to one stream per listener.

**Relays.** Phones behind strict NATs cannot receive a direct connection; in a mesh their streams must go through a relay server. With an SFU every phone already connects to the server.

### 65.4 Worked example

A 10-person committee call at 32 kbit/s per voice, on phones with 250 kbit/s uplink and 1,000 kbit/s downlink:

| Topology | Each phone sends | Each phone receives | Largest call the phone can join |
| --- | --- | --- | --- |
| Mesh | 9 × 32 = 288 kbit/s | 288 kbit/s | 7 × 32 = 224 ≤ 250: 8 people |
| SFU | 32 kbit/s | 9 × 32 = 288 kbit/s | 31 × 32 = 992 ≤ 1,000: 32 people |
| MCU | 32 kbit/s | 32 kbit/s | limited by the server's decoding, not the phone |

The mesh fails first on the uplink; the SFU on the downlink; the MCU on the server's CPU.

### 65.5 Trade-offs in practice

- **Placement.** Spread connections and room messages go everywhere; pack them and hot rooms overload one server.
- **SFU or MCU.** Forwarding is cheap for servers and keeps voices separate (clients can adjust volumes); mixing is cheap for phones.
- **Loudest speakers or a mix.** Forwarding the loudest keeps quality and lets clients mute; a mix is the smallest stream.
- **Latency.** Each server hop adds delay; callers on a show need under a few hundred milliseconds to talk naturally.

### 65.6 Common mistakes

- **Hashing rooms with no spill.** One show takes down a gateway.
- **Mesh calls on mobile data.** The uplink runs out at a handful of people.
- **Forwarding every speaker to every listener.** Egress grows with speakers × listeners.
- **Placing small rooms first.** Big shows end up spread over many gateways.

### 65.7 The lab: gateways, calls and a show

**Goal.** Place 200,000 listeners on 50 gateways three ways; compare mesh, SFU and MCU calls; size a 5,000-listener call-in show three ways.

**Setup.** Python 3.11 or later, standard library only. The full file is `labs/ch65_voice_rooms/voice_lab.py` in the companion repository. Room sizes follow Zipf's law over 2,000 rooms; gateways hold 5,000 connections. Parts B and C are arithmetic. Random choices use a fixed seed.

The placement:

```python
def place(members, gateways=50, capacity=5000, policy="by-user"):
    """Assign each listener's connection to a gateway. Returns (largest
    gateway load, gateways touched by one message to the biggest room, average
    gateways touched per room message, weighting rooms by size)."""
    if policy == "by-room-spill" and len(members) > gateways * capacity:
        raise SystemExit(f"{len(members):,} listeners do not fit on {gateways} gateways of {capacity:,}")
    load = Counter()
    where = {}                                         # room -> Counter of gateways
    if policy == "by-room-spill":
        sizes = Counter(members)
        start = {r: zlib.crc32(str(r).encode()) % gateways for r in sizes}
    for user, room in enumerate(members):
        if policy == "by-user":
            g = zlib.crc32(str(user).encode()) % gateways
        elif policy == "by-room":
            g = zlib.crc32(str(room).encode()) % gateways
        else:
            g = start[room]
            while load[g] >= capacity:                 # full: spill to the next gateway
                g = (g + 1) % gateways
        load[g] += 1
        where.setdefault(room, Counter())[g] += 1
    sizes = Counter(members)
    biggest = sizes.most_common(1)[0][0]
    weighted = sum(len(where[r]) * n for r, n in sizes.items()) / len(members)
    return max(load.values()), len(where[biggest]), weighted
```

**Steps.**

1. Run `python -m labs.ch65_voice_rooms.voice_lab`.
2. Compare the busiest gateway and the gateways a room message touches; compare per-phone traffic and the largest call for each topology; compare the show's egress three ways.
3. More gateways and a weaker uplink: `--gateways 80 --uplink-kbps 100`.

**Results to expect.**

| Run | Result |
| --- | --- |
| Part A, biggest room | 24,559 listeners |
| Part A, by user | busiest gateway 4,192; biggest room touches 50 gateways; 43.7 on average |
| Part A, by room | busiest gateway 30,486; 1 gateway per room |
| Part A, by room with spill | busiest 5,000; biggest room touches 16; 6.6 on average |
| Part B, mesh / SFU / MCU, 10 people | phone sends 288 / 32 / 32 and receives 288 / 288 / 32 kbit/s; server codes 0 / 0 / 20 streams |
| Part B, largest call | mesh 8; SFU 32; MCU 500 (the lab's cap) |
| Part C, forward all 4 / loudest 2 / mix | 640 / 320 / 160 Mbit/s |
| `--gateways 80 --uplink-kbps 100` | by user: busiest 2,575; spill: biggest room on 8; mesh call: 4 people |

Spill placement keeps every gateway within capacity while room messages touch a few gateways instead of all of them; the SFU lets phones join calls four times larger than a mesh; mixing a show quarters its egress.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can say why hashing rooms overloads a gateway.
- [ ] I can work out the largest mesh call by hand.
- [ ] I can say why the MCU's limit is the server.

### 65.8 Exercises and review questions

**Recall**

1. Why does a room message cost more when listeners are spread by user?
2. How do mesh, SFU and MCU differ in what each phone sends and receives?
3. How can a large show's egress be kept near one stream per listener?

**Extend the lab**

4. Place listeners room by room, biggest rooms first. How many gateways does the biggest room need now?
5. In 1,000 five-person mesh calls with 15% of people behind strict NATs, how much traffic goes through relays, and how much does an SFU carry?
6. How many show listeners can one server with 1 Gbit/s of egress feed in each mode?

**Interview question**

7. "Design a voice platform where community radio presenters host live shows with call-in listeners, and small groups hold voice meetings."

### 65.9 Summary and further reading

- Place connections by room, with spill and room for big shows, so room messages touch few gateways.
- Use an SFU for group calls on mobile data; mix or pick the loudest speakers for large audiences.
- Size a show by listeners × streams per listener.

Further reading: Magnus Westerlund and Stephan Wenger, RFC 7667, *RTP Topologies*, 2015 (mixers and selective forwarding middleboxes).
# Part 7: Capstone: designing an ML system (mobile-money fraud detection)

This part follows one machine-learning system from the problem to production: deciding, while the customer waits, whether a mobile-money transfer is fraud. Each chapter takes one stage (the problem, metrics, data, validation, baselines, the training pipeline, features, measurement, integration, monitoring and serving) and its lab works on the same synthetic network.

All the labs share `labs/fraud` in the companion repository. `data.py` builds 60 days of a seeded network of 3,200 customers, 400 agents and 40 mule accounts, with two kinds of fraud (SIM-swap account takeovers and scams) reported days after they happen, and computes each transaction's features from what was known at that moment. `model.py` has logistic regression (plain, class-weighted and focal loss) and the metrics the chapters use. Everything is standard-library Python; most labs finish in seconds and the longest in about a minute and a half.

## Chapter 66: Defining the fraud problem

*Needs: Chapters 1 and 44. Time: about 1.5 hours to read, 1 hour for the lab.*

### 66.1 The problem

A mobile-money service moves millions of shillings a day between customers, merchants and agents. Two kinds of fraud cost it and its customers: account takeover, where a criminal swaps the victim's SIM card and empties the wallet within hours, and scams, where a victim is talked into sending money to a criminal's account. The service wants a system that stops fraud without making honest customers wait or call in.

Before anyone trains a model, the problem has to be pinned down: what decision is made, when, with which actions, what each mistake costs, and how the truth becomes known.

### 66.2 Learning goals

By the end of this chapter you will be able to:

- state an ML problem as a decision, with a time budget and a set of actions;
- put a cost on each kind of mistake and compare policies by total cost;
- explain why some fraud cannot be stopped by checking the customer;
- describe how labels arrive, and how late;
- choose success measures before choosing a model.

### 66.3 Core ideas

**The decision.** For every transfer, cash-out and payment, before the money moves and within about 200 ms of the payment's time budget, choose an action: allow, hold for a check (a call or a PIN prompt), warn and delay, or block.

*Diagram: Decide before the money moves; learn when the reports arrive (the fraud decision · four actions and the delayed labels)*

**Costs.** A missed fraud costs its amount. A wrongly held honest transaction costs friction: an agent's time, a delayed payment, a customer who stops trusting the service. A block that is wrong costs more. Policies are compared by total cost, not by how much fraud they catch.

**Who is checked.** A check stops a takeover because the real owner answers the call. It does not stop a scam, because the victim is the one paying and will confirm. Scams need an action aimed at the victim: a warning and a short delay.

**Labels.** Fraud is known only when it is reported, takeovers within a few days, scams often after a week or two. Recent transactions are not yet labelled, which every later chapter must respect.

### 66.4 Worked example

The policy "check when the SIM was swapped in the last 24 hours or the device is new":

| Item | Value |
| --- | --- |
| Fraud lost | 23,465,900 shillings (of 31,344,500 with no policy) |
| Honest transactions checked | 1,413 |
| Friction at 500 each | 706,500 |
| Total cost | 23,465,900 + 706,500 = 24,172,400 |

It saves about 7.2 million against doing nothing, almost all of it from takeovers.

### 66.5 Trade-offs in practice

- **Catching fraud or bothering customers.** Every action has a price on both sides.
- **Soft or hard actions.** A warning costs little and stops some scams; a block stops everything and costs the most when wrong.
- **Speed or information.** More data improves the decision but must arrive within the payment's time budget.
- **Waiting for labels.** Training on recent data catches new tricks but includes unreported fraud labelled as honest.

### 66.6 Common mistakes

- **Starting with the model.** Without actions and costs there is no way to choose a threshold.
- **Counting fraud caught, not cost.** A policy can catch more and cost more.
- **One action for every fraud.** Checks do nothing against scams.
- **Ignoring report delay.** Recent fraud looks honest.

### 66.7 The lab: describe the network and price four policies

**Goal.** Count transactions, frauds, losses and report delays in 60 days of a synthetic network; price four simple policies.

**Setup.** Python 3.11 or later, standard library only. The lab is `labs/ch66_fraud_problem/problem_lab.py`; the network comes from `labs/fraud/data.py`. A check stops 90% of takeovers and 30% of scams; a block stops all fraud. A check costs 500 per honest customer, a block 3,000.

The policies:

```python
def policy(name, friction=500.0, block_cost=3000.0, block_over=200_000):
    """Apply a policy to every transaction. 'verify' holds a transaction for a
    check (each honest one costs `friction`); 'block' refuses it (each honest
    one costs `block_cost`: a lost payment and an angry customer).
    Returns (fraud lost, honest transactions bothered, total cost)."""
    txns, _, rows = data.load()
    lost = bothered = cost = 0.0
    for x, r in zip(txns, rows):
        action = None
        if name == "block-large" and x.amount > block_over:
            action = "block"
        elif name == "verify-new-recipient" and r["new_recipient"]:
            action = "verify"
        elif name == "verify-swap-or-device" and (r["swap_24h"] or r["new_device"]):
            action = "verify"
        if x.fraud:
            stopped = STOPS[action][x.fraud_kind] if action else 0.0
            lost += x.amount * (1 - stopped)
        elif action:
            bothered += 1
            cost += friction if action == "verify" else block_cost
    return lost, int(bothered), lost + cost
```

**Steps.**

1. Run `python -m labs.ch66_fraud_problem.problem_lab`.
2. Note the fraud share and report delays; compare fraud lost, honest customers bothered and total cost for the four policies.
3. Make checks cheaper and the block threshold lower: `--friction 200 --block-over 100000`.

**Results to expect.**

| Run | Result |
| --- | --- |
| Part A, the network | 214,932 transactions; 489 frauds (0.23%) |
| Part A, takeovers | 204 transactions, 9,056,800 shillings; reported after 2.0 days |
| Part A, scams | 285 transactions, 22,287,700 shillings; reported after 8.2 days |
| Part B, allow all | total cost 31,344,500 |
| Part B, block over 200,000 | 1,398 honest refused; total 27,980,100 |
| Part B, check new recipients | 37,036 honest checked; total 38,327,830 |
| Part B, check SIM swap or new device | 1,413 honest checked; total 24,172,400 |
| `--friction 200 --block-over 100000` | block: 6,960 refused, 35,863,300; new recipients: 27,217,030; swap or device: 23,748,500 |

The policy that stops the most fraud costs the most; the cheapest one leaves scams, the larger loss, almost untouched.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can say why checking new recipients costs more than doing nothing at 500 a check.
- [ ] I can say why checks stop takeovers but not scams.
- [ ] I can say what the report delays mean for training.

### 66.8 Exercises and review questions

**Recall**

1. What decision does the fraud system make, and when?
2. What does each kind of mistake cost?
3. How and when do labels arrive?

**Extend the lab**

4. Below what cost per check does checking every new recipient pay?
5. Warn and delay transfers to new recipients over three times the sender's usual amount, assuming half of scam victims stop. What does it cost?
6. Of the frauds in the 7 and 14 days before day 30, how many had been reported by day 30?

**Interview question**

7. "Frame a fraud-detection system for a mobile-money service before choosing any model."

### 66.9 Summary and further reading

- State the problem as a decision with a time budget, actions and costs.
- Compare policies by total cost; match the action to the fraud.
- Know when labels arrive before you train on them.

Further reading: Chip Huyen, *Designing Machine Learning Systems*, O'Reilly, 2022, chapter 2 (framing ML problems). D. Sculley and others, "Hidden Technical Debt in Machine Learning Systems", NeurIPS 2015.

## Chapter 67: Metrics and loss functions

*Needs: Chapter 66. Time: about 1.5 hours to read, 1 hour for the lab.*

### 67.1 The problem

The fraud team has a first model and a report that says it is 99.85% accurate with a ROC-AUC of 0.998. Both numbers are true, and neither says whether the model is worth deploying. Fraud is about two transactions in a thousand: almost any model is accurate, and almost any model ranks an average fraud above an average honest payment.

This chapter chooses metrics that reflect the decision from Chapter 66, a loss to train with, and a threshold that minimises cost.

### 67.2 Learning goals

By the end of this chapter you will be able to:

- explain why accuracy and ROC-AUC flatter models of rare events;
- read precision, recall and PR-AUC;
- compare log loss, class-weighted loss and focal loss;
- choose a threshold by expected cost;
- see how the right threshold moves when costs change.

### 67.3 Core ideas

**Precision and recall.** Of the transactions the model flags, precision is the share that are fraud; of the frauds, recall is the share flagged. PR-AUC (average precision) summarises precision across all recalls; a random score's PR-AUC equals the fraud rate.

**Why ROC-AUC flatters.** ROC-AUC is the chance a random fraud outscores a random honest transaction. With 50,000 easy honest transactions, a model can score 0.998 while half of what it flags at a useful threshold is honest.

**Losses.** Log loss trains well-calibrated probabilities. Weighting frauds more makes the model care about them but pushes every score up. Focal loss shrinks the loss on easy, confident examples so training concentrates on hard ones.

*Diagram: Accuracy hides the cost; choose the threshold by cost (three ways to act on the test days · accuracy against cost)*

**Threshold by cost.** Sort the test transactions by score; for each possible cut-off, add the fraud missed below it and the friction for honest transactions above it; pick the cheapest. The default 0.5 is almost never right for rare events.

### 67.4 Worked example

The plain model on the test days, at two thresholds, with friction 500 per honest transaction flagged:

| Threshold | Frauds caught | Fraud missed | Honest flagged × 500 | Total cost |
| --- | --- | --- | --- | --- |
| 0.5 | 32 of 103 | 4,991,300 | 13 × 500 = 6,500 | 4,997,800 |
| 0.03 | 97 of 103 | 94,800 | 286 × 500 = 143,000 | 237,800 |

Flagging 273 more honest transactions costs 136,500 and saves 4.9 million of fraud.

### 67.5 Trade-offs in practice

- **One number or several.** PR-AUC compares models; expected cost at a threshold decides deployment; per-type recall shows who is protected.
- **Weighting.** Mild weighting can help; heavy weighting hurts ranking and calibration.
- **Calibrated scores.** Plain log loss gives probabilities a threshold can mean something for; weighted losses need recalibrating (Chapter 70).
- **Fixed or moving thresholds.** Costs and fraud rates change; re-tune the threshold before retraining.

### 67.6 Common mistakes

- **Reporting accuracy.** It measures the honest majority.
- **Trusting ROC-AUC alone.** It hides false alarms among many easy negatives.
- **Thresholding at 0.5.** It catches a third of the fraud here.
- **Comparing models on 100 frauds without error bars.** Small differences are noise (Chapter 73).

### 67.7 The lab: metrics, losses and a threshold

**Goal.** Train on days 0 to 29 and test on days 30 to 44; compare accuracy, ROC-AUC and PR-AUC; train with three losses; find the cheapest threshold.

**Setup.** Python 3.11 or later, standard library only. The lab is `labs/ch67_fraud_metrics/metrics_lab.py`; the model and metrics are in `labs/fraud/model.py`. Logistic regression is trained by stochastic gradient descent with a fixed seed.

PR-AUC and the cheapest threshold. Equal scores share one threshold, and the lab ranks by the model's linear score, because the probabilities of very likely frauds round to exactly 1.0 and would lose their order:

```python
def pr_auc(y, s):
    """Average precision: precision at each threshold, weighted by the frauds
    that threshold adds. Equal scores share one threshold, so the result does
    not depend on how ties happen to be ordered."""
    order = sorted(range(len(s)), key=lambda i: -s[i])
    hits, total, ap, k = 0, sum(y), 0.0, 0
    while k < len(order):
        j = k
        while j < len(order) and s[order[j]] == s[order[k]]:
            j += 1
        new = sum(y[i] for i in order[k:j])
        hits += new
        ap += new * hits / j
        k = j
    return ap / total if total else 0.0
```

```python
def best_cost(y, s, amounts, friction=500.0, recover=1.0):
    """Expected cost at the cheapest threshold: missed fraud costs its amount;
    a flagged honest transaction costs `friction` (a call, a delay, an angry
    customer). Returns (cost, threshold, caught, flagged honest)."""
    order = sorted(range(len(s)), key=lambda i: -s[i])
    missed = sum(a for t, a in zip(y, amounts) if t)
    best = (missed, 1.0, 0, 0)
    caught = fp = 0
    for k, i in enumerate(order):
        if y[i]:
            missed -= amounts[i] * recover
            caught += 1
        else:
            fp += 1
        cost = missed + fp * friction
        if cost < best[0] and (k + 1 == len(order) or s[order[k + 1]] != s[i]):
            best = (cost, s[i], caught, fp)
    return best
```

**Steps.**

1. Run `python -m labs.ch67_fraud_metrics.metrics_lab`.
2. Compare the accuracies and the two AUCs; compare the three losses; find the cheapest of the six thresholds.
3. Make false alarms dearer and weight frauds less: `--friction 2000 --pos-weight 10`.

**Results to expect.**

| Run | Result |
| --- | --- |
| Part A, allow everything | accuracy 99.81% |
| Part A, model at 0.5 | accuracy 99.85% |
| Part A, model | ROC-AUC 0.9981; PR-AUC 0.561; random PR-AUC 0.0019 |
| Part B, log loss | PR-AUC 0.561; best cost 234,800 at 0.030 |
| Part B, weighted loss (50) | PR-AUC 0.506; best cost 233,000 at 0.099 |
| Part B, focal loss | PR-AUC 0.536; best cost 261,300 at 0.147 |
| Part C, thresholds 0.01 / 0.03 / 0.1 / 0.3 / 0.5 / 0.9 | cost 354,000 / 237,800 / 1,424,100 / 3,713,700 / 4,997,800 / 6,173,000 |
| `--friction 2000 --pos-weight 10` | log: 654,800 at 0.030; weighted (10): PR-AUC 0.592, 672,900 at 0.237; focal 760,800 |

Accuracy cannot tell the model from doing nothing; PR-AUC shows it is useful but far from perfect; the losses rank about equally and differ mostly in where their best threshold lies, which is why the threshold must be chosen by cost.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can say what a PR-AUC of 0.561 means here.
- [ ] I can redo the worked example's costs.
- [ ] I can say why the weighted model's best threshold is higher.

### 67.8 Exercises and review questions

**Recall**

1. Why is accuracy useless for fraud?
2. What does PR-AUC measure that ROC-AUC hides?
3. How do you choose a threshold?

**Extend the lab**

4. Weight frauds 1, 10, 50 and 200 times. How do PR-AUC and best cost change?
5. Train focal loss with gamma 0, 1, 2 and 5. Which ranks best?
6. Find the best threshold when a false alarm costs 100, 500 and 2,000.

**Interview question**

7. "Which metrics and loss would you use for a fraud model where fraud is 0.2% of transactions, and how would you set its threshold?"

### 67.9 Summary and further reading

- Report precision, recall and PR-AUC, by fraud type; never accuracy.
- Train with log loss, perhaps mildly weighted or focal; calibrate if you weight.
- Choose the threshold by expected cost, and move it when costs change.

Further reading: Takaya Saito and Marc Rehmsmeier, "The Precision-Recall Plot Is More Informative than the ROC Plot When Evaluating Binary Classifiers on Imbalanced Datasets", PLOS ONE 10(3), 2015. Tsung-Yi Lin and others, "Focal Loss for Dense Object Detection", ICCV 2017. Charles Elkan, "The Foundations of Cost-Sensitive Learning", IJCAI 2001.

## Chapter 68: Dataset and ETL

*Needs: Chapters 10, 66 and 67. Time: about 1.5 hours to read, 1 hour for the lab.*

### 68.1 The problem

The data team extracts sixty days of transactions, joins on customer and complaint tables, labels every transaction reported as fraud, and hands over a training set. The model trained on it looks excellent. In production it is worse than the old rules.

Two things usually cause this. Some feature used information that did not exist when the transaction happened (leakage), and some labels were wrong because fraud had not been reported yet when the data was taken (label delay).

### 68.2 Learning goals

By the end of this chapter you will be able to:

- compute features point-in-time, from what was known at the transaction;
- recognise target leakage through fields updated after the event;
- measure how a leak inflates offline results and hurts production;
- build labels as known on the training day, and leave immature labels out;
- choose how long a maturity window to use.

### 68.3 Core ideas

**Point-in-time features.** For each transaction, a feature may use only events timestamped before it. Joining against a table as it is today (an account status, a complaint log, a customer's median over all their history) brings the future into the past.

*Diagram: A feature may only look back from its transaction (point-in-time and leaky windows around one transaction)*

**Target leakage.** The worst leaks are fields that change because of the fraud: a complaint, a frozen account, a refund. They make offline metrics excellent and production poor, and a model that relied on them can do worse than one that never saw them.

**Label delay.** On the day the data is taken, fraud from the last week or two is mostly unreported and labelled honest. Training on it teaches the model that recent fraud patterns are honest. Leaving out the most recent days, about as long as the typical report delay, removes most of these wrong labels at the cost of fewer rows.

### 68.4 Worked example

One transaction at noon on day 20 from an account that will file a fraud complaint on day 23.

| Feature "complaint within 7 days" | Window looked at | Value |
| --- | --- | --- |
| Point-in-time | days 13 to 20 | 0: no complaint yet |
| From the extract (day 60) | days 20 to 27 | 1: the complaint is in the table |
| In production on day 20 | days 13 to 20 | 0 |

The leaky model learns that this feature is a strong sign of fraud, then never sees it set at decision time.

### 68.5 Trade-offs in practice

- **Fresh or mature labels.** Recent data catches new tricks; mature labels are correct. A maturity window trades one for the other.
- **Rich or safe features.** Fields from other systems are tempting; each needs a timestamp to be joined point-in-time.
- **Batch or event log.** Snapshots of current tables leak; an append-only event history makes point-in-time joins possible.
- **Fixing leaks.** Removing a leaky feature lowers the offline number to the truth; that is the point.

### 68.6 Common mistakes

- **Joining current tables.** Account status today is not account status at the transaction.
- **Whole-history aggregates.** A customer's median over all time includes the future.
- **Labelling with today's knowledge only.** Recent fraud is labelled honest.
- **Celebrating a jump in offline metrics.** Check first what the new feature looks at.

### 68.7 The lab: a leak and late labels

**Goal.** Add a complaint feature computed point-in-time and from the extract, and compare offline and production PR-AUC; train with labels as eventually known, as known on day 30, and as known with the last 14 days left out.

**Setup.** Python 3.11 or later, standard library only. The lab is `labs/ch68_fraud_dataset/dataset_lab.py`. Complaints come from fraud reports and from ordinary disputes on 1% of honest transactions. Training uses days before the snapshot; testing, the days after up to day 44.

The feature, both ways:

```python
def complaint_7d(leaky, seed=68):
    """1 if the sender's account has a complaint on file within 7 days of the
    transaction. Complaints come from fraud reports and, for 1% of honest
    transactions, from ordinary disputes. Point-in-time: only complaints filed
    in the 7 days before the transaction. Leaky: any complaint filed in the 7
    days after it, which is in the extract but not yet in the world."""
    rng = random.Random(seed)
    txns, _, _ = data.load()
    complaints = {}
    for x in txns:
        when = x.reported_at if x.fraud else (x.t + rng.uniform(1, 168) if rng.random() < 0.01 else None)
        if when is not None:
            complaints.setdefault(x.sender, []).append(when)
    out = []
    for x in txns:
        times = complaints.get(x.sender, ())
        if leaky:
            out.append(float(any(x.t <= c <= x.t + 168 for c in times)))
        else:
            out.append(float(any(x.t - 168 <= c <= x.t for c in times)))
    return out
```

**Steps.**

1. Run `python -m labs.ch68_fraud_dataset.dataset_lab`.
2. Compare the three PR-AUCs in Part A; compare unreported frauds and PR-AUC for the three labellings in Part B.
3. Take the data later with a shorter maturity window: `--snapshot-day 40 --maturity-days 7`.

**Results to expect.**

| Run | Result |
| --- | --- |
| Part A, point-in-time feature | PR-AUC 0.559 |
| Part A, leaky feature, offline report | PR-AUC 0.638 |
| Part A, leaky model in production | PR-AUC 0.431 |
| Part B, eventual labels | 243 frauds labelled; PR-AUC 0.561 |
| Part B, labels as known on day 30 | 195 labelled, 48 labelled honest; PR-AUC 0.535 |
| Part B, as known, last 14 days left out | 55,791 rows, 127 labelled, 0 hidden; PR-AUC 0.536 |
| `--snapshot-day 40 --maturity-days 7` | 39 hidden on day 40; 7-day window leaves 11 hidden |

The leak promised a jump from 0.559 to 0.638 and delivered a fall to 0.431. A fifth of the training frauds were labelled honest on the snapshot day; leaving out the immature fortnight removes all of them.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can say why the leaky model does worse than the honest one in production.
- [ ] I can say which frauds are most often unreported on day 30, and why.
- [ ] I can choose a maturity window from the report delays in Chapter 66.

### 68.8 Exercises and review questions

**Recall**

1. What makes a feature point-in-time?
2. Why is a field changed by the fraud itself the most dangerous leak?
3. What is label delay, and how is it handled?

**Extend the lab**

4. Leave out the last 7, 14 and 21 days. How do rows, frauds and PR-AUC change?
5. Take the snapshot on day 45. How many frauds are unreported?
6. Compute "amount compared with usual" against the customer's median over the whole extract. How do offline and production results compare?

**Interview question**

7. "How would you build a training set for a fraud model so that it matches what the model will see in production?"

### 68.9 Summary and further reading

- Compute every feature from events before its transaction; keep an event history so you can.
- Suspect any field that changes because of the fraud.
- Label as of the snapshot, and leave out days whose labels have not matured.

Further reading: Shachar Kaufman, Saharon Rosset and Claudia Perlich, "Leakage in Data Mining: Formulation, Detection, and Avoidance", KDD 2011.

## Chapter 69: Validation

*Needs: Chapters 67 and 68. Time: about 1 hour to read, 1 hour for the lab.*

### 69.1 The problem

Before the fraud model goes live, the team must say how well it will work next month. The usual answer, split the data at random into training and test sets and report the test score, assumes next month looks like a random sample of last month. In fraud it does not: criminals change tactics, and the same victims and mule accounts appear on both sides of a random split.

This chapter compares ways of estimating future performance with what actually happens after the gangs change their habits on day 45.

### 69.2 Learning goals

By the end of this chapter you will be able to:

- split by time, by customer and at random, and say what each assumes;
- run walk-forward validation and read the spread of results;
- explain why no split predicts a change in fraud tactics;
- judge how much one window's score can move by chance;
- decide whether a shorter, recent training window helps.

### 69.3 Core ideas

**Validate the way you deploy.** In production the model is trained on the past and used on the future. A validation that does the same (train before a date, test after it) measures that; a random split measures something easier.

**Walk forward.** Repeat the step at several dates: train on everything before each date, test on the following week. The series shows how stable the model is and when it starts to fail.

*Diagram: Test the way you will deploy: forward in time, again and again (walk-forward validation over 60 days · PR-AUC per test week)*

**Groups.** If the same customer or mule account can appear in training and test, the model can score well by remembering them. Holding out whole customers tests generalisation to new ones.

**Limits.** A test week has a few dozen frauds; its score moves by tenths with luck. And when tactics change, every estimate made from the past is optimistic; only monitoring (Chapter 75) sees the change.

### 69.4 Worked example

What each way of estimating assumes, and what it said for days 45 to 59:

| Split of days 0 to 44 | Assumes | Estimate | Actual on days 45 to 59 |
| --- | --- | --- | --- |
| Random 70/30 | the future is a random sample of the past | 0.541 | 0.312 |
| By customer | new customers behave like old ones | 0.491 | 0.312 |
| By time (train 0 to 29, test 30 to 44) | next month is like this month | 0.561 | 0.312 |

All three were optimistic by about 0.2, because the fraud changed.

### 69.5 Trade-offs in practice

- **More windows or bigger windows.** More windows show stability; bigger ones hold more frauds and less noise.
- **Expanding or sliding training.** All history gives more examples; recent history follows change, if its labels have matured.
- **Gap or no gap.** Leaving out immature days (Chapter 68) avoids wrong labels and makes the test week further from training.
- **Precision of the estimate.** Report a range, not a point (Chapter 73).

### 69.6 Common mistakes

- **Random splits for time-ordered data.** They mix the future into training.
- **One test window.** Its score is one draw.
- **Tuning on the test set.** Choose thresholds and settings on a validation window, then test once.
- **Treating the estimate as a promise.** Monitor after launch.

### 69.7 The lab: three estimates and a walk forward

**Goal.** Estimate how a model trained on days 0 to 44 will do on days 45 to 59 with three splits and compare with the truth; then walk forward week by week.

**Setup.** Python 3.11 or later, standard library only. The lab is `labs/ch69_fraud_validation/validation_lab.py`. The takeover gangs change their habits from day 45 (Chapter 66). Each fit is the logistic regression from `labs/fraud/model.py`.

The three estimates and the truth:

```python
def estimates(seed=69):
    """Returns (random split, customer split, time split, truth) PR-AUC."""
    txns, _, rows = data.load()
    y = [int(x.fraud) for x in txns]
    known = [i for i, x in enumerate(txns) if x.day < 45]
    future = [i for i, x in enumerate(txns) if x.day >= 45]
    rng = random.Random(seed)
    shuffled = list(known)
    rng.shuffle(shuffled)
    cut = int(len(shuffled) * 0.7)
    random_est = fit_score(sorted(shuffled[:cut]), sorted(shuffled[cut:]), rows, y)
    held = set(rng.sample(sorted({txns[i].sender for i in known}), k=len({txns[i].sender for i in known}) * 3 // 10))
    by_customer = fit_score([i for i in known if txns[i].sender not in held],
                            [i for i in known if txns[i].sender in held], rows, y)
    by_time = fit_score([i for i in known if txns[i].day < 30], [i for i in known if txns[i].day >= 30], rows, y)
    truth = fit_score(known, future, rows, y)
    return random_est, by_customer, by_time, truth
```

**Steps.**

1. Run `python -m labs.ch69_fraud_validation.validation_lab`.
2. Compare the three estimates with the truth; read the walk-forward series.
3. Start later with longer windows: `--first-day 30 --window-days 10`.

**Results to expect.**

| Run | Result |
| --- | --- |
| Part A, random split | PR-AUC 0.541 |
| Part A, split by customer | 0.491 |
| Part A, split by time | 0.561 |
| Part A, actual on days 45 to 59 | 0.312 |
| Part B, test weeks from days 21 / 28 / 35 / 42 / 49 / 56 | 0.296 / 0.632 / 0.461 / 0.495 / 0.281 / 0.186 |
| `--first-day 30 --window-days 10` | days 30 to 39: 0.541; 40 to 49: 0.505; 50 to 59: 0.232 |

Every estimate from the past was about 0.2 too high; the walk forward shows both the noise from week to week and the fall after day 45.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can say what each split assumes.
- [ ] I can say why the first test week scores low.
- [ ] I can say which of these numbers I would report, and how.

### 69.8 Exercises and review questions

**Recall**

1. Why should validation follow time for a fraud model?
2. What does walk-forward validation show that one split does not?
3. Why are all the estimates too high here?

**Extend the lab**

4. Repeat the random split with five different shuffles. How much does the estimate move?
5. Walk forward with 14-day windows from day 17.
6. For days 49 to 55, train on all earlier days, the last 21 days and the last 14 days. Does recency help?

**Interview question**

7. "How would you validate a fraud model before launch, and what would you promise the business about its performance?"

### 69.9 Summary and further reading

- Validate forward in time, at several dates, with a maturity gap.
- Report the spread, not one number; hold out customers if memorising is possible.
- No validation sees a change in tactics; monitoring must.

Further reading: Rob J. Hyndman and George Athanasopoulos, *Forecasting: Principles and Practice*, 3rd edition, OTexts, 2021, section 5.10 (time series cross-validation).

## Chapter 70: Baselines, calibration and error analysis

*Needs: Chapters 67 to 69. Time: about 1 hour to read, 1 hour for the lab.*

### 70.1 The problem

The fraud team now has a model with PR-AUC 0.561 on held-out days. The risk manager asks three questions the number does not answer. Is it better than the rules the analysts already run? When it says a transaction is 30% likely to be fraud, is that true? And which frauds does it miss, and which honest customers does it stop?

This chapter answers each one with a measurement: a baseline, a calibration check and an error analysis.

### 70.2 Learning goals

By the end of this chapter you will be able to:

- compare a model with simple baselines at each one's own best threshold;
- check whether scores are probabilities with a reliability table, expected counts and the Brier score;
- recalibrate scores with Platt scaling fitted on later data;
- explain why calibration changes what scores mean but not how they rank;
- break results down by kind of fraud and kind of transaction, and read the misses one by one.

### 70.3 Core ideas

**Baselines first.** A model is worth its cost only if it beats what is already there. The fairest baselines are the analysts' rules and the single strongest signal, each judged at its own cheapest threshold on the same held-out days, so the comparison is about ranking and not about one badly chosen cut-off.

**Calibration.** A score is calibrated when, of the transactions scored about p, a share p turn out to be fraud. Calibration matters whenever the number itself is used: an investigator queue sized by expected frauds, a threshold set from costs (Chapter 67), a loss reserve. Three checks: group scores into bands and compare each band's mean score with its fraud rate; compare the sum of all scores with the number of frauds; and compute the Brier score, the mean squared gap between score and outcome.

*Diagram: Weighted scores overstate fraud; Platt scaling makes them mean probabilities (Weighted scores overstate fraud; Platt scaling makes them mean probabilities (reliability by score band and expected frauds, days 38 to 44))*

**Platt scaling.** Training with a weighted loss (Chapter 67) tells the model fraud is 50 times commoner than it is, so its scores are far too high. Platt scaling fits two numbers, a and b, so that sigmoid(a·z + b) matches outcomes on data the model did not train on, where z is the model's linear score. The function is increasing, so the order of transactions, and every ranking metric, stays the same.

**Error analysis.** Averages hide who the model fails. Slice results by fraud kind, channel and customer group, then read the misses and the false alarms individually: they show which feature is missing.

### 70.4 Worked example

The weighted-loss model on days 38 to 44, before and after Platt scaling fitted on days 30 to 37 (49 frauds happened):

| Score band | Weighted: transactions, mean score, fraud rate | After Platt: transactions, mean score, fraud rate |
| --- | --- | --- |
| 0.20 to 1 | 212, 0.813, 0.222 | 40, 0.669, 0.525 |
| 0.05 to 0.20 | 48, 0.117, 0.042 | 34, 0.087, 0.088 |
| 0.01 to 0.05 | 68, 0.024, 0.000 | 284, 0.018, 0.088 |
| Sum of scores | 180.1 | 46.7 |

Before scaling, the model expected nearly four times the frauds that happened. After scaling, the total is close and the top band is roughly right; the small bands are noisy, because 49 frauds spread over four bands leave few in each.

### 70.5 Trade-offs in practice

- **Platt or isotonic scaling.** Platt fits two numbers and needs little data; isotonic regression fits any increasing curve and needs many frauds to avoid overfitting.
- **Calibration data.** It must come after the training days and before the test days; using the test days to calibrate makes the check meaningless.
- **Rules beside the model.** A rule the model cannot learn yet (a new scam pattern) is worth keeping; a rule for a signal the model already uses only adds false alarms.
- **Slice size.** A slice with ten frauds cannot show a difference of a few points; report counts, not just percentages.

### 70.6 Common mistakes

- **No baseline.** "PR-AUC 0.561" means nothing until the rules' figure sits beside it.
- **A baseline at a bad threshold.** Judge each scorer at its own best threshold.
- **Reading weighted scores as probabilities.** Recalibrate before anyone uses the number.
- **Ranking by rounded probabilities.** Very likely frauds round to exactly 1.0 and lose their order; rank by the linear score.
- **Only averages.** A model can be excellent on takeovers and poor on small scams.

### 70.7 The lab: baselines, calibration and slices

**Goal.** Compare the model with two baselines, check and fix the calibration of a weighted model, and find whom the model fails.

**Setup.** Python 3.11 or later, standard library only. The lab is `labs/ch70_fraud_baselines/baseline_lab.py`. The models train on days 0 to 29 and are tested on days 30 to 44, as in Chapter 67. The rules flag a transaction within a day of a SIM swap, from a new device, or to a new recipient for over three times the sender's usual amount.

Platt scaling, fitted by Newton's method on the model's linear score:

```python
def platt(z, y, steps=30):
    """Fit p = sigmoid(a * z + b) to held-out labels, where z is the model's
    linear score: Newton's method, halving the step whenever it would make the
    log loss worse. Returns the calibrating function."""
    a, b = 1.0, 0.0
    loss = _log_loss(z, y, a, b)
    for _ in range(steps):
        ga = gb = haa = hab = hbb = 0.0
        for zi, t in zip(z, y):
            q = smooth_sigmoid(a * zi + b)
            w = q * (1 - q)
            ga += (q - t) * zi
            gb += q - t
            haa += w * zi * zi
            hab += w * zi
            hbb += w
        det = haa * hbb - hab * hab
        if det <= 0:
            break
        da, db = (hbb * ga - hab * gb) / det, (haa * gb - hab * ga) / det
        step = 1.0
        while step > 1e-4:
            new = _log_loss(z, y, a - step * da, b - step * db)
            if new < loss:
                a, b, loss = a - step * da, b - step * db, new
                break
            step /= 2
        else:
            break
    return lambda zs: [smooth_sigmoid(a * zi + b) for zi in zs]
```

**Steps.**

1. Run `python -m labs.ch70_fraud_baselines.baseline_lab`.
2. Part A: compare the three scorers' PR-AUC and cost.
3. Part B: compare expected and actual frauds, and the Brier score, before and after Platt scaling.
4. Part C: read which frauds are caught and which honest transactions are flagged.
5. Make friction dearer and calibrate on fewer days: `--friction 2000 --split-day 35`.

**Results to expect.**

| Run | Result |
| --- | --- |
| Part A, rules | PR-AUC 0.055; 86 caught, 1,229 honest flagged; cost 1,509,800 |
| Part A, amount against usual only | PR-AUC 0.020; 69 caught, 3,890 honest flagged; cost 2,970,700 |
| Part A, logistic regression | PR-AUC 0.561; 97 caught, 280 honest flagged; cost 234,800 |
| Part B, plain log loss | expects 43.1 frauds, 49 happened; Brier 0.00127; PR-AUC 0.564 |
| Part B, weighted loss | expects 180.1; Brier 0.00445; PR-AUC 0.523 |
| Part B, weighted, then Platt | expects 46.7; Brier 0.00145; PR-AUC 0.523 |
| Part C, at threshold 0.030 | takeovers 32 of 32; scams 65 of 71; person to person 87 of 93; cash-outs 10 of 10; 280 honest flagged, 245 of them to a new recipient |
| `--friction 2000 --split-day 35` | rules cost 3,353,300, model 654,800; days 35 to 44: plain expects 57.9, weighted 262.9, after Platt 64.4; 64 happened |

The model costs about a sixth of what the rules cost. Platt scaling brings the weighted model's expected frauds from 180.1 to 46.7 without changing its PR-AUC. The misses are all scams, and the false alarms are mostly transfers to new recipients: the model struggles to tell a scam payment from an honest first payment.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can say why the rules flag so many honest transactions.
- [ ] I can say why Platt scaling leaves PR-AUC unchanged.
- [ ] I can say what the misses have in common.

### 70.8 Exercises and review questions

**Recall**

1. Why compare a model with baselines, and at what threshold?
2. What does it mean for a score to be calibrated, and how do you check it?
3. Why can Platt scaling not change PR-AUC?

**Extend the lab**

4. Print the reliability bands for the weighted model before and after Platt scaling. Which bands improve?
5. Add a rule on top of the model that always flags a transaction within a day of a SIM swap. Does the cost fall?
6. List the frauds the model misses, with their amount, amount against usual, recipient and recipient's account age. What feature might catch them?

**Interview question**

7. "Your new fraud model beats the old rules offline. How do you convince the risk team, and what do you check before anyone treats its scores as probabilities?"

### 70.9 Summary and further reading

- Beat a baseline, each at its own best threshold, before claiming a model works.
- Check calibration with bands, expected counts and the Brier score; recalibrate on later data.
- Slice results and read the misses; they point to the next feature.

Further reading: John C. Platt, "Probabilistic Outputs for Support Vector Machines and Comparisons to Regularized Likelihood Methods", in A. Smola, P. Bartlett, B. Schölkopf and D. Schuurmans (eds.), *Advances in Large Margin Classifiers*, MIT Press, 2000, pages 61 to 74. Alexandru Niculescu-Mizil and Rich Caruana, "Predicting Good Probabilities with Supervised Learning", ICML 2005.

## Chapter 71: The training pipeline

*Needs: Chapters 67 to 70. Time: about 1 hour to read, 1 hour for the lab.*

### 71.1 The problem

Three months after launch, an investigator asks why the model let a fraud through, and the team cannot say which model was running. A notebook trained it on someone's laptop; the data has since been refreshed; retraining gives a different model. A training pipeline fixes this by making every model a recorded function of its inputs, and by letting a model into production only through a registry that checks it.

### 71.2 Learning goals

By the end of this chapter you will be able to:

- list what a training run depends on and record a hash of each;
- show when two runs give the same model, and find what silently changes it;
- keep an append-only log of runs and their results;
- promote models through a registry with automatic checks, and roll back;
- explain why one run's score is not enough to promote a model.

### 71.3 Core ideas

**A run is a function of its inputs.** The model depends on the config (loss, epochs, learning rate), the training data, the code, and the random seed. Fix all four and the weights come out the same, bit for bit; change any one and they may not. Record a hash of each, and a hash of the weights, so two runs can be compared at a glance.

**Data includes its order.** Stochastic gradient descent visits rows in a shuffled order that starts from the order it is given. A query without an ORDER BY can return the same rows in a different order and give a different model. Hash the rows in the order training sees them.

*Diagram: Record every input; promote only what passes the checks (Record every input; promote only what passes the checks (the lab's runs 9 to 12 and the registry's history))*

**The runs log and the registry.** Every run appends one record: its inputs' hashes, its weights' hash and its validation results. The registry is the short list of runs allowed into production, each with a version number; promotion and rollback add to its history and never erase it.

**Checks before promotion.** A challenger must pass automatic checks on matured labels (Chapter 68): calibration within a band, slices no worse (Chapter 70), and a ranking gain larger than chance. The last one is the hardest: one run's score includes luck from the seed.

### 71.4 Worked example

The same logistic regression, the same data, five seeds (validation days 30 to 37, 54 frauds):

| Seed | PR-AUC | Model hash |
| --- | --- | --- |
| 0 | 0.5579 | fc9e12800f6a |
| 0, again | 0.5579 | fc9e12800f6a |
| 1 | 0.4960 | 8f527eca8db4 |
| 2 | 0.5297 | c0b1d1748b1b |
| 3 | 0.5150 | 11cd23318443 |

The seed alone moves PR-AUC by 0.06, six times a 0.01 promotion margin. Any comparison of two single runs is partly a comparison of two seeds.

### 71.5 Trade-offs in practice

- **Bit-for-bit or statistically reproducible.** Fixed seeds and single-threaded training give identical weights; parallel training on GPUs often cannot, so record the spread instead. Even the language version matters: Python 3.12 made sum() of floats more exact, so the same code trained different weights on 3.11 and on 3.13 until the shared model code was changed to add floats in a plain loop. Record the environment with the run.
- **Snapshot or query.** Copying the training data costs storage; re-running a query is cheap but returns whatever the tables hold today.
- **Automatic or human promotion.** Checks catch the known failures; a person signs off the change that reaches customers.
- **Strict or loose margin.** A strict margin rejects real gains; a loose one promotes luck. Judge on several seeds or with a confidence interval (Chapter 73).

### 71.6 Common mistakes

- **Training from a notebook.** Nothing records what went in.
- **Unordered data.** The same rows in a new order make a new model.
- **Promoting on one run.** The winner may only have the luckier seed.
- **Validating on immature labels.** Recent frauds are not reported yet, so every model looks overconfident or the check is meaningless.
- **Overwriting the registry.** Without history there is nothing to roll back to.

### 71.7 The lab: a pipeline with a registry

**Goal.** Build a runs log and a registry; show what makes runs reproducible; promote and roll back models; rebuild a model from its record.

**Setup.** Python 3.11 or later, standard library only. The lab is `labs/ch71_fraud_pipeline/pipeline_lab.py`. Models train on days 0 to 29 and are validated on days 30 to 37, with the labels known by day 52. The runs log (`runs.jsonl`) and the registry (`registry.json`) go into a new temporary directory unless you pass `--runs-dir`.

One run, recorded:

```python
def run(config, runs_path, order="time"):
    """Train one model from `config` and append its record to the runs log."""
    d = snapshot(config["label_day"], order)
    params = {k: config[k] for k in ("loss", "epochs", "seed")}
    m = model.Logistic(**params).fit(d["train"]["X"], d["train"]["y"])
    y = d["test"]["y"]
    s, z = m.score(d["test"]["X"]), m.decision(d["test"]["X"])
    record = {
        "run": count_lines(runs_path) + 1,
        "config": config,
        "config_hash": sha(json.dumps(config, sort_keys=True)),
        "data_hash": data_hash(d["train"]["X"], d["train"]["y"]),
        "code_hash": sha(CODE.read_text()),
        "model_hash": sha(repr([round(w, 12) for w in m.w] + [round(m.b, 12)])),
        "pr_auc": round(model.pr_auc(y, z), 4),
        "expected": round(sum(s), 1),
        "actual": sum(y),
    }
    with open(runs_path, "a") as f:
        f.write(json.dumps(record, sort_keys=True) + "\n")
    return record
```

**Steps.**

1. Run `python -m labs.ch71_fraud_pipeline.pipeline_lab`.
2. Part A: compare the hashes and PR-AUC of runs with the same seed, other seeds, and the rows in another order.
3. Part B: read why each challenger is promoted or rejected.
4. Part C: compare the rebuilt champion's hashes with its record, then roll back.
5. Validate on immature labels with a stricter margin: `--margin 0.03 --label-day 38`.

**Results to expect.**

| Run | Result |
| --- | --- |
| Part A, seed 0 twice | same data and model hashes; PR-AUC 0.5579 both times |
| Part A, seeds 1 to 5 | five different models; PR-AUC 0.4960 to 0.5337 |
| Part A, seed 0 with rows sorted by sender | different data hash and model; PR-AUC 0.5638 |
| Part B, run 9 (log loss, 3 epochs, seed 0) | expects 52.6 of 54; promoted as version 1 |
| Part B, run 10 (weighted loss) | expects 245.6; rejected |
| Part B, run 11 (6 epochs) | PR-AUC 0.5637 but expects 33.6; rejected |
| Part B, run 12 (seed 10) | PR-AUC 0.5702; promoted as version 2 |
| Part C | data, code and model hashes the same when rebuilt; rollback history 1, 2, 1; 13 runs logged |
| `--margin 0.03 --label-day 38` | 20 frauds labelled; every run rejected on calibration; the registry is empty |

Recording the inputs makes a model reproducible; the registry's checks stop the weighted model, but they also stop the 6-epoch model, which beats version 1 but happened to be badly calibrated with seed 0, and they let in a challenger whose only change is its seed.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can name the four things a run depends on.
- [ ] I can say why sorting the rows changed the model.
- [ ] I can say why version 2 should not have been promoted.

### 71.8 Exercises and review questions

**Recall**

1. What must be recorded to rebuild a model exactly?
2. Why keep a registry with history, rather than a single "current model" file?
3. Why is one run's validation score not enough to promote a model?

**Extend the lab**

4. Train seeds 0 to 19. How wide is the spread, and how many seeds beat seed 0 by the margin?
5. Compare 3 and 6 epochs on the mean of seeds 0 to 4. Which is better, and does its calibration pass?
6. Change the label day in the config to 44 and to 40. Which changes the training data, according to the data hash?

**Interview question**

7. "Design the training and release process for a fraud model so that any model in production can be explained, rebuilt and rolled back."

### 71.9 Summary and further reading

- Record a hash of the config, data (in order), code and seed for every run, and log runs append-only.
- Promote through a registry with checks on matured labels, and keep the history for rollback.
- Judge challengers on several seeds or with confidence intervals; one run is partly luck.

Further reading: D. Sculley and others, "Hidden Technical Debt in Machine Learning Systems", NIPS 2015, pages 2503 to 2511. Eric Breck, Shanqing Cai, Eric Nielsen, Michael Salib and D. Sculley, "The ML Test Score: A Rubric for ML Production Readiness and Technical Debt Reduction", IEEE Big Data 2017.

## Chapter 72: Features and training-serving skew

*Needs: Chapters 66 to 71. Time: about 1 hour to read, 1 hour for the lab.*

### 72.1 The problem

The model was trained on features computed in batch from history. In production, a separate service computes the same features one transaction at a time, written by another team from a description in a ticket. If the two disagree, the model receives inputs it never saw in training, and nothing crashes: the scores are simply wrong. This chapter makes the disagreement visible and builds the guards against it.

### 72.2 Learning goals

By the end of this chapter you will be able to:

- describe a feature by its definition, window, owner and version in a registry;
- find training-serving skew by comparing served values with a batch recomputation;
- measure what a skew costs at the threshold chosen before launch;
- explain why a skew that touches few transactions can cost the most;
- refuse to serve a model whose feature versions do not match.

### 72.3 Core ideas

**A feature is a definition, not a column.** "Sender's transactions in the last 24 hours" fixes the window, the clock and what counts. "Transactions today" is a different feature with the same column name. A feature registry records, for each feature, its definition, window, version and owner, and the model records which versions it was trained on.

**Skew.** Training-serving skew is any difference between the values a model learned from and the values it is served. Common causes: two code paths (batch SQL and online code), different windows, a different statistic (mean for median), time zones, defaults for missing values, and stale copies of reference data.

*Diagram: The rarest training-serving mismatch costs the most (The rarest training-serving mismatch costs the most (four serving mistakes, days 30 to 44, at the launch threshold))*

**Why ranking metrics miss it.** Skew often shifts many scores a little in the same direction, which barely changes their order, so PR-AUC hardly moves. But the threshold was chosen on clean scores, so the number of alerts and the frauds caught change. And a skew can land exactly on the transactions that matter: new accounts, night transfers, first payments.

**One definition, checked.** The cure is to compute each feature with one piece of code for both training (replayed point in time) and serving, or to log served features and train on the logs. The guard is a skew check: recompute a sample of served features offline and alert on any mismatch.

### 72.4 Worked example

Four plausible mistakes in the serving code, on days 30 to 44, with the model and threshold chosen before launch (no skew: 97 frauds caught, cost 234,800):

| Mistake | Transactions whose feature differs | Frauds caught | Cost at threshold 0.030 |
| --- | --- | --- | --- |
| Mean instead of median of past amounts | 99.7% | 92 | 398,900 |
| Count since midnight instead of 24 hours | 44.2% | 95 | 280,300 |
| Hour read in UTC instead of East Africa Time | 8.9% | 98 | 219,400 |
| Account ages from a copy of the sign-up table taken at launch | 1.5% | 88 | 985,300 |

The stale copy changes only 838 transactions, but 11 of the 103 frauds are among them: fraud is nearly seven times as common there as overall. It costs four times as much as no skew.

### 72.5 Trade-offs in practice

- **Shared code or logged features.** Shared code keeps definitions identical but ties batch and online systems to one language; logging served features is exact but only starts when logging starts.
- **Exact or approximate features.** Online systems may approximate (a sketch for distinct counts); then train on the same approximation.
- **Freshness of reference data.** A copy is fast and cheap; a live lookup is fresh but adds latency (Chapter 74).
- **Check size and tolerance.** A larger sample finds rare mismatches; deterministic features should have zero tolerance.

### 72.6 Common mistakes

- **Two implementations from one description.** They will differ somewhere.
- **Judging skew by PR-AUC.** Check the feature values and the alert counts.
- **A tolerance for deterministic features.** Any mismatch is a bug.
- **Silent defaults.** A missing value replaced by a typical one hides the very cases that are new.
- **Changing a definition in place.** Give it a new version and retrain.

### 72.7 The lab: a serving service with four mistakes

**Goal.** Compute features again in a serving service, introduce four mistakes, measure what each costs, and catch them with a skew check and a feature registry.

**Setup.** Python 3.11 or later, standard library only. The lab is `labs/ch72_fraud_features/feature_lab.py`. Batch features come from `labs/fraud/data.py`; the serving service keeps its own state in memory and sees one transaction at a time. The model trains on days 0 to 29 and its threshold is chosen on days 30 to 44 with clean features.

The serving code, with the switches for the four mistakes:

```python
    def features(self, x):
        past = self.amounts[x.sender]
        if not past:
            usual = x.amount
        elif "mean" in self.skews:
            usual = sum(past) / len(past)
        else:
            usual = sorted(past)[len(past) // 2]
        st = self.times[x.sender]
        while st and st[0] < x.t - 24:
            st.popleft()
        if "day" in self.skews:
            midnight = math.floor(x.t / 24) * 24
            count = sum(1 for t in st if t >= midnight)
        else:
            count = len(st)
        ...
            signup = self.meta["signup"].get(x.recipient, -900)
            if "stale" in self.skews and signup > 30:
                signup = -900                     # not in the launch-day copy: the default
            age = x.t / 24 - signup
        ...
        hour = int((x.t - 3) % 24) if "utc" in self.skews else int(x.t % 24)
```

**Steps.**

1. Run `python -m labs.ch72_fraud_features.feature_lab`.
2. Part A: check that the serving code with no skew matches the batch features, then read how often each feature differs with the mistakes on.
3. Part B: compare PR-AUC, frauds caught and cost for each mistake at the launch threshold.
4. Part C: read the skew check's alerts and the registry's decisions.
5. Check only the stale copy with a looser tolerance: `--skews stale --tolerance 0.02`.

**Results to expect.**

| Run | Result |
| --- | --- |
| Part A, no skew | 0 features differ |
| Part A, all four mistakes | amount against usual 99.7%; sender's 24-hour count 44.2%; night 8.9%; recipient's account age 1.5% |
| Part B, no skew | PR-AUC 0.561; 97 caught, 280 honest flagged; cost 234,800 |
| Part B, since midnight / mean / UTC | costs 280,300 / 398,900 / 219,400; PR-AUC 0.569 / 0.568 / 0.547 |
| Part B, stale copy | PR-AUC 0.527; 88 caught, 225 honest flagged; cost 985,300 |
| Part B, all four | PR-AUC 0.524; 84 caught, 190 honest flagged; cost 1,141,000 |
| Part C, 574 sampled transactions, tolerance 1% | alerts on all four: 100.0%, 45.1%, 1.6%, 8.9% |
| Part C, registry | deploys with matching versions; refused after sender\_24h becomes version 2 |
| `--skews stale --tolerance 0.02` | no alert: the costliest mistake passes the check |

Skew barely moves PR-AUC, but it changes what the launch threshold catches, and the rarest mismatch costs most. The UTC mistake happens to lower the cost slightly; a mistake can help by luck and still be a mistake.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can say why PR-AUC rose with two of the mistakes while the cost rose too.
- [ ] I can say why the stale copy hurts scams more than takeovers.
- [ ] I can say what tolerance a skew check should use for these features.

### 72.8 Exercises and review questions

**Recall**

1. What is training-serving skew, and what causes it?
2. What does a feature registry record, and how does it prevent skew?
3. Why can a skew raise costs while PR-AUC stays the same?

**Extend the lab**

4. Count frauds caught by kind with correct and with stale account ages. How many transactions does the stale copy change, and how many frauds are among them?
5. Run the skew check on the stale copy with tolerance 0, sampling every 50th, 200th and 1,000th transaction. When is it caught?
6. Train and serve the model on the mean instead of the median. Is the mean a worse feature?

**Interview question**

7. "Your fraud model performed well offline and badly in production, with no errors in the logs. How do you find out whether training-serving skew is the cause, and how do you prevent it?"

### 72.9 Summary and further reading

- Give each feature one definition, a version and an owner, and compute it with the same code for training and serving.
- Check served features against a batch recomputation, with zero tolerance for deterministic features.
- Judge skew by feature values and alert counts, not by PR-AUC.

Further reading: Martin Zinkevich, "Rules of Machine Learning: Best Practices for ML Engineering", Google, rules 29 to 37 (training-serving skew). Eric Breck and others, "The ML Test Score" (Chapter 71), the tests on data and features.

## Chapter 73: Measuring with uncertainty

*Needs: Chapters 67, 69 and 71. Time: about 1 hour to read, 1 hour for the lab.*

### 73.1 The problem

The team wants to replace the 3-epoch model with a 6-epoch one: its PR-AUC is 0.569 against 0.561. Then the product manager proposes an online test: half the customers on each model for two weeks. Both plans assume that the numbers mean more than they do. A test set with 103 frauds, and an experiment that sees seven frauds a day, carry a lot of luck. This chapter measures how much.

### 73.2 Learning goals

By the end of this chapter you will be able to:

- put a bootstrap confidence interval on a metric, and on the difference between two models;
- say whether a test set can separate two models;
- compute how many frauds, and so how many days, an online test needs;
- run an A/A test and read what it says about the set-up;
- explain why looking at an experiment every day invents winners.

### 73.3 Core ideas

**Bootstrap intervals.** Draw a new test set of the same size from the old one, with replacement; recompute the metric; repeat a few hundred times. The middle 95% of the values is a confidence interval. It shows how much the metric would move on another, equally likely, test set.

**Paired comparison.** Two models scored on the same transactions share most of their luck. Resample once and score both on the same resample: the interval on the difference is much narrower than the two intervals suggest.

*Diagram: Rare fraud means wide intervals, and daily peeking invents winners (Rare fraud means wide intervals, and daily peeking invents winners (bootstrap intervals on days 30 to 44; 200 A/A tests on days 30 to 59))*

**Power.** For fraud, the sample size is the number of frauds, not transactions. Detecting a catch rate of 90% against 85% needs about 680 frauds in each arm. At seven frauds a day, that is months, not weeks.

**A/A tests and peeking.** Give both arms the same model: any "significant" difference is a false alarm, and about 5% of such tests should show one. Checking every day and stopping at the first p below 0.05 gives the noise thirty chances to cross the line.

### 73.4 Worked example

The 3-epoch and 6-epoch models on days 30 to 44 (103 frauds), 200 bootstrap resamples:

|  | PR-AUC | 95% interval |
| --- | --- | --- |
| 3 epochs | 0.561 | 0.468 to 0.644 |
| 6 epochs | 0.569 | 0.473 to 0.646 |
| 6 minus 3, paired | +0.007 | -0.047 to +0.053 |

The difference is less than a twentieth of the width of either interval, and its own interval includes zero. The 6-epoch model is ahead on 65% of resamples: a little better than a coin.

### 73.5 Trade-offs in practice

- **Offline or online.** Offline comparisons on long held-out periods use every fraud at once; online tests measure real effects (customer behaviour, latency) but see frauds slowly.
- **Metric choice.** Catch rate needs frauds; the false-alarm rate uses every honest transaction and reaches significance much faster, which makes it a good guardrail.
- **Fixed horizon or sequential.** A fixed horizon is simple; a sequential design allows early stopping with a stricter bar at each look.
- **Unit of randomisation.** Splitting by customer avoids one customer seeing both models; then analyse by customer.

### 73.6 Common mistakes

- **Single numbers.** Report the interval, and for comparisons the paired interval.
- **Underpowered tests.** A two-week test of a small fraud improvement is mostly noise; work out the duration first.
- **Peeking.** Stopping at the first good-looking day multiplies false winners.
- **Counting transactions as independent** when customers were randomised.
- **No A/A test.** It is the cheapest check that the experiment machinery is honest.

### 73.7 The lab: intervals, power and A/A tests

**Goal.** Put intervals on two models' PR-AUC and on their difference; work out how long an online test must run; and run A/A tests with and without daily peeking.

**Setup.** Python 3.11 or later, standard library only. The lab is `labs/ch73_fraud_measurement/measure_lab.py`. Part A uses the 3- and 6-epoch models (seed 0) on days 30 to 44. Part B assumes a catch rate of 85% for the current model. Part C trains on days 0 to 29, splits customers into two arms by a salted hash and compares the share of honest transactions flagged on days 30 to 59.

The paired bootstrap; each resample is a list of counts, so it needs one pass instead of a sort:

```python
def bootstrap(y, a, b=None, resamples=200, seed=73):
    """Resample transactions with replacement (as counts, so each resample
    costs one pass, not a sort). Returns the sorted PR-AUCs of `a`, or of
    a - b when `b` is given (both scored on the same resample)."""
    rng = random.Random(seed)
    n = len(y)
    oa = sorted(range(n), key=lambda i: -a[i])
    ob = sorted(range(n), key=lambda i: -b[i]) if b is not None else None
    out = []
    for _ in range(resamples):
        w = [0] * n
        for _ in range(n):
            w[rng.randrange(n)] += 1
        va = weighted_pr_auc(oa, y, w)
        out.append(va - weighted_pr_auc(ob, y, w) if b is not None else va)
    return sorted(out)
```

**Steps.**

1. Run `python -m labs.ch73_fraud_measurement.measure_lab`.
2. Part A: compare the two intervals with the paired interval on the difference.
3. Part B: read how many frauds and days the online test needs, and its power after 14, 30 and 90 days.
4. Part C: compare the share of A/A tests called significant once at the end and with daily peeking.
5. Look for a bigger improvement with fewer A/A tests and resamples: `--lift 0.1 --salts 50 --resamples 100`.

**Results to expect.**

| Run | Result |
| --- | --- |
| Part A, 3 epochs | PR-AUC 0.561, interval 0.468 to 0.644 |
| Part A, 6 epochs | PR-AUC 0.569, interval 0.473 to 0.646 |
| Part A, 6 minus 3, paired | +0.007, interval -0.047 to +0.053; 6 epochs ahead in 65% of resamples |
| Part B, 85% against 90% | 683 frauds per arm, about 199 days; power 13% / 20% / 47% after 14 / 30 / 90 days |
| Part C, tested once after 30 days | 8.0% of 200 A/A tests significant |
| Part C, tested daily | 31.5% significant |
| `--lift 0.1 --salts 50 --resamples 100` | 138 frauds per arm, about 41 days; power 40% / 68% / 99%; A/A 6.0% once, 38.0% with daily peeking |

The two models cannot be told apart on this test set; a two-week online test would detect a five-point improvement in catch rate only 13% of the time; and daily peeking turns 5% false alarms into about a third.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can say why the paired interval is narrower than the two separate ones.
- [ ] I can say why power depends on frauds, not transactions.
- [ ] I can say why the once-at-the-end A/A rate is 8.0% rather than 5%.

### 73.8 Exercises and review questions

**Recall**

1. How do you compute a bootstrap confidence interval for PR-AUC?
2. Why compare two models with a paired bootstrap?
3. What is power, and what limits it in a fraud experiment?

**Extend the lab**

4. Put a paired interval on Chapter 71's promotion: seed 10 against seed 0 on days 30 to 37.
5. Analyse the A/A tests per customer instead of per transaction. What share is significant?
6. Look every day but require p below 0.05/30 at each look. What share of A/A tests is significant now?

**Interview question**

7. "Product wants a two-week A/B test of the new fraud model. How do you design it, and what would you tell them about what it can show?"

### 73.9 Summary and further reading

- Report every metric with an interval; compare models with a paired interval.
- Size experiments by the number of frauds they will see; use false alarms and latency as faster guardrails.
- Randomise and analyse by customer, run an A/A test, and decide in advance when to look.

Further reading: Bradley Efron and Robert J. Tibshirani, *An Introduction to the Bootstrap*, Chapman and Hall, 1993. Ron Kohavi, Diane Tang and Ya Xu, *Trustworthy Online Controlled Experiments*, Cambridge University Press, 2020, chapter 19 (the A/A test).

## Chapter 74: Integration: latency, fallbacks and safe rollout

*Needs: Chapters 67 to 73. Time: about 1 hour to read, 1 hour for the lab.*

### 74.1 The problem

The model is ready; now it must sit in the payment path. A customer sending money waits while the fraud check fetches features and scores the transaction. Most checks take milliseconds; some take far longer. The team must decide how long a payment waits, what happens when the check is late, how to replace the model without hurting customers, and how to promise a level of service. Each decision has a cost that can be measured before launch.

### 74.2 Learning goals

By the end of this chapter you will be able to:

- read a latency distribution by its tail, not its median;
- choose a timeout and a fallback by what late requests actually are;
- compare a canary with a shadow deployment for catching a faulty version;
- set a latency SLO and read an error budget;
- explain why a new model version must ship with its own threshold.

### 74.3 Core ideas

**Tail latency.** A check that is 18 ms at the median can be 300 ms at the 99th percentile, because a few requests miss the cache and go to the database. Every payment pays the check's latency, so the tail sets the experience.

**Timeouts and fallbacks.** A payment cannot wait forever: after a timeout it must be allowed, held, or decided another way, such as by rules. Which is best depends on what the late requests are. Here they are first payments to new recipients, whose features are not cached yet, and that is where fraud concentrates.

*Diagram: Plan for the late check, and test new versions in shadow (Plan for the late check, and test new versions in shadow (fallback costs and hours to stop a faulty version, days 30 to 44))*

**Canary and shadow.** A canary gives the new version to a small share of customers and compares the groups; because the groups are different people and alerts are rare, it is slow to see a problem. Shadow mode runs the new version on all traffic without acting on it and compares decisions on the same transactions: a paired comparison (Chapter 73), far more sensitive.

**SLOs and error budgets.** A service level objective such as "95% of checks answered by the model within 100 ms" allows 5% of checks to miss. That allowance is the error budget; when it runs low, reliability work comes before new features.

### 74.4 Worked example

The check on days 30 to 44 with a 100 ms timeout: 1,799 of 54,246 checks (3.32%) are late, and 19 of the 103 frauds are among them. The cost of each choice for the late checks (model threshold 0.030, 500 per honest transaction flagged):

| Late checks are | Frauds caught | Honest flagged or held | Cost |
| --- | --- | --- | --- |
| waited for (no timeout) | 97 | 280 | 234,800 |
| allowed | 79 | 204 | 2,236,600 |
| held for review | 98 | 1,984 | 1,078,800 |
| decided by the rules | 94 | 443 | 597,800 |

Failing open looks harmless because only 3% of checks are late, but those 3% hold almost a fifth of the frauds: it costs nearly ten times as much as waiting.

### 74.5 Trade-offs in practice

- **Timeout length.** A longer timeout means fewer fallbacks and slower payments; the product decides how long a customer will wait.
- **Fallback.** Rules are cheap and always available; holding is safe but costly in customer friction; allowing is free until fraudsters learn to make checks slow.
- **Canary or shadow.** A canary tests the real effect on customers; shadow mode finds differences quickly but needs double the scoring capacity.
- **SLO strictness.** A tighter SLO forces more reliability work; a looser one lets problems hide.

### 74.6 Common mistakes

- **Reporting the median.** Report p99 and p99.9.
- **Failing open by default.** Measure what late requests are first.
- **Shipping a model without its threshold.** A new version's scores mean something new.
- **Judging a canary by early noise.** Use a proper test, decided in advance, and an A/A check.
- **An SLO no one acts on.** The error budget must change priorities when it runs out.

### 74.7 The lab: the check in the payment path

**Goal.** Simulate the check's latency and compare fallbacks; catch a faulty version with a canary and in shadow; measure an SLO and its error budget.

**Setup.** Python 3.11 or later, standard library only. The lab is `labs/ch74_fraud_integration/integration_lab.py`. Each check's latency is a feature lookup (8 ms typical), the model and the network; a lookup misses the cache 0.2% of the time, or 30% of the time for a first payment to a recipient, and a miss adds 50 to 400 ms. The model and threshold are Chapter 67's. Version 2 is the class-weighted model shipped with version 1's threshold.

The shadow comparison, on the same transactions:

```python
def shadow(new, z_stop=3.29):
    """The new version scores every transaction without acting. Every hour,
    compare decisions on the same transactions: b = only the new version
    alerts, c = only the old one; stop when |b - c| / sqrt(b + c) > z_stop."""
    st = setup()
    txns, old, thr = st["d"]["test"]["txns"], st["s"], st["thr"]
    ends = set(hourly(txns))
    b = c = 0
    for i, x in enumerate(txns):
        b += new[i] >= thr and old[i] < thr
        c += old[i] >= thr and new[i] < thr
        if i in ends and b + c and abs(b - c) / math.sqrt(b + c) > z_stop:
            return int(x.t) - 30 * 24 + 1
    return None
```

**Steps.**

1. Run `python -m labs.ch74_fraud_integration.integration_lab`.
2. Part A: read the latency percentiles, how many late checks are frauds, and the cost of each fallback.
3. Part B: compare the hours each check takes to stop version 2, and whether it stops changes it should not.
4. Part C: read the SLO compliance by day and the error budget used.
5. Wait longer and use a bigger canary: `--timeout-ms 300 --canary-share 0.2`.

**Results to expect.**

| Run | Result |
| --- | --- |
| Part A, latency | p50 17.7 ms, p99 322.6 ms, p99.9 409.3 ms |
| Part A, 100 ms timeout | 1,799 late (3.32%), 19 frauds; costs: wait 234,800, allow 2,236,600, hold 1,078,800, rules 597,800 |
| Part B, alerts at version 1's threshold | version 1: 377 (97 frauds); version 2: 661 (103); reseeded: 312 (84) |
| Part B, 5% canary | version 2 stopped after 159, 88 and 63 h; no change never stopped |
| Part B, shadow | version 2 stopped after 13 h; reseeded after 157 h |
| Part C, SLO 95% within 100 ms | day 37: 85.702%; other days 95.613% or better; 81% of the budget used, 16 points by the incident |
| `--timeout-ms 300 --canary-share 0.2` | 656 late (1.21%), 5 frauds; rules fallback 346,800; 20% canary 108, 92, 63 h; budget 29% used |

The late checks are the risky ones, so what happens to them matters as much as how many there are. Shadow mode stops the faulty version in half a day; the canary takes days. The reseeded model is caught too: it raises fewer alerts and catches 13 fewer frauds, a real difference. Most of the error budget goes on everyday cache misses, not the incident.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can say why allowing late payments costs so much.
- [ ] I can say why shadow mode is faster than the canary.
- [ ] I can say what spent most of the error budget.

### 74.8 Exercises and review questions

**Recall**

1. Why does tail latency matter more than median latency for a check in the payment path?
2. What are the choices when the check is late, and how do you choose?
3. What is the difference between a canary and a shadow deployment?

**Extend the lab**

4. Try timeouts of 50, 100, 200, 300 and 500 ms with the rules fallback. How do lateness and cost change?
5. Fetch the recipient's features when the payment form opens, so a first payment misses the cache only 2% of the time. What happens to lateness, cost and the error budget?
6. Give version 2 its own threshold, chosen to raise as many alerts as version 1. How many frauds does it catch, and does the shadow comparison stop it?

**Interview question**

7. "Design how the fraud model plugs into the payment flow: latency budget, failure handling, and how you roll out a new version safely."

### 74.9 Summary and further reading

- Budget for tail latency; choose the timeout's fallback by measuring what late requests are.
- Ship each model with its threshold; compare versions in shadow on the same traffic, then canary with automatic rollback.
- Set SLOs with error budgets, and fix the chronic causes that spend them.

Further reading: Betsy Beyer, Chris Jones, Jennifer Petoff and Niall Richard Murphy (eds.), *Site Reliability Engineering*, O'Reilly, 2016, chapter 4 (service level objectives). Jeffrey Dean and Luiz André Barroso, "The Tail at Scale", *Communications of the ACM* 56(2), 2013.

## Chapter 75: Monitoring and retraining

*Needs: Chapters 66 to 74. Time: about 1 hour to read, 1 hour for the lab.*

### 75.1 The problem

The model went live on day 30 and worked. On day 45 the takeover gangs changed their habits: instead of moving the money within hours of the SIM swap, they wait one or two days, so the swap is no longer "in the last 24 hours" when the money moves. Nothing breaks, no error is logged, and the dashboards stay green. This chapter asks which signals would have shown the change, how soon, and what retraining can and cannot fix.

### 75.2 Learning goals

By the end of this chapter you will be able to:

- compute the population stability index (PSI) for inputs and scores;
- explain why input drift can miss a change in a rare class and alarm on a harmless one;
- measure performance as labels arrive, and say how mature each figure is;
- compare retraining policies on the same days;
- recognise when a feature, not more data, is what is missing.

### 75.3 Core ideas

**Drift monitoring.** PSI compares the share of values in each bin today with the share at training time. It needs no labels, so it is available at once. But fraud is two transactions in a thousand: a change in how fraudsters behave hardly moves any input distribution, while ordinary changes in honest behaviour can move them a lot.

**Performance monitoring with delayed labels.** Recall and losses are what matter, and they need labels, which arrive days or weeks later. A recall figure for last week uses only the frauds reported so far, which are the quickly reported kinds; show each figure with its maturity and revise it as labels arrive.

*Diagram: The drift alarm watched the wrong thing; recall showed the change (The drift alarm watched the wrong thing; recall showed the change (version 1, final recall and largest new\_recipient PSI per 5-day window))*

**Retraining.** Retraining on recent data lets the model learn new patterns, but only patterns its features can express and only once examples have been reported. Waiting for labels to mature makes training data complete but old; using fresh labels makes it current but incomplete.

**Which feature changed meaning.** When performance falls for one kind of fraud, ask what that kind now looks like. Here swap\_24h stopped describing takeovers; a 72-hour version does.

### 75.4 Worked example

Version 1's recall by 5-day window, as known three days after the window ends and after all labels have arrived:

| Transactions on days | Known 3 days later | Final | Takeovers caught (final) |
| --- | --- | --- | --- |
| 30 to 34 | 19/20 = 95% | 38/39 = 97% | 14/14 |
| 35 to 39 | 12/12 = 100% | 21/24 = 88% | 5/5 |
| 40 to 44 | 21/21 = 100% | 38/40 = 95% | 13/13 |
| 45 to 49 | 15/26 = 58% | 39/52 = 75% | 9/20 |
| 50 to 54 | 20/32 = 62% | 31/46 = 67% | 13/25 |
| 55 to 59 | 10/31 = 32% | 17/45 = 38% | 7/25 |

The early figures are rough, but the fall after day 45 is visible within days, and the takeover column says where it comes from. Over the same days no input's PSI moved for this reason.

### 75.5 Trade-offs in practice

- **Drift alarms.** Cheap and immediate, but they alarm on harmless changes and miss rare-class changes; use them to investigate, not to page someone.
- **Fresh or mature labels.** Fresh labels show new patterns sooner; mature labels are complete. The best choice depends on how fast fraud changes and how late it is reported.
- **Scheduled or triggered retraining.** A schedule is predictable; triggers react faster but need trustworthy signals.
- **Retrain or redesign.** More data cannot teach a model a pattern its features cannot express.

### 75.6 Common mistakes

- **Treating no drift as no problem.** A rare class can change without moving any input.
- **Paging on PSI.** Alarms on harmless drift teach people to ignore alarms.
- **Reporting immature recall as final.** Show how many labels each figure rests on.
- **Retraining on mature labels only** when the world is changing fast.
- **Retraining blindly.** Check the retrained model like any new version (Chapters 71 and 74).

### 75.7 The lab: three ways to watch the model

**Goal.** Watch version 1 on days 30 to 59 by input drift and by delayed recall, and compare three retraining policies on days 45 to 59.

**Setup.** Python 3.11 or later, standard library only. The lab is `labs/ch75_fraud_monitoring/monitor_lab.py`. Version 1 is trained on days 0 to 29 and uses the threshold 0.030 from Chapter 67. PSI uses ten bins from the training days' deciles. Retraining every 5 days uses all days so far with the labels reported so far; the new feature swap\_72h is true when the SIM was swapped in the 72 hours before.

Recall as known at the time, and final:

```python
def part_b(window=5, lag=3):
    """Recall of version 1 per 5-day window of transactions: as known `lag`
    days after the window ends (only frauds reported by then), and final.
    Also takeovers caught, final."""
    st = deployed()
    txns, s = st["d"]["test"]["txns"], st["s"]
    out = []
    for w0 in range(30, 60, window):
        frauds = [(x, p) for x, p in zip(txns, s) if x.fraud and w0 <= x.day < w0 + window]
        known = [(x, p) for x, p in frauds if x.reported_at <= (w0 + window + lag) * 24]
        tk = [(x, p) for x, p in frauds if x.fraud_kind == "takeover"]
        out.append((w0, len(known), sum(p >= THRESHOLD for _, p in known), len(frauds),
                    sum(p >= THRESHOLD for _, p in frauds), len(tk), sum(p >= THRESHOLD for _, p in tk)))
    return out
```

**Steps.**

1. Run `python -m labs.ch75_fraud_monitoring.monitor_lab`.
2. Part A: read which inputs drift, why, and which alarms fire.
3. Part B: compare recall known three days after each window with the final recall, and the takeovers caught.
4. Part C: compare the cost of keeping version 1, retraining every 5 days, and retraining with swap\_72h.
5. Lower the alarm level, wait longer for labels and retrain once: `--alarm 0.1 --lag 7 --every 15`.

**Results to expect.**

| Run | Result |
| --- | --- |
| Part A, PSI | score max 0.048 before day 45, 0.068 after; swap\_24h at most 0.004; new\_recipient 0.181 and 0.231 |
| Part A, first payments | 24.8% of transactions on days 0 to 29, 11.4% on 30 to 44, 9.3% on 45 to 59 |
| Part A, alarms at 0.2 | new\_recipient on days 50, 51, 56 and 59 only |
| Part B | recall known 3 days later: 95%, 100%, 100%, then 58%, 62%, 32%; final 97%, 88%, 95%, then 75%, 67%, 38% |
| Part C, keep version 1 | cost 1,492,300; 87 caught, 239 honest flagged; takeovers 29 of 70 |
| Part C, retrain every 5 days | cost 1,446,500; 92 caught, 334 honest flagged; takeovers 33 of 70 |
| Part C, retrain + swap\_72h | cost 1,216,700; 100 caught, 327 honest flagged; takeovers 41 of 70 |
| `--alarm 0.1 --lag 7 --every 15` | new\_recipient alarms on 29 of 30 days; retraining once costs 1,174,800; with swap\_72h 1,779,500 (15 takeovers) |

The only drift alarm is about a harmless change; recall, even read early, shows the real one. Retraining helps a little; the new feature helps more, once the new pattern is in the training data.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can say why new\_recipient drifts and why it does not matter.
- [ ] I can say why the early recall figures differ from the final ones.
- [ ] I can say why swap\_72h failed when the model was retrained only on day 45.

### 75.8 Exercises and review questions

**Recall**

1. How is PSI computed, and what does a large value mean?
2. Why did input drift miss the change on day 45?
3. Why must recall be reported with its label maturity?

**Extend the lab**

4. Count version 1's alerts per day before and after day 45. Could alert volume alone have raised the alarm?
5. Retrain every 5 days, but only on days whose labels are at least 14 days old. How does it compare?
6. Compare takeovers caught per window by version 1 and by retraining with swap\_72h. When does the new feature start to help?

**Interview question**

7. "How would you monitor a fraud model in production, and how would you decide when and how to retrain it?"

### 75.9 Summary and further reading

- Drift monitoring is cheap and fast but blind to rare-class change; use it to investigate.
- Monitor outcomes by fraud kind, with label maturity shown, and the frauds customers report that the model missed.
- Retrain on fresh labels through the registry and shadow checks; when one kind of fraud slips, look for the feature that changed meaning.

Further reading: João Gama, Indrė Žliobaitė, Albert Bifet, Mykola Pechenizkiy and Abdelhamid Bouchachia, "A Survey on Concept Drift Adaptation", *ACM Computing Surveys* 46(4), 2014. Andrea Dal Pozzolo and others, "Credit Card Fraud Detection: A Realistic Modeling and a Novel Learning Strategy", *IEEE Transactions on Neural Networks and Learning Systems* 29(8), 2018 (delayed labels in fraud detection).

## Chapter 76: Serving at scale

*Needs: Chapters 66 to 75. Time: about 1 hour to read, 1 hour for the lab.*

### 76.1 The problem

The lab network has 3,240 customers; the real service has millions, and its busiest hour sets the bill. The team must decide how many machines the fraud check needs, whether to score requests one at a time or in batches, and whether a smaller, 8-bit version of the model is safe to run. Each choice trades cost against latency or accuracy, and each can be measured before it reaches customers.

### 76.2 Learning goals

By the end of this chapter you will be able to:

- size a service from its peak request rate and the work per request;
- explain why latency rises steeply as load nears capacity;
- use micro-batching to share fixed per-call work, and cap the wait it adds;
- quantize a model to 8-bit integers and count the decisions that change;
- choose quantization ranges that keep rare, strong signals.

### 76.3 Core ideas

**Capacity from the peak.** Requests per second at the busiest time, times the work per request, divided by what one core can do, gives the offered load. Near 100% the queue grows quickly and the tail latency explodes; above it, without limit. Plan for the peak with headroom, plus a spare for a failed machine.

**Micro-batching.** Much of a call's cost is fixed: parsing, fetching features, setting up the model. Scoring several waiting requests in one call shares that cost. A request may wait for company, so batching needs a cap on the wait.

*Diagram: Batch to share fixed work; quantize without clipping the evidence (Batch to share fixed work; quantize without clipping the evidence (2 cores at the busiest hour; 8-bit model on days 30 to 44))*

**Quantization.** Storing weights, and perhaps inputs, as 8-bit integers with a scale makes a model four times smaller than 32-bit floats and lets it use faster integer arithmetic. Each value is rounded, and values outside the chosen range are clipped; what matters is how many decisions change at the operating threshold.

**Ranges and rare signals.** A range that covers 99% of values sounds safe, but in fraud the 1% beyond it holds the evidence: a SIM swap or a new device is rare by nature.

### 76.4 Worked example

The busiest hour of the lab network has 404 checks. Scaled to 30 million customers that is 404 × 30,000,000 / 3,240 / 3,600, about 1,039 checks a second. Each call costs 1.5 ms of fixed work plus 0.1 ms per request:

| Plan | Offered load | p99 latency |
| --- | --- | --- |
| 2 cores, one request a call | 82.9% | 11.2 ms |
| 3 cores, one request a call | 55.3% | 3.5 ms |
| 4 cores, one request a call | 41.4% | 2.5 ms |
| 2 cores, up to 8 a call within 2 ms | 30.5% | 4.1 ms |

Two cores are enough on paper but slow at the tail; batching makes them comfortable.

### 76.5 Trade-offs in practice

- **Headroom against cost.** Spare capacity absorbs peaks and failures; it costs money every hour it is idle.
- **Batch size and wait.** Bigger batches save more work at high traffic; the wait cap bounds what a request pays at low traffic.
- **Smaller models.** Quantization saves memory and time; it must be checked at the threshold, on recent traffic, in shadow (Chapter 74).
- **Scale up or out.** Bigger machines are simple; more machines add resilience and need load balancing.

### 76.6 Common mistakes

- **Sizing from the average.** The busiest hour, salary days and holidays decide.
- **Reading utilisation without latency.** At 80% the tail can already be several times the service time.
- **Batching without a wait cap.** At quiet times requests wait for company that never comes.
- **Judging quantization by average error.** Count changed decisions at the threshold.
- **Percentile ranges for rare flags.** They clip exactly the values that mark fraud.

### 76.7 The lab: capacity, batching and an 8-bit model

**Goal.** Size the fraud check for a national service, compare plain and batched serving, and measure what 8-bit quantization does to decisions.

**Setup.** Python 3.11 or later, standard library only. The lab is `labs/ch76_fraud_serving/serving_lab.py`. Requests arrive at random (Poisson) at the peak rate for 30 simulated seconds and share one queue in front of the cores. The cost per call (1.5 ms fixed, 0.1 ms per request) is an assumption, not a measurement. Part C quantizes the Chapter 67 model and scores days 30 to 44 at its threshold, 0.030.

The serving simulation:

```python
def simulate(rate, cores, batch=1, wait_ms=0.0, per_call_ms=1.5, per_item_ms=0.1, seconds=30, seed=76):
    """Poisson arrivals at `rate` per second to `cores` workers sharing one
    queue. A free worker takes up to `batch` waiting requests; if fewer are
    waiting it holds the oldest for at most `wait_ms` for more to arrive.
    A call costs `per_call_ms` plus `per_item_ms` per request.
    Returns latencies in ms (queueing + batching + service) and the offered
    load: work divided by what the cores can do while requests arrive. Above
    100% the queue grows without limit."""
    rng = random.Random(seed)
    arrivals, t = [], 0.0
    while t < seconds * 1000:
        t += rng.expovariate(rate / 1000)
        arrivals.append(t)
    free = [0.0] * cores                    # time each worker becomes free (a heap)
    heapq.heapify(free)
    lat, busy, i, n = [], 0.0, 0, len(arrivals)
    while i < n:
        ready = max(heapq.heappop(free), arrivals[i])
        # start when the batch is full or the oldest request has waited wait_ms, never before ready
        full = arrivals[i + batch - 1] if i + batch - 1 < n else float("inf")
        start = max(ready, min(full, arrivals[i] + wait_ms)) if batch > 1 else ready
        j = i + 1
        while j < n and j - i < batch and arrivals[j] <= start:
            j += 1
        service = per_call_ms + per_item_ms * (j - i)
        done = start + service
        busy += service
        lat.extend(done - a for a in arrivals[i:j])
        heapq.heappush(free, done)
        i = j
    return lat, busy / (cores * arrivals[-1])
```

**Steps.**

1. Run `python -m labs.ch76_fraud_serving.serving_lab`.
2. Part A: read the peak rate, and the offered load and p99 latency for 2 to 8 cores.
3. Part B: compare one request a call with batches, and with a long wait.
4. Part C: count the decisions each 8-bit version changes, and their cost.
5. Double the customers and use percentile ranges: `--customers 60000000 --input-range p99`.

**Results to expect.**

| Run | Result |
| --- | --- |
| Part A | 1,039 checks a second; 2 / 3 / 4 / 6 / 8 cores: load 82.9% / 55.3% / 41.4% / 27.6% / 20.7%; p99 11.2 / 3.5 / 2.5 / 1.6 / 1.6 ms |
| Part B, 2 cores | one a call: p99 11.2 ms; up to 8 or 32 within 2 ms: load 30.5%, p99 4.1 ms; up to 32 within 10 ms: load 12.0%, mean 8.2 ms, p99 13.1 ms |
| Part C, 8-bit weights | 10 decisions changed; 96 caught, 289 honest flagged; cost 273,900 (float 234,800) |
| Part C, 8-bit weights and inputs, largest-value ranges | 13 changed; 97 caught, 293 honest flagged; cost 241,300 |
| `--customers 60000000 --input-range p99` | 2,078 a second; 2 and 3 cores overloaded (load 165.9%, 110.6%); 4 cores 83.0%, p99 5.9 ms; batching on 2 cores 41.2%, 4.2 ms; 99th-percentile ranges change 85 decisions, cost 817,600 |

Latency stays near the service time until the load is high, then climbs fast; batching cuts the work per request by more than half. An 8-bit model with ranges that cover every training value changes about a dozen of 54,246 decisions; ranges cut at the 99th percentile change 85 and more than triple the cost.

**Check your work.**

- [ ] My numbers match the table.
- [ ] I can say why 2 cores have a p99 of 11.2 ms although the service time is 1.6 ms.
- [ ] I can say why a 10 ms batching wait raised latency.
- [ ] I can say which features the 99th-percentile ranges clipped, and why that matters.

### 76.8 Exercises and review questions

**Recall**

1. How do you work out how many cores a service needs?
2. What does micro-batching save, and what does it cost?
3. What does quantization change in a model, and how should you check it?

**Extend the lab**

4. Find the fewest cores that keep the p99 at or below 5 ms at 1, 2 and 3 times the busiest hour, with and without batches of 8 within 2 ms.
5. Give the 8-bit model with 99th-percentile ranges its own threshold. Does that recover the cost?
6. With 99th-percentile ranges, count for each feature how many frauds have it clipped.

**Interview question**

7. "The fraud service must handle five times today's traffic next year at the same latency. How do you plan it?"

### 76.9 Summary and further reading

- Size from the peak with headroom and redundancy, and check the tail latency at that load.
- Batch to share fixed work, with a cap on the wait.
- Quantize with ranges that keep rare signals, and count changed decisions at the threshold before switching.

Further reading: Mor Harchol-Balter, *Performance Modeling and Design of Computer Systems: Queueing Theory in Action*, Cambridge University Press, 2013. Benoit Jacob and others, "Quantization and Training of Neural Networks for Efficient Integer-Arithmetic-Only Inference", CVPR 2018.
# Review log

Part 1 review, Dec 1, 2026: one correctness error found and fixed (Chapter 8), six smaller fixes made, and chapters with a diagram of their central mechanism raised from 1 of 11 to 11 of 11. Part 2 will follow the five standards at the end of this tab.

## Checks run

| Check | Result | Evidence |
| --- | --- | --- |
| Tests | 49 of 49 pass on Python 3.11, 3.12 and 3.13 | `pytest` run in a clean environment for each version |
| Lint (pyflakes) | 0 findings in labs, solutions and tests | pyflakes run over the repository |
| Reproducibility | 4 of 4 sampled labs (Chapters 1, 5, 7, 11) print identical output on two runs | output checksums compared |
| Lab results in the chapters | Every "Results to expect" table matches a fresh run | lab outputs compared with the chapter tables after the last code change |
| Outside facts | 3 of 3 specific claims checked against primary sources; 2 reworded, 1 unconfirmed claim removed | [Stripe idempotent requests](https://docs.stripe.com/api/idempotent_requests), [AWS API Gateway throttling](https://docs.aws.amazon.com/apigateway/latest/developerguide/api-gateway-request-throttling.html), [Cloudflare rate limiting](https://blog.cloudflare.com/counting-things-a-lot-of-different-things/) |
| Diagram renders | 4 of 11 inspected by eye (Chapters 3, 6, 8, 11); all 11 passed the renderer with no errors | NOT\_ASSESSED by eye for Chapters 1, 4, 5, 7, 9, 10 |
| Labs on Windows | Not run | NOT\_ASSESSED |
| A real reader working through a chapter | Not run | NOT\_ASSESSED; see open items |

## Findings and fixes

| # | Chapter | Finding | Fix |
| --- | --- | --- | --- |
| 1 | 8 | The critical-path rule (follow the child that finishes last) missed siblings that ran one after another. The chapter named only payment and card network; cart and pricing are on the path too, so the advice "speeding up pricing would not help" was wrong. | Lab, test, text, worked example, results table, diagram and answer key now walk back from each span's end, the way tracing tools do. Only auth is off the path; the bottleneck (card network, 58%) is unchanged. |
| 2 | 2 | Its lab setup and run command differed from the other ten chapters. | Setup and step 1 now match: printed code, repository path and `python -m` command. |
| 3 | 5 | "Stripe and AWS API Gateway use token buckets": the Stripe part could not be confirmed. | Kept the confirmed AWS example, with how its rate and burst settings map to the bucket. |
| 4 | 5 | Cloudflare's result was described vaguely. | Now gives the published figure: 0.003% of requests wrongly allowed or limited. |
| 5 | 6 | "Stripe keeps keys for 24 hours" overstated the guarantee. | Now: Stripe may remove keys once they are at least 24 hours old. |
| 6 | 3 | The diagram highlighted the CP box, suggesting CP is the better choice, which the chapter does not claim. | Both outcome boxes are now neutral. |
| 7 | Front matter | The chapter pattern did not mention the repository, answer keys or diagrams, and the capstone example was unnamed. | Pattern updated; payment fraud detection named in the preface and contents. |

Three errors were caught while the chapters were written, before this review: a staged lost-update demo (Chapter 4), a circuit breaker that never recovered (Chapter 11) and a false check item (Chapter 7). Each was fixed before publication.

## Improvement cycle: one diagram per chapter

| Stage | Record |
| --- | --- |
| Observe | Ten of eleven chapters explained their central mechanism (a flow, a state machine, a tree, an overlap) in prose only. |
| Baseline | 1 of 11 chapters had a diagram (Chapter 2). |
| Change | One diagram of the central mechanism in each chapter's Core ideas, just before the worked example, with one sentence of reading under it. |
| Result | 11 of 11 chapters have one. Drawing Chapter 8's diagram is what exposed finding 1. |
| Check | Whether diagrams help readers learn is NOT\_ASSESSED: it needs the reader test below. |
| Standardise | Added to the chapter pattern in the front matter, item 3, for every later part. |
| Roll back | Delete the embedded diagrams; no other text depends on them. |

## Standards for Part 2 onwards

1. Each chapter has one diagram of its central mechanism, and its render is inspected before the chapter is published.
2. Each algorithm the chapter teaches is tried on one case built to break it (for Chapter 8, siblings in sequence) before the chapter is written up.
3. Every lab step and every "Extend the lab" exercise that asks for a number or a comparison has its answer computed by a script in solutions/, written into the answer key and pinned by a test before the chapter is published. No answer says "you should see" without a run behind it. The same holds for worked examples, diagram labels and the values a test pins: each is copied from a printed run, never typed first. A step that would ask the reader to edit the lab's code becomes a lab option instead, so its answer comes from a run too.
4. Specific outside facts are checked against a primary source.
5. Printed code is copied from the repository file; any later code change is followed by a re-check of the printed excerpt. Every option the text quotes must exist in its chapter's lab.
6. Before anything is published, the full test suite runs on every Python version the book promises (3.11, 3.12 and 3.13), and `tools/check_book.py` and tools/audit\_numbers.py run against fresh exports of the book, with tests/test\_book\_structure.py checking section numbers and titles; every number either audit cannot find is traced by hand or marked as machine-dependent.

## Open items

| Item | Who | Status |
| --- | --- | --- |
| Reader test: two or three people from the target audience work through Chapters 2 and 11; record time taken and where they got stuck | Book owner | Open |
| Choose a licence for the repository (MIT is usual for course code) | Book owner | Open |
| Publish the repository on GitHub | Book owner | Open |
| Automated check that printed code excerpts match the repository | Claude, with Part 2 | Done (cycle 4) |
| Run all labs on Windows | Claude, before release | Deferred |
| Glossary of terms across parts | Claude, after Part 2 | Deferred |

## Improvement cycle 2: run experiments without editing code

| Stage | Record |
| --- | --- |
| Observe | Reading all 66 Part 1 lab steps, 12 asked the reader to edit source code only to change one number (a capacity, a rate, a window). A beginner can break the file doing that. One printed file (Chapter 2) also differed from the repository: the repository had six extra lines. |
| Baseline | 12 of 66 steps needed a source edit for a parameter change; 1 printed file drifted. |
| Change | Each lab gained command-line options for those parameters (for example `--wal`, `--bucket-capacity 20`, `--outage 30`, `--burst 300`), and the steps now use them. Steps that teach by changing code still ask for it. |
| Result | 0 of 66 steps need a source edit for a parameter change. Chapter 2's file is reprinted from the repository and matches it. Every lab's default output is unchanged. |
| Check | 14 new tests run each option and check the result the answer key gives; 63 of 63 tests pass. Testing the options found one more defect: Chapter 9's step 4 could never show its answer, because the run ended before the queue drained. A `--duration` option fixes it. |
| Standardise | Added to the chapter pattern in the front matter (item 7) for every later part. |
| Roll back | Remove the options; the default runs do not depend on them. |

## Improvement cycle 3: run every extension answer

**Observe.** Part 2's answer keys computed every lab-step number, but the "Extend the lab" answers were written from expectation. 9 of the 18 extension answers in Chapters 12 to 17 stated a result that no script had produced.

**Baseline.** 9 of 18 extension answers unrun (Chapters 13 ex 5; 14 ex 4 to 6; 15 ex 5; 16 ex 4 to 6; 17 ex 6).

**Change.** One change: write a solution script for each, replace the claim with the measured result, and pin it with a test.

**Check.** 0 of 18 unrun. Of the 9 claims, 6 held and now carry numbers; 3 were wrong and were rewritten:

| Exercise | Old claim | Measured |
| --- | --- | --- |
| 13.5 cooldown | Reduces scale-in actions | 22 actions with and without; cost 194 machine-hours either way. No flapping on a smooth curve |
| 15.5 hot keys | Owner of hot keys gets far more than its share | 1% of keys hot: busiest node 22.5% of keys, 22.1% of lookups. Only with 10 hot keys does it stand out: 21.6% of keys, 30.7% of lookups |
| 16.5 three balancers | Power of two degrades more gracefully | Least connections p99 72.9 to 114.9 ms (+58%); power of two 101.7 to 130.0 ms (+28%). Least connections is still faster |

A fourth finding came from the run itself: the first outlier-ejection script (16.6) had no cap, ejected the whole fleet and looped with nowhere to send traffic. The answer now teaches the cap. With it, round robin's p99 falls from 74,721 ms to 16,278 ms, still far behind least connections at 72.4 ms. The exercise text in Chapter 16 was reworded to match what the script measures (recent mean against the fleet median).

**Standardise.** Standard 3 now covers extension exercises. New file tests/test\_part2\_extensions.py (6 tests). Full suite: 89 of 89 pass; pyflakes clean. Chapter 17 ex 6 timing (join 2.3 µs, document 3.7 µs per page) is machine-dependent and has no test: NOT\_ASSESSED on other machines.

## Improvement cycle 4: audit everything written so far

**Observe.** A whole-book audit, 15 December 2026: Chapters 1 to 23, the front matter, and the repository. Eight checks, each run by a script against the exported book and the current code, not by rereading.

**Baseline and check.** Before is what the audit found; after is the same check rerun once the changes were made.

| Check | Before | After |
| --- | --- | --- |
| Printed code matches the repository (39 blocks) | 2 blocks differed in code (Ch 1 printed an inlined helper; Ch 3 printed methods in another order), 1 flagged only for a "..." elision | 0 differ: 27 exact, 12 abridged |
| Lab commands shown in the book run with the options shown | 23 of 23 | 23 of 23 |
| Numbers in "Results to expect" tables appear in current lab output | 214 of 237 literal; the other 23 traced by hand to inputs, rounding, derived arithmetic or disclosed machine timings; 0 wrong | unchanged |
| Cross-references name the right chapter | about 85 distinct, 0 wrong | unchanged |
| Chapter titles agree across contents, CHAPTERS.md and headings | 76 of 76 | 76 of 76 |
| Tests pass on every Python version the book promises | 3.13: 118 of 118; 3.12: 118 of 118; **3.11: Chapter 20's lab did not even load** (a quote style only 3.12+ accepts) | 3.11, 3.12 and 3.13: all pass |
| Part 1 extension answers that report a result have a script and a test behind them | **3 of 26** (Chapter 2 only) | 26 of 26 |
| Front matter statements are current | 2 stale ("49 passing tests"; numbers "match exactly" with no word on timings), 1 untested ("checked on 3.11, 3.12 and 3.13") | corrected; the version claim now tested |

**What running the Part 1 answers found.** Most held and now carry numbers. Six changed in substance: Chapter 3's CP read-your-writes (the read is refused too, not just the write); Chapter 4's lost deposits (1,026 to 3,000 of 4,000 over ten runs, with no write refused); Chapter 7's read-your-writes (measured in extra reads: 2.00 per check on average); Chapter 8's slow-endpoint rule (over a 200-trace window, a p99 is so noisy that two healthy endpoints were flagged); Chapter 9's duplicates (0.7%, and the booking id must be recorded before acknowledging, or deduplication catches nothing); Chapter 11's three "expect" answers, now measured, including a metastable failure that leaves useful answers at 0 a second for 40 seconds after the trigger. Four of the new scripts were wrong on their first run (a falsy timestamp of 0, a test case that missed the page boundary, a model that counted abandoned requests as answered, a deduplication record written too late); each was caught because the result looked wrong and was checked before it reached the answer key.

**Standardise.** Standard 3 now covers Part 1. New `tools/check_book.py` and `tests/test_book_matches_repo.py` check printed code and commands against Markdown exports kept in `book/`, which closes the open item for an automated excerpt check. New standard 6: the full suite runs on every Python version the book promises before anything is published. Full suite: 129 of 129 pass on 3.11, 3.12 and 3.13; lint clean.

**Not assessed.** Windows; a reader test with real students; whether the book's prose teaches well. These need people, not scripts.

## Improvement cycle 5: audit Parts 3 and 4

**Observe.** An audit of Chapters 27 to 34, 16 December 2026, run the day they were written. Each check is a script run against fresh exports of the Part 3 and Part 4 tabs and the current code. Two checks were new: `tools/check_book.py` read only the `python -m` lines, so an option quoted on its own in a step (`--threads 2`) was never checked; and the results-table audit of cycle 4 had been partly by hand.

**Baseline and check.** Before is the first run; after is the same check rerun once the changes were made.

| Check | Before | After |
| --- | --- | --- |
| Printed code matches the repository (14 blocks) | 14 exact | 14 exact |
| `python -m` commands run with the options shown | 8 of 8 | 8 of 8 |
| Options quoted on their own in the text exist in their chapter's lab | **0 of 39 checked** (118 such quotes book-wide, none checked) | 39 of 39 checked and accepted; 118 of 118 book-wide |
| Numbers in "Results to expect" tables appear in lab output (new `tools/audit_numbers.py`) | 119 of 123; one miss was the tool itself (it could not read "x16.5") | 120 of 123; the other 3 are Chapter 28's Part A timings, which the chapter says vary by machine |
| Numbers in the extension answers appear in the solution scripts' output | 77 of 85 | 75 to 77 of 85 from run to run; the misses are 5 Chapter 28 timings, 3 numbers worked out in the text (15 threads = 300 requests a second × 0.05 s) and 3 quoted from the chapter's main lab; 0 wrong |
| Extension answers with a fixed result that a test pins in full (22; Chapter 28's exercises 4 and 5 are timings) | **14 of 22** | 22 of 22 |
| Cross-references name the right chapter | 12 chapters referred to, 0 wrong | unchanged |
| Further reading checked against a primary source (17 references) | 16 of 17; one date range ("1999 to 2014") had no source | 17 of 17; the range replaced with the verified first publication, 1999 |
| Tests pass on 3.11, 3.12 and 3.13 | 182 of 182 on each | 182 of 182 on each |

**Change.** One change to the standards, two tools. `tools/check_book.py` now ties every option quoted in a chapter to that chapter's lab and fails on an unknown one; a break case with a made-up `--lanes 4` failed as it should. `tools/audit_numbers.py` runs each lab with the options in each results row, and each answer key's solution script, and lists the numbers no run printed. Eight extension answers gained full test pins (Chapter 29 exercises 4 and 6; Chapter 30 exercises 4 to 6; Chapter 31 exercise 6; Chapter 32 exercises 4 and 6). Two wording fixes: Chapter 28's answer to exercise 5 now says its rates vary by machine, and Chapter 30's script no longer prints "1 times".

**Standardise.** Standards 5 and 6 updated below. Full suite 182 of 182 on Python 3.11, 3.12 and 3.13; lint clean.

**Not assessed.** Chapter 28's request rates (Part A and exercises 4 and 5), Chapter 32's search times and Chapter 33's run times depend on the machine: NOT\_ASSESSED on other machines. Windows, a reader test, and whether the prose teaches well still need people.

## Improvement cycle 6: Parts 3 to 7

**Observe.** With Parts 5 to 7 written (Chapters 35 to 76), Parts 3 to 7 were checked together on fresh exports of every tab. Defects found while writing Parts 6 and 7 are listed below; Part 5's were logged in the change log when it was written.

**Baseline and result.** Same checks, same exports, before and after this cycle's fixes:

| Check | Before | After |
| --- | --- | --- |
| Printed code matching the repository (Parts 3 to 7) | 59 of 59 blocks (2 abridged) | 59 of 59 |
| Lab commands and quoted options accepted | 50 of 50 commands; 150 of 150 options | same |
| Chapters with sections numbered N.1 to N.9 in order | 50 of 50 | 50 of 50, now a test |
| Front-matter contents rows matching the chapter's title (Chapters 27 to 76) | 31 of 50 (8 Part 6 names out of date; all 11 Part 7 rows described the planned chapters) | 50 of 50, now a test |
| Results-table numbers printed by a lab run, Part 7 | 291 of 295 | 293 of 295 (the misses are words such as "24-hour" and "99th") |
| Results-table numbers printed by a lab run, Parts 3 to 6 | 562 of 568 | same; the 6 misses are machine-dependent figures in Chapters 28, 43 and 46 (timings and a thread race) |
| Extension answers printed by the solution scripts, Chapters 66 to 76 | 189 of 209 | 197 of 209 (the rest are question inputs or comparisons with lab figures) |

**Defects found while writing Parts 6 and 7** (30 chapters; every one was caught before the chapter was published):

| Kind | Chapters | Examples |
| --- | --- | --- |
| Lab could not show its lesson | 54, 57, 58, 64, 68, 72, 73, 74 | too little contention to show the race (57); input drift and fallbacks that never touched fraud (72, 74) |
| Wrong or unsafe code | 49, 50, 51, 56, 58, 59, 61, 65, 66, 70, 76 | an infinite loop when listeners exceed capacity (65); an uncapped output pipe in the code judge (58); tied scores making PR-AUC depend on sort order (70, which also moved Chapter 67's weighted PR-AUC from 0.453 to 0.506) |
| Number typed before running | 60, 67, 73, 75 | 256 for 250; 6,195,600 for 7,396,600; four power and PSI values; every one caught by a pin or a recomputation |
| Claim not supported by measurement | 72, 74, 75 | "many of them mules" (11 of 838 were); a "harmless" reseeded model that catches 13 fewer frauds |
| Text or diagram slips | 52, 53, 54, 55, 59, 62, 63, 64, 65, 69, 70, 71, 72, 73, 75 | the "6.6" heading typo (59, 64); labels over lines, flagged by the renderer |

**Found by the release checks.** Running the suite on Python 3.11, which the book promises, failed before any test ran: Chapter 40's lab used an f-string with the same quotes nested inside it, which only Python 3.12 and later accept. Part 5 had been tested on 3.13 alone while it was written. Fixed; every file now compiles on 3.11. The rerun on 3.11 then failed 3 of 330 tests. Two were real: Python 3.12 made sum() of floats more exact, so the fraud model trained slightly different weights on 3.11 (Chapter 71's model hashes differed, and Chapter 67's focal-loss PR-AUC for gamma 5 read 0.525 against 0.524). The shared model code now adds floats in a plain loop, which gives the same weights on every version; the new hashes and 0.525 are in the book and the answer key, and Chapter 71 now teaches the effect. The third was a flaky test: Chapter 4's lost-update race did not always happen on 3.11; the exercise now yields between the read and the write, and the answer key gives the re-measured range. This is the case standard 6 exists for: all three versions must pass before anything is published, not only at the end of a cycle.

**Change.** One change: the structure checks that this cycle did by hand (section numbers, and chapter titles agreeing across the book, the contents and the chapter list) became `tests/test_book_structure.py`, run with the suite on the exported front matter (`book/front.md`) and parts.

**Standardise.** Standard 3 already says answers come from runs; typing a number first recurred in four chapters, so standard 3 now also covers worked examples, diagrams and test pins: a number goes into any of them only from a printed run. Standard 6 now names the structure test among the release checks. Part 7's intro claim that every lab "runs in seconds" was replaced with what was measured (the longest takes about a minute and a half).

**Not assessed.** Machine timings in Chapters 28, 32, 33, 39 (Part C and exercise 6), 43 and 46 (the thread race) on machines other than the build machine: NOT\_ASSESSED. Chapter 58's verdicts on macOS and Windows, where the resource limits it uses do not exist: NOT\_ASSESSED. Chapter 76's cost per call (1.5 ms plus 0.1 ms a request) is an assumption, not a measurement; real serving latency: NOT\_ASSESSED.

## Improvement cycle 7: the whole course

**Observe.** All nine tabs were exported fresh and checked as one course, Parts 1 to 7 together, against the repository and against each other. This cycle added checks that run across the whole course rather than one part.

**Baseline and result.**

| Check | Before | After |
| --- | --- | --- |
| Printed code matching the repository (76 chapters) | 103 of 103 blocks (14 abridged) | same |
| Lab commands and quoted options accepted | 76 of 76 commands; 229 of 229 options | 77 of 77; 235 of 235 |
| Labs that take options (the standard since Part 1) | 75 of 76: Chapter 6 had none, and its steps 5 and 6 asked the reader to edit the code | 76 of 76 |
| Lab steps whose answer comes from a run | Chapter 6 steps 5 and 6 described, not measured ("debited many times") | measured: 1 debit with the lock, 20 without; offset paging misses payments 13, 14 and 15 after deletes |
| Chapters whose extension answers have a script | 75 of 76: Chapter 12's answers 4 to 6 had none | 76 of 76 |
| Labs with an option run pinned by a test | 73 of 76 (Chapters 6, 12 and 16 missing) | 76 of 76 |
| Parenthetical cross-references pointing at the chapter that teaches the idea | 90 of 91: Chapter 39 sent idempotency keys to Chapter 11 rather than Chapter 6 | 91 of 91 |
| Chapter titles agreeing across the book, the contents and CHAPTERS.md | 76 of 76 (checked by test for Chapters 27 to 76 only) | 76 of 76, all checked by test |
| Chapters with one diagram, and prerequisites from earlier chapters only | 76 of 76 (by hand) | 76 of 76, now tests |
| Systems to design named after a real product | 0 (real names appear only for papers, tools and the companies that wrote them) | 0 |
| Results-table numbers printed by a lab run, Parts 1 and 2 | 38 of 38 and 124 of 129 (the 5 are build-machine timings in Chapter 22 and a value worked out in the text in Chapter 20) | same |
| Imports outside the standard library | 0 | 0 |

**Other fixes.** The front matter said some labs need matplotlib; none does (one Chapter 2 exercise suggests a plot). Chapter 4 told readers to store "integer cents"; shillings have no cents in use, so it now says whole numbers of the smallest unit. The README promised a per-chapter test file that does not exist, a plots extra no lab uses, and identical numbers on every machine without the timing and thread exceptions; all three corrected. Chapter 6's race first showed 7 of 20 debits and then varied under load, because a 10 ms gap was too short on a busy machine and the server's default backlog of 5 connections reset the rest; the gap is now 200 ms with room for 128 waiting connections, and the result held at 20 of 20 across five parallel runs. Three lab steps asked readers to edit the code (Chapter 6 twice, to keep the server alive and to race 20 clients; Chapter 15, to remove a node); all three are now options (--serve, --race and --remove), with their answers measured and pinned, and a test keeps new ones out. The repository is version 1.0.0.

**Change.** One change: the whole-course checks (one diagram per chapter, earlier prerequisites only, every printed lab exists and takes options, titles agree for all 76 chapters, every command an answer key quotes can be run) joined `tests/test_book_structure.py`.

**Standardise.** Standard 3 now holds for the steps that ask the reader to change code: they become lab options, so their answers come from a run like every other step.

**Not assessed.** As in cycle 6: machine timings in Chapters 12, 17, 22, 28, 32, 33, 39, 43 and 46 on other machines; Chapter 58 on macOS and Windows; real serving latency for Chapter 76. A reader test with students or engineers who have not seen the book: NOT\_ASSESSED, and the most useful next check.

## Change log

| Date | Change | Checks |
| --- | --- | --- |
| 1 Dec 2026 | Every lab moved to an everyday East African product or service, with no brand names: the contents table renamed for all 76 chapters, and Part 1's scenarios, code labels, code excerpts, diagrams, exercises and answer keys rewritten. The capstone became mobile-money fraud detection. Each lab keeps its principle and its numbers. | 49 of 49 tests pass; every Part 1 lab prints the same figures as before; searches of the Part 1 text and the repository found no old product words or product brand names. |

| Date | Change | Checks |
| --- | --- | --- |
| 1 Dec 2026 | Improvement cycle 2: command-line options for every parameter step in Part 1; Chapter 2's printed file re-synced with the repository. | 63 of 63 tests pass; default lab output unchanged. |

| Date | Change | Checks |
| --- | --- | --- |
| 1 Dec 2026 | Part 2, Chapters 12 to 17 written to the standards, each with a diagram, lab options, tests and answer key. Checks while writing caught five defects before publication: a traffic model with no salary-day spike (Chapter 13), a wrong time span in Chapter 13's text, two wrong figures in Chapter 14 (63% not half; 19,000 not 20,000 lookups), a diagram label outside its box (Chapter 17), and an answer claiming stale counts barely hurt least connections, when they make it worse than power of two (Chapter 16). | 83 of 83 tests pass; lint clean; 6 of 6 new diagrams inspected by eye. |

| Date | Change | Checks |
| --- | --- | --- |
| 1 Dec 2026 | Part 2, Chapters 18 to 20 written to the standards, including the new standard 3: all 9 extension answers computed by scripts and pinned by tests. Checks while writing caught six defects before publication: Chapter 19's runs drew transactions and network delays from one random stream, so the modes compared different deposits (now two streams); its worked example assumed 0.2 s in flight where the model gives about 0.15 s; it pointed to a consensus chapter the book does not have; Chapter 20's single high-rate check made the formula look 15% wrong (now a three-rate table showing it converge); a highlight with no meaning in Chapter 18's diagram; and Chapter 19's diagram numbers sat over box edges, with a key that did not say which follower acknowledges first. | 104 of 104 tests pass; lint clean; 3 of 3 new diagrams inspected by eye; the four further-reading references checked against publisher or proceedings pages. |

| Date | Change | Checks |
| --- | --- | --- |
| 15 Dec 2026 | Part 2, Chapters 21 to 23 written to the standards, with all 9 extension answers computed and pinned by tests. Checks while writing caught six defects before publication: Chapter 21's claim volume was so low that sampling noise moved the balance figures (raised tenfold); its table said one member's history reads one shard under district placement without the directory lookup that needs; Chapter 22 pointed to a later chapter for inverted indexes that is about autocomplete; Chapter 23's servers accepted only 5 waiting connections, so 16 simultaneous requests stalled for a second and only 7 reached the origin (queue raised to 64, now 16 of 16); its proxy dropped the connection when the origin was down instead of answering 502; and its diagram showed two bare numbers with no unit. | 118 of 118 tests pass; lint clean; 3 of 3 new diagrams inspected by eye; the six further-reading references checked against publisher, proceedings or IETF pages. Chapter 22's insert timings and Chapter 23's Part B timings vary by machine and are not pinned: NOT\_ASSESSED on other machines. |

| Date | Change | Checks |
| --- | --- | --- |
| 16 Dec 2026 | Part 2 finished: Chapters 24 to 26 (WebSockets, API gateway, message queues) written to all six standards, with 9 extension answers computed and pinned. Checks while writing caught five defects before publication: an edit to Chapter 24's lab used a quote style Python 3.11 rejects, the same fault cycle 4 found in Chapter 20 (standard 6 caught it before any test ran); Chapter 24's first resume answer asserted "0 missed" without modelling a replay buffer (now measured: 8.2% missed with 2 updates kept, 0.5% with 10); Chapter 26's queue handed out jobs strictly oldest first, which hid every duplicate, where real queues hand out any visible job; its diagram's edge labels sat on box edges; and Chapter 25's tight bulkhead, at half-speed land search, rejected 26.5% of healthy requests, now a lab step on sizing bulkheads by Little's Law rather than a hidden flaw. | 146 of 146 tests pass on Python 3.11, 3.12 and 3.13; lint clean; `tools/check_book.py` on fresh exports: 0 of 44 code blocks differ, 26 of 26 commands accept their options; 3 of 3 new diagrams inspected by eye; RFC 6455's accept-key and "Hello" frame examples reproduced; the six further-reading references checked against publisher or IETF pages. Chapter 24's slow-client count depends on kernel buffer sizes: NOT\_ASSESSED on other machines. |

| Date | Change | Checks |
| --- | --- | --- |
| 16 Dec 2026 | Parts 3 and 4 written: Chapters 27 to 34 (event-driven, client-server, serverless and microservices architecture; a taxi park, a savings-group splitter, a chess move validator and a distributed log), each with a diagram, a lab with options, an answer key with all 24 extension answers computed, and tests. Checks while writing caught defects before publication, among them: Chapter 28's CPU-bound server measured wall time while waiting, so it never used the CPU (now fixed work per request); Chapter 29's traffic burst drew from the same random stream as the rest of the day and changed the night figures; Chapter 30's availability figures came from noisy sampling (now exact); Chapter 27's first out-of-order model could not produce a stale read; Chapter 31's race counted bays instead of vehicles and undercounted; and Chapter 28's diagram claimed each piece of the file leaves the server once, which the model does not ensure. Then improvement cycle 5 (above). | 182 of 182 tests pass on Python 3.11, 3.12 and 3.13; lint clean; `tools/check_book.py` on fresh exports of all four parts: 0 of 58 code blocks differ, 34 of 34 commands and 118 of 118 quoted options accepted; 8 of 8 new diagrams inspected by eye; the 17 further-reading references and the perft counts checked against primary sources. Machine-dependent figures in Chapters 28, 32 and 33: NOT\_ASSESSED on other machines. |

| Date | Change | Checks |
| --- | --- | --- |
| 16 Dec 2026 | Parts 5 to 7 written: Chapters 35 to 76, each with a diagram, a lab with options, an answer key with every extension answer computed, and tests; Part 7 follows one fraud-detection system on a shared synthetic network. Defects caught while writing are listed in improvement cycle 6 (above), which then covered Parts 3 to 7: front-matter contents brought in line with the chapters (19 rows), structure tests added, model arithmetic made identical across Python versions, a 3.11-only syntax error and a flaky race test fixed. | 330 of 330 tests pass on Python 3.11, 3.12 and 3.13; lint clean; every file compiles on 3.11; `tools/check_book.py` on fresh exports of Parts 3 to 7: 0 of 59 code blocks differ, 50 of 50 commands and 150 of 150 quoted options accepted; results-table numbers found in lab output: 562 of 568 (Parts 3 to 6) and 293 of 295 (Part 7), every miss traced; 42 new diagrams inspected by screenshot; further-reading references checked against primary sources. Machine-dependent figures and Chapter 58 on macOS and Windows: NOT\_ASSESSED. |

| Date | Change | Checks |
| --- | --- | --- |
| 16 Dec 2026 | Improvement cycle 7 (above) over the whole course: Chapter 6's lab gained options for its three hand-edit steps, with measured answers; Chapter 15's lab gained --remove; Chapter 12 gained an answer script; one cross-reference corrected (Chapter 39); front matter, README and version brought in line; whole-course structure checks became tests. Final package: the companion repository (version 1.0.0) with the book as PDF and Markdown. | 342 of 342 tests pass on Python 3.11, 3.12 and 3.13; lint clean; standard library only; `tools/check_book.py` on fresh exports of all seven parts: 0 of 103 code blocks differ, 77 of 77 commands and 235 of 235 quoted options accepted. Machine timings, Chapter 58 on macOS and Windows, and a reader test: NOT\_ASSESSED. |
