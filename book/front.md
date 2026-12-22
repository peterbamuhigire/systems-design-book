# Systems Design by Doing

**A lab textbook on designing the systems East Africa runs on**

Peter Bamuhigire

## Copyright and how this book was made

First edition, version 1.0.0, December 2026.

© 2026 Peter Bamuhigire. *Systems Design by Doing* is licensed under the Creative Commons Attribution 4.0 International licence (CC BY 4.0). You are free to use, share, adapt and distribute it, commercial use included, provided you acknowledge the author and cite the book. The lab code is under the MIT licence.

**Suggested citation.** Bamuhigire, P. (2026). *Systems Design by Doing*. systemsdesignbook.com.

**About how this book was made.** Peter Bamuhigire is the author of this book. He planned it, wrote and directed its content, and reviewed and approved every chapter, lab and figure. He is responsible for any errors. AI tools were used under his direction for editing and checking the text and the labs, drawing the diagrams, the charts and the opening pictures, typesetting, arranging content and producing some of the images. The images made this way are credited as such. AI tools are not authors of this book.

**Contact.** peter@techguypeter.com · systemsdesignbook.com

## Preface

This book teaches systems design by building and measuring. It has 100 chapters, and each one ends with a lab that you run on your own computer. The chapter before the lab teaches everything you need to carry it out alone.

**Why it exists.** The systems that East Africans use every day are mobile money, savings groups, boda-boda rides, school fees, clinics and markets. They deserve designers who understand them from the inside. This book aims to teach people to build and reason about such systems, not only to use imported ones. Skill comes from doing, so every chapter asks you to run something, measure it and explain what you saw.

**Who it is for.** The book has two kinds of reader, and it is written for both.

- *The beginner.* You can use a computer and you are willing to work. You may never have written a program. Part 0 starts from the first idea, what a system is, and teaches the Python, the terminal, the database and the maths that the later chapters use. A school leaver can start at page 1 and finish alone.
- *The working developer.* You already build software, or you are preparing for a design review or an interview. You can open almost any chapter in Parts 1 to 9 and find depth worth your time. Each chapter names the earlier chapters it needs, so you can skip what you know.

Neither reader is talked down to. A new word is defined where it first appears, and the glossary in the complete book (Appendix B) lists every term with the chapter that defines it.

**How the book is organised.** Ten parts move from first ideas to whole products and professional practice:

0. **Foundations** (Chapters F1 to F10): what a system is, and the computer, internet, database, Python and maths you need.
1. **Core concepts** (Chapters 1 to 11): the vocabulary of performance, consistency and failure.
2. **Building blocks** (Chapters 12 to 26): databases, caches, load balancers, queues and gateways.
3. **Architectural patterns** (Chapters 27 to 30): how the blocks are arranged.
4. **Low-level design** (Chapters 31 to 34): object design and correctness inside one program.
5. **High-level design: foundations** (Chapters 35 to 46): the classic interview systems.
6. **High-level design: products** (Chapters 47 to 65): everyday products and services, each built around one hard problem.
7. **Capstone: designing an ML system** (Chapters 66 to 76): one worked case study, mobile-money fraud detection, from problem statement to production monitoring.
8. **Professional practice** (Chapters 77 to 87): requirements, decisions, threats, personal data, money, many customers, running live, testing, review, interfaces and change.
9. **Further designs** (Chapters 88 to 90): long-running workflows, search, and systems that use a language model.

**The products.** Every lab is set in an everyday East African product or service: mobile money, savings groups (SACCOs), boda-boda rides, school fees, clinics, markets and exam results. No lab copies or names a real company's product. Each describes the system to design. Real tools that the labs use, such as SQLite, keep their names.

**What the labs need.** Python 3.11 or later, a terminal and a laptop. Every lab uses only the Python standard library. One exercise (Chapter 2) suggests plotting, with `matplotlib` or a spreadsheet. No lab needs a cloud account or a network. Distributed systems are simulated with threads, processes or local sockets so that you can see every moving part.

**The companion repository.** *systems-design-book* (github.com/peterbamuhigire/systems-design-book) holds the full code of every lab and tests that confirm your results match the book's. Every simulation uses fixed random seeds, so your numbers should match the book's exactly. The exceptions are wall-clock timings and thread races. The book marks them where they appear, because they vary by machine and run.

**The answers book.** *Systems Design by Doing: Answers to the Questions* is a separate free PDF at systemsdesignbook.com. It answers every exercise in all 100 chapters, in the same order and with the same numbers. Try each exercise before you open it.

## What this book covers and leaves out

The book covers the design of business systems of the kind East Africa runs: how to state requirements, estimate load, choose storage, handle failure, protect personal data, move money correctly and run a system once it is live. Each design is tested with a lab on your own computer. It is a book of judgement and method. It does not try to be a manual for one product.

Some subjects are left out on purpose. For each, one title in Appendix E goes further.

- **Operating one cloud vendor's services in depth.** Vendor consoles and prices change faster than a book can. For the patterns that survive any vendor (timeouts, circuit breakers, bulkheads), read Nygard, *Release It!*, in E.2.
- **Formal proofs and the mathematics of consensus.** The book explains what each guarantee costs and shows it in a lab, and it does not prove it. For the clearest long account of storage, replication and transactions, read Kleppmann, *Designing Data-Intensive Applications*, in E.1.
- **Queueing theory beyond the rules of thumb.** Chapters 2 and 76 use only what a reader can compute by hand. For the theory behind latency near full load, read Harchol-Balter, *Performance Modeling and Design of Computer Systems*, in E.1.
- **Running a large reliability organisation.** The book scales its advice to small teams. For service level objectives, error budgets and alerts at large scale, read Beyer and others, *Site Reliability Engineering*, in E.1.
- **Training or serving language models.** Part 7 and Chapter 90 design systems that use a model; they do not teach how to build one. For a map of serving ideas, read Rawat and Pathak, *Mastering Large Language Models*, in E.2.
- **Requirements fieldwork and enterprise-wide architecture.** Chapter 77 gives a working method for one system. For interviewing, use cases and change management across an organisation, read Dennis, Wixom and Tegarden, *Systems Analysis and Design*, in E.2.

## A promise of plain English

This book is written for readers whose first language may not be English. It uses short sentences and common words. Each technical term is explained where it first appears and is listed in Appendix B. If a sentence is hard to read, the fault is the author's. Please tell me (see the next section) and I will rewrite it.

## Report something unclear or wrong

Send a report to peter@techguypeter.com. Give the chapter number, the sentence and what confused you or what is wrong. A wrong number, a broken lab or an unclear paragraph are all worth reporting. Corrections are listed in the book's change log.

## Competing interests

The author leads Chwezi Core Systems, a company that sells consulting on business systems. The book is free and carries no advertising, and no company has paid for a mention. Readers should know that the author's consulting experience shaped the examples and the advice.

## Reusing and attributing this book

The licence lets you adapt the book, commercial use included, if you give credit, link the licence and say what you changed. An example of a correct credit for an adapted chapter:

> Adapted from Bamuhigire, P. (2026). *Systems Design by Doing*, Chapter 5, systemsdesignbook.com, licensed under CC BY 4.0. Examples were changed to use local currency and the text was shortened.

## A skim path

To get the shape of the whole book in about an hour, read only the *Problem* section and the *Summary* of each chapter. Start with Part 0 (Chapters F1 to F10), then Chapters 1 to 11, then one chapter from each of Parts 3 to 6, then Chapters 77 and 78. Skimming gives you the questions and the answers. It does not give you the numbers, which come only from the labs.

## Start here

Take this check before you choose a path. It takes ten minutes. Answer from memory, with no looking up. The answers follow the questions.

1. In Python, `prices = {"maize": 3200}` is followed by `prices["maize"] * 2`. What value does the second line give?
2. What is the difference between a list and a dictionary?
3. A web server answers with the status code 404. What does that tell you?
4. What does the query `SELECT name FROM members WHERE balance > 0` return?
5. What is the median of 3, 9, 4, 7 and 5?
6. A server handles 50 requests each second, and each request takes 0.2 seconds. On average, how many requests are being served at any moment?
7. Which command lists the files in the folder you are in? Give the one for your system.
8. Why do the labs store money as whole numbers, such as 5,000 shillings, and not as 5000.0?

**Answers.** (1) 6400. (2) A list keeps items in order and you find one by its position; a dictionary keeps pairs and you find a value by its key. (3) The server could not find what you asked for. (4) The names of the members whose balance is above zero. (5) 5: sorted, the numbers are 3, 4, 5, 7, 9, and 5 is in the middle. (6) 10, because 50 times 0.2 is 10 (Little's Law). (7) `ls` on macOS and Linux, `dir` on Windows. (8) Fractions of a unit cannot always be stored exactly as decimals, so the sums drift. Whole numbers in the smallest unit add up exactly.

**What your answers say.** Each question points to the chapter that teaches it.

| If you missed | Read first |
| --- | --- |
| Question 7 | Chapter F6 |
| Questions 1 or 2 | Chapters F7 and F8 |
| Question 3 | Chapter F4 |
| Questions 4 or 8 | Chapter F5 |
| Questions 5 or 6 | Chapter F10 |

- **Four or more misses, or any miss on question 7:** start at Chapter F1 and read Part 0 in order.
- **One to three misses:** read only the Part 0 chapters in the table, then go to Chapter 1.
- **No misses:** go straight to Chapter 1. Come back to a Part 0 chapter if a word or a sum there is new to you.

## Three reading paths

Pick the path that matches why you are reading. You can change paths at any time.

**Path 1: from the beginning.** For readers who are new to programming or to how software is built.

1. Read Part 0 in order, Chapters F1 to F10, and run every lab.
2. Read Parts 1 and 2 in order. They are the foundation of the rest.
3. Then read any chapter in Parts 3 to 7. Each names the chapters it needs.
4. Finish with Part 8, which turns what you learned into professional habits.

**Path 2: the working developer.** For readers who build software already.

1. Pass the *Start here* check, then skip Part 0.
2. Read Parts 1 and 2, or skim them and return when a term is new.
3. Choose the designs that match your work from Parts 5 and 6, and read Parts 3 and 4 beside them.
4. Read Part 8 for requirements, decisions, security, personal data, money and running a live system.
5. Read Part 9 when your product needs workflows, search or a language model.

**Path 3: a design review or an interview.** For readers who have a deadline.

1. Read Chapters 1 to 11 for the vocabulary of performance, consistency and failure.
2. Pick four designs from Parts 5 and 6 that resemble the systems you will be asked about. Read each chapter's problem, core ideas, trade-offs and common mistakes, then run its lab.
3. Read Chapters 77 and 78, so that you can state requirements and justify a decision.
4. Use the design record at the end of each chapter and the templates in Appendix A to practise a one-page design.

Whichever path you take, do the lab before you move on. A chapter you have only read is a chapter you will forget. A lab you have run gives you numbers that you can quote in a design review.


## Table of contents

Each row names the chapter, the idea it teaches and the lab you can run at its end. The complete book adds a list of figures, a list of tables and the glossary (Appendix B); the appendices follow the last chapter.

### Part 0: Foundations

For readers who are new to computers, programming or the way software is built. Chapters F1 to F10 teach what every later chapter takes for granted.

| Ch | Title | What the chapter teaches | The lab at the end |
| --- | --- | --- | --- |
| F1 | What a system is | Parts, boundaries, inputs and outputs, flows, feedback, failure | Trace a mobile-money transfer through a toy simulation and break one part |
| F2 | How systems get built | The lifecycle, stakeholders, testable requirements, quality as a number, decision records | Turn a school-fees problem into five testable requirements and one decision record |
| F3 | How a computer does work | Processor, memory, disk, network, bits and bytes, units, threads, a race and a lock | Time memory, disk and network on your own laptop; make two threads race, then fix it with a lock |
| F4 | How the internet carries a request | Client and server, addresses, DNS, TCP, TLS, HTTP methods and status codes, JSON | Run a local web server and client; read a raw HTTP exchange; provoke 404, 429 and 503 |
| F5 | Data and databases | Tables, keys, SQL in SQLite, transactions, money as whole numbers | Build a savings-group database and answer questions in SQL |
| F6 | Your computer as a workshop | The terminal, folders and paths, Python, Git, virtual environments | Clone the repository, create the environment and run the check script |
| F7 | Python 1: first programs | Values, lists, dictionaries, `if`, loops, functions, reading an error | Small programs over a market-price list; fix five planted errors |
| F8 | Python 2: the Python the labs use | Comprehensions, modules, classes, seeds, `argparse`, queues, heaps, how cost grows with size | Write a small queue simulation in the labs' style, with options and a seed |
| F9 | Running and reading the labs | Options, `pytest`, fixed seeds, what varies by machine, evidence records | Run Chapter 1's lab and its tests end to end; write its evidence record |
| F10 | The maths in this book | Percentages, averages, percentiles, logarithms, probability, Little's Law, estimation | Compute p50 and p99 by hand and in Python; estimate a service's capacity, then check it by simulation |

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
| 76 | Serving at scale | Capacity planning, micro-batching, 8-bit quantisation | Size the service and count decisions quantisation changes |

### Part 8: Professional practice: the method behind the design

The habits that make a design something other people can trust: requirements, decisions, threats, personal data, money, many customers, running live, testing, review, interfaces and change.

| Ch | Title | What the chapter teaches | The lab at the end |
| --- | --- | --- | --- |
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

### Part 9: Further designs: systems today's builders are asked for

Three systems that the earlier parts touch only at the edges: a business flow with many steps, search, and a product that uses a language model.

| Ch | Title | What the chapter teaches | The lab at the end |
| --- | --- | --- | --- |
| 88 | Long-running workflows and sagas | Step keys, unknown outcomes, attempt limits, reversing entries, visible status, orchestration against choreography | Inject a failure at every step of a loan flow and prove every run ends consistent |
| 89 | Search and retrieval | Inverted index, ranking, stop words, prefix search, vector and hybrid search, recall at k | Compare keyword, vector and hybrid search on typo queries over 2,000 products |
| 90 | Systems that use a language model | When not to use a model, retrieval, prompt injection, cost per task, step and spend caps, golden set | Stop a runaway with two caps, catch an injected line and score ten questions with no model call |

## How every chapter is built

Every chapter, in every part, has the same shape, so you always know where you are. The first six sections teach. The lab tests whether the teaching worked. The rest make the result useful in real work.

Each chapter opens with one line that says what it *needs* (only earlier chapters, each with a short recap), the new terms you will meet and how long it takes. Then come eleven sections, numbered with the chapter's label, for example 2.1 to 2.11:

1. **The problem.** A concrete story with numbers that goes wrong, ending in the one question the chapter answers. You should feel the problem before you meet the solution.
2. **Learning goals.** What you will be able to do by the end, each goal written as a verb you can check: compute, explain, choose, build, measure.
3. **Core ideas.** The concepts, defined in plain words first and then precisely, with the diagram of the chapter's central mechanism. Formulas come with a worked number before the symbols.
4. **Worked example.** One calculation or design done by hand, with every number shown, so you can check your own working. The lab reproduces its result.
5. **Trade-offs.** What each option gains, what it costs and when to choose it.
6. **Common mistakes.** The errors that beginners and interview candidates make most often, each with its symptom and its fix.
7. **The lab.** The goal, the setup, the numbered steps and the results to expect. The full runnable file is in the companion repository. A step that changes a number uses a command-line option (add `--help` to see them all), so you never edit code to run an experiment.
8. **Exercises.** Three grades: recall, apply and extend. The last exercise asks you to write one of your own. Answers are in a separate free PDF, *Systems Design by Doing: Answers to the Questions*, at systemsdesignbook.com. Each one also names the common wrong answer and why it is wrong.
9. **Design record.** The document you write from the lab's result, such as a decision record or a capacity estimate, with a filled example. Then you do the same for your own system. The templates are in Appendix A.
10. **Notes for practitioners.** Marked *skippable on a first reading*. It covers production realities, a review checklist and sourced failure stories.
11. **Summary.** The chapter in five lines at most, then further reading.

Figures and tables are numbered by chapter, for example Figure 2.1 and Table 2.3. Where a number was not measured, the text says *assumption* beside it. Where a claim depends on law, prices or products, it names its source and an as-of date, because those change and the book does not.

## The appendices

The appendices follow the last chapter in the complete book. Appendix A holds the templates for the design records. Appendix B is the glossary. Appendix C lists the symbols and formulas, and Appendix D the numbers worth knowing. Appendix E suggests further reading, Appendix F is the register of sources, and Appendix G explains the vocabulary of the diagrams.

Begin with the *Start here* check, then choose your path.
