# Reference books: what each adds, and where

Studied 17 December 2026. Each of the eleven books was read in full, twice:
every line of each book, checked by line count, in a first reading and again
in a second reading that corrected the first. The two readings were then
combined into one record per book, and each error claimed against a book was
checked against its text. This file is public, so it holds only titles,
verdicts and targets, in our own words. There are no quotations or extracts.
The detailed study notes are private and live outside the repository
(`RUN.md` gives their location to the runner).

## How the books stand beside the engines

The charter (`CHARTER.md`) and the internal standards it distils are the
authority. The books are secondary references. They supply ideas, methods,
vocabulary and further reading. Where a book disagrees with the charter, the
charter wins and the chapter explains the disagreement when it helps the
reader. The disagreements found are listed in section 3. Nothing in the book
is copied from these books. Each idea is restated in our own words, tested in
a lab where possible, and cited in Appendix F when the reader would want the
source.

## 1. Verdicts

No book is a source for a number, a price, a version, a law or a statistic.
Every such figure in our book comes from a primary source (a standard, a
statute, official documentation, a paper) or from our own lab, with its date.
The books supply ideas, methods and vocabulary, restated in our own words.

| Book | Reliability | Use |
| --- | --- | --- |
| Petre and van der Hoek, *Software Design Decoded: 66 Ways Experts Think* (MIT Press, 2016) | Medium-high as a guide to how designers behave; it cites none of the studies it rests on | How designers reason: alternatives, provisional decisions, walkthroughs. For a specific finding, cite the authors' underlying studies |
| Dennis, Wixom and Tegarden, *Systems Analysis and Design: An Object-Oriented Approach with UML* (6th ed.) | Medium: sound method; figures, tools and some arithmetic are dated or wrong | Requirements fieldwork, use cases, model consistency, testing, conversion and change management. Every table is rebuilt from our own examples |
| Bellemare, *Building Event-Driven Microservices* (O'Reilly, 2020) | Medium-high for method; product and version facts date from 2018 to 2020 and lean towards one platform | Event contracts, outbox, change capture, sagas, event time, duplicates |
| Monson-Haefel (ed.), *97 Things Every Software Architect Should Know* (O'Reilly, 2009) | Medium: practitioner opinion; several figures given without a source; technology dated | Judgement and decision habits, credited to the named essay author |
| Hare, *Computer Science Principles* (5th ed., 2024) | Medium-low: about thirty checkable errors, several in worked examples | Order of topics and plain explanations for Part 0. Every figure is recomputed by us |
| Osmani and Djirdeh, *Product Engineering with AI* (about 2025) | Medium for lasting practice, low for figures; tool names and surveys dated | Practices for AI-assisted work: review, evaluation, provenance. Its view of agents as team members is rejected (section 3) |
| Taulli, Anderson and de Vries, *Building a Data and AI Platform with PostgreSQL* (O'Reilly, 2025) | Medium for method, low for numbers; sponsored by a database vendor | Retrieval recipe, data quality, guardrails; never its statistics |
| Rawat and Pathak, *Mastering Large Language Models* (Apress, 2026) | Low to medium: useful map of serving ideas; many overstated or unsourced claims and provider-bound code | Serving terms (prefill, decode, time to first token, batching), placement, the capped agent loop. Each idea is checked against a primary source |
| Carter, *A Holistic View of Software and Enterprise Architecture* (2024) | Medium-low: no sources, self-made terms, internal contradictions | Ideas only: data planes, source of record, staged migration of a monolith |
| Nguyen, *Advanced Python Programming* (2nd ed., Packt, 2022) | Low to medium: sound textbook concepts; code, API names and timings unreliable; much of it recycled from older books | Not cited and not listed. General concepts it shares with every textbook (profiling, caching, concurrency failures) are taught from our own labs |

One further title, a reworded adaptation of an older Python 2 book, was read
and is not used, listed or cited.

## 2. What the books change in the plan

### New chapters (decision D22)

The study found ten gaps that no existing chapter covers. Six become new
chapters; the other four are folded into existing chapters (below).

| New chapter | Why | Main references |
| --- | --- | --- |
| 85 Design reviews and walkthroughs | Nothing teaches how to review a design before code exists: alternatives, provisional and firm decisions, assumptions, non-goals, walkthrough roles | Petre and van der Hoek; Monson-Haefel; Dennis et al. |
| 86 Interfaces people can use | No chapter on screens, USSD and SMS menus, form validation, messages, low literacy and low-end phones | Dennis et al. |
| 87 Understanding and changing an existing system | No method for a system you did not build: coupling maps, current and target pictures, staged migration, getting data out of a legacy system | Carter; Bellemare |
| 88 Long-running workflows and sagas | Multi-step business flows with compensation and visible status are missing | Bellemare |
| 89 Search and retrieval | Keyword, inverted index, meaning-based and hybrid search, ranking, recall against speed | Taulli et al.; Rawat and Pathak; our own lab |
| 90 Systems that use a language model | Part 7 covers classic machine learning only: when not to use a model, retrieval, prompt injection, cost per task, evaluating unpredictable output, agents with hard stops | Rawat and Pathak; Osmani and Djirdeh; Taulli et al. |

Chapters 85 to 87 join Part 8 (Professional practice). Chapters 88 to 90 form
a new **Part 9: Further designs**. The numbers continue from 84, so D1 holds:
no existing number changes.

### Folded into existing chapters

| Topic | Where | Main references |
| --- | --- | --- |
| Events as contracts: schema compatibility, safe changes | Ch 27 (new section and lab), Ch 6 | Bellemare |
| Benchmarking and profiling: repeats, median, profile before tuning, tune to a target | F9, F10, Ch 2, Ch 84 | Our own lab |
| The concurrency failure family: deadlock, livelock, starvation, lost update | F3 (side box), Ch 4 (lab), Ch 81 | Our own lab |
| Text encoding (UTF-8, names with accents) and ports and sockets | F3, F4, F5 | Hare |

### Additions to planned chapters (highest value first)

| Target | Addition | References |
| --- | --- | --- |
| F1 | Every arrow hides a chain: a checklist for what an interface line really means | Petre and van der Hoek |
| F2 | Essential and accidental complexity; make it run, right, then fast; deliverables per lifecycle stage; learn to read and check code before generating it | Petre and van der Hoek; Carter; Osmani and Djirdeh |
| F3 | Memory, storage and cache with access times; place value, hex, kB and KiB; machine time scaled to human time | Hare (figures recomputed); our own lab |
| F10 | Chart-reading traps, including truncated axes, Simpson's paradox and averages that hide the tail; stretch each quality to its extreme | Hare; Petre and van der Hoek |
| Ch 77 | Requirements fieldwork: interviews, observation, document analysis; requirement families plus a local-context family (language, connectivity, regulation); quality statements with least, planned and best values; stakeholder map (payer, user, operator, maintainer, regulator); waiting time against working time | Dennis et al.; Petre and van der Hoek; Monson-Haefel |
| Ch 78 | Decision record with status (open, provisional, firm), a revisit trigger, an owner and at least two options plus doing nothing; assumptions log; non-goals; weighted options with a sensitivity test; a create-read-update-delete matrix to find gaps; a table of which diagram answers which question | Petre and van der Hoek; Dennis et al.; Carter |
| Ch 79 | Agents and generated code as actors inside a trust boundary; layered guardrails; an AI threat register including indirect prompt injection | Osmani and Djirdeh; Rawat and Pathak; Taulli et al. |
| Ch 80 | Data inventory, stewardship and quality dimensions; personal data in prompts and logs | Carter; Taulli et al.; Rawat and Pathak |
| Ch 81 | Sagas as compensating postings; idempotent tool and posting calls | Bellemare; Rawat and Pathak |
| Ch 83 | Conversion strategies and change management; spend ceilings that degrade service rather than overspend; drift that silently breaks saved queries | Dennis et al.; Rawat and Pathak; Taulli et al. |
| Ch 84 | Tests derived from use-case flows; independent expected values when a tool wrote the tests; golden sets for unpredictable output; schema-compatibility tests; stress against volume tests | Dennis et al.; Osmani and Djirdeh; Bellemare |
| Ch 6, 81, 84 | Design by contract: preconditions, postconditions, invariants | Dennis et al. |
| Ch 9, 26, 34, 63 | Queue against ordered log, offsets and consumer lag; duplicates and effectively-once processing | Bellemare |
| Ch 10, 36, 64 | Event time against processing time, watermarks, late events | Bellemare |
| Ch 11 | Circuit breaker lab | Carter |
| Ch 14, 15 | Caching as a memory-for-time trade, hit ratio, invalidation | Our own lab |
| Ch 22, 38 | Trie for prefix search; inverted index | Our own lab |
| Ch 25, 27, 34, 44 | Problem-first patterns: adapter, decorator, chain of responsibility, command, observer | Our own lab |
| Ch 30 | Bounded contexts; the cost of splitting services and the do-nothing option; two programs sharing one database are one system | Bellemare; Carter |
| Ch 68, 75 | Data quality dimensions; data, concept and prediction drift | Taulli et al.; Rawat and Pathak |
| Appendix A | Templates: decision record with status, assumptions log, design review card, use-case description, test plan by risk, technical-debt register, AI-use record | All |
| Appendix G | Diagram vocabulary: which diagram (context, sequence, state, activity, data) answers which question | Dennis et al.; Carter |

## 3. Where the books disagree with the charter

| Book advice | Charter position | Treatment |
| --- | --- | --- |
| Working code beats a specification | Decisions are written down (charter 7) | Teach both: a spike answers a question; the record keeps the answer |
| Ask for more than you need when negotiating | Honest numbers (charter 6) | Dropped |
| Keep options open | Decisions carry a date and trigger | Keep, with a revisit date |
| Agents as team members; tools approving changes | A person owns every output | Agents are tools inside a trust boundary; a person approves |
| Keep events forever | Erasure and retention duties | Retention set by law and purpose; erasure designed in |
| Vendor statistics and multipliers | Measure before claiming | Not reused; replaced by lab measurements |
| One database for everything | No pattern is a default | Taught as one option with its trade-offs |
| Avoid asynchronous work; aim for 100 % uptime | Failure is designed in | Rejected, with the reason shown |

## 4. Further reading (Appendix E) and sources (Appendix F)

Appendix E lists, for practitioners: Petre and van der Hoek; Dennis et al.;
Bellemare; Monson-Haefel (as essays on judgement). It lists, as background with
a warning that their tool names and figures date quickly: Osmani and Djirdeh;
Rawat and Pathak; Taulli et al.; Carter. Hare is listed for readers of Part 0
who want a gentler second explanation, with a note that its worked figures
need checking. Nguyen and the adapted Python 2 title are not listed.

Two of the copies read carry marks of unofficial distribution (Bellemare and
Taulli et al.). Both are legitimate published titles. Neither is listed in
Appendix E until the owner confirms a lawfully bought copy is held; until then
their ideas are restated without credit to the book and checked against
primary sources.

Appendix F (sources) cites a book only where a chapter adapts a named idea from
it, such as the conversion strategies in Dennis et al., with the edition
stated. It never cites a book for a fact or a figure.

### Sources cited in Part 1 practitioner notes (K11-01, read December 2026)

| Chapter | Source | Used for |
| --- | --- | --- |
| Ch 3 | DeCandia et al., Dynamo, SOSP 2007; Kleppmann, "A critique of the CAP theorem", arXiv 1509.05393, 2015 | Availability chosen over strict consistency; limits of the CAP labels |
| Ch 4 | Bailis et al., "Feral concurrency control", SIGMOD 2015; Berenson et al., SIGMOD 1995 | Application checks racing without transactions; isolation levels |
| Ch 5 | Stripe, "Scaling your API with rate limiters" (Tarjan, 2017); Cloudflare rate-limiting blog (2017) | Token-bucket limiters in production |
| Ch 6 | Stripe API documentation, idempotent requests; Leach, "Implementing Stripe-like idempotency keys in Postgres" (2017); RFC 9110; RFC 9457 | Idempotency keys, method semantics, problem details |
| Ch 1 | No sourced story (NOT_ASSESSED), as in Part 0 | |

### Sources cited in Part 1 practitioner notes, Chapters 7 to 11 (K11-02, recalled December 2026, not re-fetched)

| Chapter | Source | Used for |
| --- | --- | --- |
| Ch 7 | DeCandia et al., Dynamo, SOSP 2007; Vogels, "Eventually consistent", CACM 2009; Kleppmann, *Designing Data-Intensive Applications* (2017), Chapters 5 and 9 | Sloppy quorums, per-request consistency levels, replication lag |
| Ch 8 | Sigelman et al., Dapper, Google technical report 2010; W3C Trace Context; OpenTelemetry sampling documentation | Context header, sampling, tail-sampler collector routing |
| Ch 9 | Amazon SQS documentation (standard queues, at-least-once delivery); Richardson, "Transactional outbox", microservices.io; Kleppmann (2017), Chapter 11 | At-least-once delivery, outbox pattern |
| Ch 10 | Akidau et al., "The Dataflow Model", VLDB 2015; Akidau, Chernyak and Lax, *Streaming Systems* (2018); Kreps, "Questioning the Lambda Architecture" (2014) | Watermarks, allowed lateness, Lambda and Kappa |
| Ch 11 | Brooker, "Timeouts, retries and backoff with jitter", Amazon Builders' Library; Beyer et al., *Site Reliability Engineering* (2016), cascading failures; Nygard, *Release It!* (2nd ed., 2018) | Jitter, retry budgets, circuit breakers |
| Ch 8 to 11 | No sourced incident stories (NOT_ASSESSED); the failures shown come from the labs | |

### Sources cited in Part 2 practitioner notes, Chapters 12 to 17 (K11-03, recalled December 2026, not re-fetched)

| Chapter | Source | Used for |
| --- | --- | --- |
| Ch 12 | Selinger et al., "Access Path Selection in a Relational Database Management System", SIGMOD 1979; Abadi, Madden and Hachem, "Column-Stores vs. Row-Stores", SIGMOD 2008; SQLite EXPLAIN QUERY PLAN documentation | Cost-based planner and statistics; row and column layouts |
| Ch 13 | Barroso, Hölzle and Ranganathan, *The Datacenter as a Computer* (3rd ed., 2018); Beyer et al., *Site Reliability Engineering* (2016), load balancing and overload | Fleet sizing, overload cascades |
| Ch 14 | Bélády, IBM Systems Journal 1966; Nishtala et al., "Scaling Memcache at Facebook", NSDI 2013 | OPT, leases against expiry stampedes |
| Ch 15 | Karger et al., STOC 1997; DeCandia et al., Dynamo, SOSP 2007; Thaler and Ravishankar, 1998 | Consistent hashing, uneven load from random points |
| Ch 16 | Mitzenmacher, "The Power of Two Choices in Randomized Load Balancing", IEEE TPDS 2001; Beyer et al. (2016) | Power of two choices |
| Ch 17 | Codd, CACM 1970; Kleppmann, *Designing Data-Intensive Applications* (2017), data models | Relational and document models, atomicity of multi-document writes |
| Ch 12 to 17 | No sourced incident stories beyond the papers named (NOT_ASSESSED); the failures shown come from the labs | |

### Sources cited in Part 2 practitioner notes, Chapters 18 to 22 (K11-04, recalled December 2026, not re-fetched)

| Chapter | Source | Used for |
| --- | --- | --- |
| Ch 18 | Terry et al., "Session Guarantees for Weakly Consistent Replicated Data", PDIS 1994; Kleppmann (2017), replication | Read-your-writes, replication lag anomalies |
| Ch 19 | Ongaro and Ousterhout, Raft, USENIX ATC 2014; GitHub post-incident analysis of 21 October 2018; Kleppmann (2017), replication | Failover and fencing; unreplicated writes lost to an automated failover |
| Ch 20 | Patterson, Gibson and Katz, SIGMOD 1988; Huang et al., "Erasure Coding in Windows Azure Storage", USENIX ATC 2012; Schroeder and Gibson, "Disk Failures in the Real World", FAST 2007; Backblaze drive statistics | Parity and erasure coding; real failure rates and clustering |
| Ch 21 | Adya et al., "Slicer", OSDI 2016; Kleppmann (2017), partitioning | Auto-sharding; skewed keys and hot spots |
| Ch 22 | Bayer and McCreight, Acta Informatica 1972; Comer, ACM Computing Surveys 1979; Winand, *SQL Performance Explained* (2012) | B-trees; causes of an ignored index |

### Sources cited in Part 2 practitioner notes, Chapters 23 to 26 (K11-05, recalled December 2026, not re-fetched)

| Chapter | Source | Used for |
| --- | --- | --- |
| Ch 23 | Gil, "Web Cache Deception Attack", 2017; RFC 9110, RFC 9111, RFC 5861 | A shared cache storing a private page; Vary, caching rules and stale copies |
| Ch 24 | RFC 6455 (section 7.2.3, reconnecting); RFC 8441; Grigorik, *High Performance Browser Networking* (2013) | Reconnect delay after a mass drop; WebSocket over HTTP/2; polling against push |
| Ch 25 | Nygard, *Release It!* (second edition, 2018); Newman, *Building Microservices* (second edition, 2021); Richardson, *Microservices Patterns* (2018) | Bulkheads and timeouts; the gateway pattern |
| Ch 26 | Amazon Simple Queue Service Developer Guide (standard queues, dead-letter queues); Hohpe and Woolf (2003); Richardson (2018) | At-least-once delivery and dead letters; idempotent consumers |

### Sources cited in Part 3 practitioner notes, Chapters 27 to 30 (K12-01, recalled December 2026, not re-fetched)

| Chapter | Source | Used for |
| --- | --- | --- |
| Ch 27 | Richardson, *Microservices Patterns* (2018), sagas; Kleppmann (2017), derived data and stream processing | A saga's lack of isolation and its countermeasures; read models and replay |
| Ch 28 | Kegel, "The C10K problem"; Cohen, "Incentives Build Robustness in BitTorrent" (2003); Kurose and Ross, *Computer Networking* | Thread-per-connection limits; tit-for-tat; peer-to-peer distribution |
| Ch 29 | Jonas et al., "A Berkeley View on Serverless Computing" (2019); Shahrad et al., "Serverless in the Wild", USENIX ATC 2020 | Drawbacks of the model; rarely invoked functions and cold starts |
| Ch 30 | Netflix Eureka documentation (self-preservation); Newman (2021); Richardson (2018); Fowler and Lewis (2014) | A registry that stops evicting on mass missed heartbeats; the distributed monolith |

### Sources cited in Part 4 practitioner notes, Chapters 31 to 34 (K12-02, recalled December 2026, not re-fetched)

| Chapter | Source | Used for |
| --- | --- | --- |
| Ch 31 | Leveson and Turner, "An Investigation of the Therac-25 Accidents", *IEEE Computer* (1993); Goetz and others, *Java Concurrency in Practice* (2006) | A race that tests with one thread miss; check-then-act |
| Ch 32 | US General Accounting Office, report IMTEC-92-26 (1992); Fowler, *Patterns of Enterprise Application Architecture* (2002) | A rounding error that grows with time; the Money pattern |
| Ch 33 | Chess Programming Wiki, "Perft" and "Perft Results"; FIDE, *Laws of Chess* (2023) | Published counts as a test oracle; the rules of the moves |
| Ch 34 | KIP-429, Apache Kafka (2019); Kleppmann (2017); Kreps (2013) | Cooperative rebalancing; stream processing; the log abstraction |

### Sources cited in Part 5 practitioner notes, Chapters 35 to 37 (K13-01, recalled December 2026, not re-fetched)

| Chapter | Source | Used for |
| --- | --- | --- |
| Ch 35 | Georgiev and Shmatikov, "Gone in Six Characters: Short URLs Considered Harmful for Cloud Services" (2016); Archive Team URLTeam project | Short codes that can be scanned; links that die with the service |
| Ch 36 | Beyer and others, *Site Reliability Engineering* (2016), chapter 22; Brooker, "Exponential Backoff And Jitter" (2015); Nygard (2018) | Retries that multiply load; backoff with jitter; circuit breakers |
| Ch 37 | Redis documentation, INCR rate-limiter pattern; Stripe engineering blog (2017) | A counter that never expires after a failed call; rate limiters at scale |

### Sources cited in Part 5 practitioner notes, Chapters 38 to 40 (K13-01, recalled December 2026, not re-fetched)

| Chapter | Source | Used for |
| --- | --- | --- |
| Ch 38 | Knuth, *The Art of Computer Programming, Volume 3* (1998); Xu, *System Design Interview* (2020) | Tries; autocomplete design; the failure story is the lab's own |
| Ch 39 | Stripe engineering blog, idempotency keys (2017); RFC 9110; RFC 896 | A resent payment charged twice; idempotent methods; Nagle's algorithm |
| Ch 40 | RFC 5861; RFC 9111 | Stale-while-revalidate; HTTP caching |

### Sources cited in Part 5 practitioner notes, Chapters 41 to 43 (K13-02, recalled December 2026, not re-fetched)

| Chapter | Source | Used for |
| --- | --- | --- |
| Ch 41 | DeCandia and others, "Dynamo: Amazon's Highly Available Key-value Store" (2007); Merkle (1987) | Hinted handoff and anti-entropy chosen to keep accepting writes; hash trees |
| Ch 42 | Vattani, Chierichetti and Lowenstein, "Optimal Probabilistic Cache Stampede Prevention" (2015); Bloom (1970) | The stampede and early refresh; the Bloom filter |
| Ch 43 | McLean, "Critical vulnerabilities in JSON Web Token libraries" (2015); RFC 6238; RFC 7519; OWASP Password Storage Cheat Sheet | Tokens accepted with "alg: none"; one-time codes; token format; PIN and password storage |

### Sources cited in Part 5 practitioner notes, Chapters 44 to 46 (K13-02, recalled December 2026, not re-fetched)

| Chapter | Source | Used for |
| --- | --- | --- |
| Ch 44 | Kleppmann, "How to do distributed locking" (2016); Dean and Barroso, "The Tail at Scale" (2013); Richardson, *Microservices Patterns* (2018) | A paused lease holder and fencing tokens; hedged requests; the transactional outbox |
| Ch 45 | Karger and others (1997); Mirrokni, Thorup and Zadimoghaddam (2018) | The ring and bounded loads; the failure story is the lab's own |
| Ch 46 | Twitter Engineering, "Announcing Snowflake" (2010); RFC 9562 | Time-based IDs and refusing on a clock step; UUID version 7 |

### Sources cited in Part 6 practitioner notes, Chapters 47 to 49 (K13-03 part 1, recalled December 2026, not re-fetched)

| Chapter | Source | Used for |
| --- | --- | --- |
| Ch 47 | Silberstein and others, "Feeding Frenzy" (2010); Kleppmann (2017) chapter 1 | Push, pull and the hybrid feed; the failure story is the lab's own |
| Ch 48 | Lamport (1978); RFC 9293 | Ordering of events; sequence numbers, acknowledgements and retransmission; the failure story is the lab's own |
| Ch 49 | RFC 8216; the tus protocol; Huang and others (2014) | Renditions, segments and playlists; resumable uploads; buffer-based rate adaptation; the failure story is the lab's own |

### Sources cited in Part 6 practitioner notes, Chapters 50 to 52 (K13-03 part 2, recalled December 2026, not re-fetched)

| Chapter | Source | Used for |
| --- | --- | --- |
| Ch 50 | Sarwar and others (2001); Linden, Smith and York (2003) | Item-to-item collaborative filtering; the failure story is the lab's own |
| Ch 51 | Instagram Engineering, "Sharding & IDs at Instagram" (2011) | Time, logical shard and sequence in one id; the failure story is the lab's own |
| Ch 52 | Niemeyer, geohash.org (2008); Morton (1966) | The geohash and its base-32 alphabet; the interleaved bits behind it; the failure story is the lab's own |

### Sources cited in Part 6 practitioner notes, Chapters 53 to 55 (K13-04 part 1, recalled December 2026, not re-fetched)

| Chapter | Source | Used for |
| --- | --- | --- |
| Ch 53 | Wilson (1927); Miller (2009) | The Wilson interval; why a lower bound ranks better than a helpful share; the failure story is the lab's own |
| Ch 54 | Cormode and Muthukrishnan (2005); Manning, Raghavan and Schütze (2008) | The Count-Min Sketch and its error bound; inverted indexes and tokenisation; the failure story is the lab's own |
| Ch 55 | Garcia-Molina and Salem (1987) | Sagas as steps with compensations; the failure story is the lab's own |
| Ch 56 | Nygren, Sitaraman and Sun (2010) | Mapping users to servers; the failure story is the lab's own (recalled, not re-fetched) |
| Ch 57 | Kleppmann (2017) | Transactions and atomicity; the failure story is the lab's own (recalled, not re-fetched) |
| Ch 58 | Wasik and others (2018) | A survey of online judge systems; the failure story is the lab's own (recalled, not re-fetched) |
| Ch 59 | OWASP (Cross Site Scripting Prevention Cheat Sheet); Salton and Buckley (1988) | Output encoding and safe sinks; term weighting; the failure story is the lab's own (recalled, not re-fetched) |
| Ch 60 | Ellis and Gibbs (1989); Roh and others (2011) | Operational transformation; the RGA sequence type; the failure story is the lab's own (recalled, not re-fetched) |
| Ch 61 | Muthitacharoen, Chen and Mazières (2001); Xia and others (2016) | A low-bandwidth file system and content-defined chunking; the failure story is the lab's own (recalled, not re-fetched) |
| Ch 62 | Hart, Nilsson and Raphael (1968) | The A* search and admissible estimates; the failure story is the lab's own (recalled, not re-fetched) |
| Ch 63 | Apache Kafka documentation (Replication); Kreps, Narkhede and Rao (2011) | In-sync replicas, acks and unclean leader election; the failure story is the lab's own (recalled, not re-fetched) |
| Ch 64 | Pelkonen and others (2015); Beyer and others (2016) | Timestamp and value compression; alerting on symptoms; the failure story is the lab's own (recalled, not re-fetched) |
| Ch 65 | Westerlund and Wenger (2015), RFC 7667 | Mixers and selective forwarding topologies; the failure story is the lab's own (recalled, not re-fetched) |
| Ch 66 | Sculley and others (2015) | Hidden technical debt in ML systems; the failure story is the lab's own (recalled, not re-fetched) |
| Ch 67 | Saito and Rehmsmeier (2015); Elkan (2001) | Precision-recall against ROC on imbalanced data; cost-sensitive thresholds; the failure story is the lab's own (recalled, not re-fetched) |
| Ch 68 | Kaufman, Rosset and Perlich (2011) | Leakage in data mining; the failure story is the lab's own (recalled, not re-fetched) |
| Ch 69 | Hyndman and Athanasopoulos (2021) | Time series cross-validation; the failure story is the lab's own (recalled, not re-fetched) |
| Ch 70 | Platt (2000); Niculescu-Mizil and Caruana (2005) | Probability calibration; the failure story is the lab's own (recalled, not re-fetched) |
| Ch 71 | Sculley and others (2015); Breck and others (2017) | Hidden technical debt and the ML test score; the failure story is the lab's own (recalled, not re-fetched) |
| Ch 72 | Zinkevich, Rules of Machine Learning; Breck and others (2017) | Training-serving skew and tests on data and features; the failure story is the lab's own (recalled, not re-fetched) |
| Ch 73 | Efron and Tibshirani (1993); Kohavi, Tang and Xu (2020) | The bootstrap and online controlled experiments; the failure story is the lab's own (recalled, not re-fetched) |
| Ch 74 | Beyer and others (2016); Dean and Barroso (2013) | Service level objectives and tail latency; the failure story is the lab's own (recalled, not re-fetched) |
| Ch 75 | Gama and others (2014); Dal Pozzolo and others (2018) | Concept drift and delayed labels in fraud detection; the failure story is the lab's own (recalled, not re-fetched) |
| Ch 76 | Harchol-Balter (2013); Jacob and others (2018) | Queueing theory for latency near full load and integer-only quantization; the failure story is the lab's own (recalled, not re-fetched) |
