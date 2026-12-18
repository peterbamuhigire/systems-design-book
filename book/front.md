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
| 77 | Requirements and quality scenarios | Stakeholders, fit criteria, quality scenarios, assumptions | Test a clinic's requirements against a simulated load |
| 78 | Decisions, design documents and traceability | Decision records, weighted options, traceability and orphans | Weigh options and find the orphans in a planted trace |
| 79 | Threats and trust boundaries | Trust boundaries, authorisation, abuse cases, audit events | Attack a weak results API and prove each fix |
| 80 | Personal data and the law | Inventory, consent, minimisation, retention, erasure, regional laws | Run a retention and erasure job and prove what remains |
| 81 | Money that adds up | Postings, reversals, idempotency, reconciliation, rounding, document numbers | Post, reverse and reconcile a savings group's month |
| 82 | Many customers, one system | Tenants, tenant context, cache keys, isolation tests, per-tenant limits, tenancy models | Leak one school's data to another, then prove the fix |
| 83 | Running a live system | Objectives, error budgets, alerts, runbooks, incidents, rollback, migrations | Run a simulated incident with a runbook and write the review |
| 84 | Testing a design | Risk-based tests, test layers, independent expected values, load and failure tests, test plans and reports | Write a test plan for an earlier lab and catch a planted bug the original tests miss |
| 85 | Reviewing a design before code exists | Review cards, walkthrough roles, provisional and firm decisions, planted gaps, technical-debt registers | Review a one-page design with a card and find the gaps planted in it |
| 86 | Interfaces people can use | USSD and SMS limits, navigation maps, dead ends, validation, error messages, step counts | Measure steps and errors for the same users before and after a menu redesign |
| 87 | Understanding and changing an existing system | Coupling maps, hidden dependencies, characterisation tests, staged migration, polling, change capture, outbox, parallel run | Move a shared table behind an interface in three stages and prove no recorded behaviour changed |
| 88 | Long-running workflows and sagas | Step keys, unknown outcomes, attempt limits, reversing entries, visible status, orchestration against choreography | Inject a failure at every step of a loan flow and prove every run ends consistent |
| 89 | Search and retrieval | Inverted index, ranking, stop words, prefix search, vector and hybrid search, recall at k | Compare keyword, vector and hybrid search on typo queries over 2,000 products |
| 90 | Systems that use a language model | When not to use a model, retrieval, prompt injection, cost per task, step and spend caps, golden set | Stop a runaway with two caps, catch an injected line and score ten questions with no model call |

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
