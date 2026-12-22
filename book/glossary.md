# Glossary

Some words keep one meaning throughout this book. *Must*, *should* and *may* follow the usual rule: must is required, should is the default that needs a reason to skip, may is allowed. *Latency* is the time one request takes; *throughput* is how many requests finish per second; they are different measures and neither stands in for the other. *Availability* is the share of requests answered; *durability* is whether a committed change survives a failure; a system can have one without the other. Each chapter spells out an abbreviation the first time it uses it.

**A* search.** Dijkstra's algorithm with the queue ordered by time so far plus an estimate of the time left, so that it explores far fewer junctions (Chapter 62).

**A/A test.** An experiment that gives both arms the same model, so that any significant difference is a false alarm; about 5% of such tests should show one (Chapter 73).

**Abuse case.** A use case written from the attacker's side: an actor, an asset and the wrong thing the actor does, tested like any other case (Chapter 79).

**Acceptance criterion.** A check that the customer agrees will show a requirement is met, such as a test that reports a result at or under the planned value (Chapter 77).

**Access token.** A short-lived signed document of claims (who, until when) that any server can check without a database lookup (Chapter 43).

**Accidental complexity.** Difficulty that comes from the way we chose to build, not from the problem itself (Chapter F2).

**ACID.** The four guarantees of a transaction: atomicity, consistency, isolation and durability (Chapter 4).

**ACID consistency.** A transaction moves the database from one valid state to another, with declared rules such as constraints kept true; not the same as consistency in the CAP theorem (Chapter 4).

**Actor.** Anyone or anything that acts on a system, such as a user, a service, a scheduled job, an agent or an attacker, named by what it may do (Chapter 79).

**Adaptive bitrate.** Streaming video as a ladder of renditions cut into short segments listed in a manifest, with the player choosing the rendition for each segment from its measured throughput and buffer (Chapter 49).

**Admissible estimate.** An estimate of the time left that never exceeds the true time, so that A* still finds the fastest route (Chapter 62).

**Alert hysteresis.** Clearing an alert only when the reading falls below a lower threshold than the one that raised it, so that one problem does not alert again and again (Chapter 64).

**Anti-entropy.** A background repair in which replicas compare their data and copy what differs (Chapter 41).

**AP systems.** Systems that answer on every side of a partition and reconcile later, which can lose or duplicate writes (Chapter 3).

**API gateway.** One front door for many services' APIs: it identifies, authenticates and rate-limits each request and routes it to the right service (Chapter 25).

**Asset.** Something worth protecting, such as a mark, a code or a log, that has an owner who can say what its loss costs (Chapter 79).

**Assumption.** Something a requirement or design takes as true without having checked it, written down so that it can be found and tested later (Chapter 77).

**Asynchronous replication.** The leader acknowledges a write once it has written it itself; fast, but anything not yet shipped is lost if the leader dies (Chapter 19).

**At-least-once delivery.** A queue promise that every message is delivered one or more times: never lost, sometimes repeated (Chapter 26).

**Atomic increment.** Adding one to a count and returning the new value as a single indivisible step, so no other change can slip in between (Chapter 37).

**Atomicity.** All of a transaction happens, or none of it; a crash halfway leaves no trace (Chapter 4).

**Attempt limit.** The number of tries a step gets before the flow gives up and undoes what it did (Chapter 88).

**Audit event.** A record that a check ran, with the event name, the actor and the outcome, and never the protected data (Chapter 79).

**Authentication.** Proving who an actor is, usually with a token the system issued earlier; it does not say what the actor may do (Chapter 79).

**Authorisation.** Deciding what an authenticated actor may do to a given asset (Chapter 79).

**Autoscaling.** Measuring load on a schedule and adding or removing machines to match it; a reactive autoscaler lags a spike by its measuring interval and the boot time (Chapter 13).

**Availability.** In the CAP theorem, every request sent to a working node gets a non-error response (Chapter 3).

**Availability bitmap.** One bit per room per night, 1 for taken, so that one AND with a mask of a stay's nights shows whether the room is free (Chapter 57).

**Average.** The sum of the values divided by how many there are; a few extremes can pull it far from a typical value (Chapter F10).

**B-tree index.** A sorted second structure, a shallow tree of pages, that maps each value of a column to where its row lives, so a lookup reads one page per level (Chapter 12).

**Back-pressure.** Refusing or slowing new work when a bounded queue is full, so that the overload shows at the producer instead of as a growing wait (Chapter 44).

**Backup.** A separate, older, ideally immutable copy of data, which survives deletion, corruption and ransomware that redundancy copies to every replica (Chapter 20).

**Base rate.** Each group's own share of the thing being looked for, such as the share of its payments that are fraud (Chapter 73).

**Base62.** A way to write a number with 62 symbols (0-9, A-Z, a-z), so that five characters hold about 916 million different codes (Chapter 35).

**Baseline scorer.** A simple scorer, such as the analysts' rules or the single strongest signal, that a model must beat to be worth its cost (Chapter 70).

**Batch processing.** Running a job over a bounded set of data that has already been collected, to produce a result once (Chapter 10).

**Best fit.** Giving each arrival the smallest free bay that fits, so large bays stay free for large vehicles (Chapter 31).

**Big-O.** A short way to say how the cost of a job grows with the size of its input, such as O(1), O(n) or O(n squared) (Chapter F8).

**Birthday estimate.** The rule that n codes drawn at random from N possible codes give about n²/2N colliding pairs, so collisions begin long before the space is full (Chapter 35).

**Bit and byte.** A bit is one binary digit, 0 or 1; a byte is eight bits and holds 256 values (Chapter F3).

**Blast radius.** The share of capacity or users affected when one component fails; one machine is 100%, one of n identical machines is 1/n (Chapter 13).

**Bloom filter.** A compact set that answers "certainly not" or "maybe" for a key: it never says no to a member, and it says maybe to a few non-members at a chosen rate (Chapter 42).

**Bootstrap interval.** A range for a metric, found by resampling the test set with replacement many times and taking the middle 95% of the results (Chapter 73).

**Bottleneck.** The tier or part that limits the throughput of the whole system (Chapter 1).

**Boundary.** The line that separates a system from its environment; inside it are the parts you design and answer for (Chapter F1).

**Bounded loads.** A rule that no server takes more than a set multiple of the average load; a key whose owner is full goes to the next server with room (Chapter 45).

**Brier score.** The mean squared gap between each score and its outcome; the lower it is, the closer the scores are to the truth (Chapter 70).

**Bulkhead.** A separate limit of workers or connections for each route or dependency, so one slow back end cannot use up what the others need (Chapter 25).

**Business rule.** A statement of policy the system must obey, given an ID and its value defined once so that requirements and tests point to it (Chapter 77).

**Cache.** A small, fast store that keeps a copy of recently used data so the next request for it is quick (Chapter F3).

**Cache avalanche.** Many cached entries expiring in the same moment because they were stored together with the same lifetime, so that rebuilds arrive together (Chapter 42).

**Cache key.** The values a cache uses to decide whether two requests are the same; if the answer depends on anything outside the key, one user can be served another's page (Chapter 23).

**Cache partitioning.** Spreading keys across several cache servers so that every client can tell, without asking anyone, which server holds a key (Chapter 15).

**Cache penetration.** Lookups for keys that do not exist, which never find anything in the cache and so always reach the database (Chapter 42).

**Cache stampede.** Many requests missing the same hot key at once and each rebuilding it, so that the database behind the cache is flooded (Chapter 42).

**Cache-aside.** A caching pattern in which the application reads the cache first and, on a miss, reads the database and stores the result in the cache (Chapter 14).

**Cache-Control.** The HTTP header with which an origin says whether a response may be cached, by whom and for how long (Chapter 23).

**Calibrated score.** A score for which, among transactions scored about p, a share p turn out to be fraud (Chapter 70).

**CAP theorem.** During a network partition, a distributed system must give up either consistency or availability (Chapter 3).

**Capacity.** The highest throughput a system can sustain (Chapter 2).

**Capped applause.** A limit on how much one reader's claps count towards a story's ranking, or a count of readers who clapped instead of claps (Chapter 59).

**Cart hold.** A claim on one item while its buyer pays, ended by payment or a timer, so that abandoned carts return stock to sale (Chapter 55).

**Change data capture.** Reading the log in which a database records each change, so that every change is seen, including both of two changes made to one row between polls (Chapter 87).

**Change impact.** The set of design items and tests to revisit when a need or requirement changes, found by following the traceability links from the changed item (Chapter 78).

**Change intake.** Sorting each request into a change request, an enhancement or maintenance before it is estimated, because each has its own owner and cost (Chapter 78).

**Change management.** Telling the people a change touches, agreeing when it happens and keeping a way back, so that a change is a plan and not a surprise (Chapter 83).

**Characterisation test.** A check that records what a system does now, right or wrong, with expected values worked out from the data, so that a change that alters the behaviour shows up (Chapter 87).

**Check-then-act.** A fault in which a program checks a fact, then acts on it after the fact has changed; a lock or a conditional write makes the two steps one (Chapter 31).

**Choreography.** A way to run a saga in which each service reacts to the others' events and nothing coordinates (Chapter 27).

**Chunk hash.** A strong hash of one chunk of a file, used as the chunk's name so that the server can say which chunks it already holds (Chapter 61).

**Circuit breaker.** A guard that stops calls to a failing provider after a run of failures, sends them elsewhere for a while, then tries the provider again (Chapter 36).

**Class.** A blueprint that bundles data with the functions that work on it (Chapter F8).

**Clean election.** Choosing a new leader only from the in-sync replica set, so that the new leader holds every acknowledged message (Chapter 63).

**Client and server.** A client asks for something; a server waits for asks and answers them (Chapter F4).

**Clock step.** A sudden change of a machine's clock, usually backwards, after time synchronisation; a generator that ignores it can repeat IDs (Chapter 46).

**Coherence.** The cost of workers agreeing with each other, such as cache lines bouncing or replicas confirming writes; it can make throughput fall as workers are added (Chapter 1).

**Cold start.** The wait of a request that finds no idle instance while the platform starts one (Chapter 29).

**Column.** One named kind of fact that every row of a table holds (Chapter F5).

**Column store.** A layout that keeps each column together, so a report reads only the columns it needs; suits OLAP (Chapter 12).

**Commit.** One saved point in a repository's history, with a message that says what changed (Chapter F6).

**Compensating step.** A step that undoes the effect of an earlier saga step by adding a new fact, such as a refund after a charge (Chapter 27).

**Component.** One part of a system that you can name and point at (Chapter F1).

**Composite index.** An index on several columns, sorted by the first and then the second within it, which serves conditions on the leading columns only (Chapter 22).

**Compound key.** A shard key whose first part picks a group of shards and whose second part, such as a hash of the member, spreads rows within the group (Chapter 21).

**Comprehension.** A one-line way to build a list or dictionary from another sequence (Chapter F8).

**Conditional request.** A re-check that asks whether a copy has changed (If-None-Match with an ETag); if not, the reply is a short 304 Not Modified (Chapter 40).

**Connection pool.** A bounded set of open database connections that application workers borrow in turn, so that thousands of workers do not exhaust the server (Chapter 18).

**Consent.** A person's free, informed and specific agreement to a use of their data, given by a clear act and as easy to withdraw as to give (Chapter 80).

**Consistency.** In the CAP theorem, linearisability: every read returns the most recent acknowledged write, as if there were one copy of the data (Chapter 3).

**Consistent hashing.** Placing nodes and keys on a ring of hash values so that a key belongs to the first node clockwise from it; adding a node moves only the keys in its arc (Chapter 15).

**Consistent-hash ring.** A circle on which servers and keys are hashed; a key belongs to the first server clockwise from it, so adding or removing a server moves only one arc (Chapter 45).

**Consumer group.** A set of consumers that share the partitions of a log, each partition read by exactly one member; different groups read the same log independently (Chapter 34).

**Content fingerprint.** A short value worked out from a page's words, so that an exact copy at another address can be recognised (Chapter 89).

**Content-defined chunking.** Ending a chunk wherever a rolling hash of the last few bytes matches a pattern, so that chunk boundaries move with the content (Chapter 61).

**Contention.** Waiting caused by work that must happen one request at a time, such as taking a lock; it caps throughput (Chapter 1).

**Context manager.** A `with` block that sets something up and always tidies it up at the end, even after a fault (Chapter F8).

**Context propagation.** Passing the trace id and the caller's span id to the next service in a header, so that its spans join the same trace (Chapter 8).

**Coordinated omission.** A load-testing error: the tester waits for each reply before sending the next request, so it sends fewer requests exactly when the server is slow and under-reports latency (Chapter 2).

**Core.** One unit inside a processor that follows one stream of instructions at a time (Chapter F3).

**Cost per task.** What one finished piece of work costs: the model calls it makes, times the tokens in and out of each call, times the price per token, counted in whole minor units with the price dated as an assumption (Chapter 90).

**Count-Min Sketch.** A fixed grid of counters in which each word adds 1 to one counter per row and its count is the smallest of its counters, so it can be too high, never too low (Chapter 54).

**Coupling map.** A drawing of which programs read and write which shared data, built from what the code does and compared with what the documents say (Chapter 87).

**Covering index.** An index that holds every column a query needs, so the database never visits the table (Chapter 22).

**CP systems.** Systems that refuse requests they cannot make consistent, usually by using a majority quorum (Chapter 3).

**Crawl trap.** A part of a site that makes new addresses without end, such as a calendar whose every month links to the next (Chapter 89).

**Critical path.** The chain of spans a request waited for, found by walking back from the end through the children each span waited on; speeding up a span on it shortens the request (Chapter 8).

**Cursor pagination.** Paging by the last key seen, such as ids below 16, so that inserts cannot shift a page (Chapter 6).

**Data quality dimension.** One way to say how good a set of data is, such as accuracy, completeness, timeliness or consistency (Chapter 80).

**Data steward.** The named person responsible for one set of data: what it holds, who may use it, how long it is kept and how its quality is checked (Chapter 80).

**Data subject.** The person that personal data is about (Chapter 80).

**Database page.** The fixed-size block, typically 4 to 16 KB, in which a database stores rows on disk; disk and memory move whole pages, so query cost is roughly pages touched (Chapter 12).

**Database table.** A set of records of one kind, laid out as rows and columns (Chapter F5).

**Dead-letter queue.** A side queue that receives a message after too many failed receives, so that a person can inspect it and the main queue keeps moving (Chapter 26).

**Debouncing.** Waiting for a pause in typing before sending a request, so that one request replaces one per keystroke (Chapter 38).

**Debt register.** A list of the shortcuts a team chose on purpose, each with a cost to repay and a trigger that says when to repay it (Chapter 85).

**Decay.** Lowering old counts by a factor over time, set by a half-life, so recent lookups count more than old ones (Chapter 38).

**Decision record.** A short note of what was chosen, what else was considered, why, and what would reverse it (Chapter F2).

**Deduplication.** Dropping a message whose id has already been seen, so that a resend is shown once (Chapter 48).

**Delta-of-delta timestamp.** A timestamp stored as the change in the gap since the previous one; regular readings make that zero, which costs one bit (Chapter 64).

**Denormalisation.** Copying data into the places that read it so that a read needs no join; every copy must then be updated when the fact changes (Chapter 17).

**Design document.** A short document, ideally one page, that says what will be built, why, which assumptions it rests on and what it will not do (Chapter 78).

**Design review.** A planned reading of a design by people other than its author, before any code is written, to find gaps while they are cheap to fix (Chapter 85).

**Device token.** The address a phone's push service gives to one installed app, so that messages can be sent to that app on that phone (Chapter 36).

**Dictionary.** A set of key and value pairs that you look up by key (Chapter F7).

**Dictionary encoding.** Storing a column of repeated values as small codes that point into a short table of the distinct values (Chapter 12).

**Dijkstra's algorithm.** A shortest-path search that repeatedly takes the junction with the smallest time so far and relaxes its neighbours; when the goal comes off the queue its time is the fastest (Chapter 62).

**Disk.** Storage that keeps data without power; large and slow compared with memory (Chapter F3).

**DNS.** The Domain Name System, which turns a name into an IP address (Chapter F4).

**Document number.** The number printed on an invoice, receipt or similar document, taken from one counter for its type that never resets and leaves no gap; a voided number stays on record (Chapter 81).

**Document store.** A database that keeps self-contained documents, often JSON with nested data, so that a page can be read in one lookup (Chapter 17).

**Double-entry.** Recording every movement of money twice, as an amount taken from one account and the same amount put into another, so the two sides always match (Chapter 81).

**Driver.** A small piece of code that calls the part under test in place of a caller that is not built yet (Chapter 84).

**Durability.** Once the database says a change is committed, it survives a crash or a power cut (Chapter 4).

**Early refresh.** Rebuilding a cached page in the background shortly before it expires, with a chance that rises as expiry nears, so that nobody waits for a miss (Chapter 42).

**Edge cache.** A cache placed near the users that answers the popular requests and passes its misses up a tier (Chapter 40).

**Entitlement.** What one tenant's plan allows it to use or see, checked on the server for every request (Chapter 82).

**Erasure.** Removing a person's data on their request, or when its purpose has ended, so that the system can no longer use it; a rule that requires a record can limit it (Chapter 80).

**Erasure coding.** Storing k data blocks plus m coded blocks, any k of which rebuild the rest; 6+3 survives three failures for 50% extra storage (Chapter 20).

**Error budget.** The share of checks that a service level objective allows to miss; when it runs low, reliability work comes before new features (Chapter 74).

**Error message.** The text shown when validation fails; a good one says what happened and what to do next (Chapter 86).

**Escape-first rendering.** Turning every <, >, & and quote in a writer's text into characters the browser shows instead of runs, before the renderer adds any markup of its own (Chapter 59).

**Essential complexity.** Difficulty that belongs to the problem itself and cannot be designed away (Chapter F2).

**Estimate.** A rough answer worked out quickly, to the right size of number, before you build or measure (Chapter F10).

**Event.** A record of a fact that happened, named in the past tense and never changed, such as a payment being captured (Chapter 27).

**Event log.** The append-only record of every event, in order; read models are derived from it (Chapter 27).

**Event loop.** One thread that switches between many waiting requests, using little memory for each (Chapter 28).

**Event time.** When something happened, as opposed to when the system saw it (Chapter 10).

**Eventual consistency.** If writes stop, all replicas eventually hold the same value; until then reads may return old values (Chapter 7).

**Eviction policy.** The rule a full cache uses to choose which entry to remove when a new one arrives (Chapter 14).

**Evidence record.** A short note of the command that was run, the result that came out and the revision of the code, with any check not run marked NOT ASSESSED (Chapter F9).

**Exception.** An object that Python raises when something goes wrong at run time; it stops the program unless the code catches it (Chapter F7).

**Expected-cost threshold.** The score cut-off with the lowest total of fraud missed and friction cost for honest transactions flagged, found by trying every cut-off on held-out data (Chapter 67).

**Exponential backoff.** Waiting before each retry and doubling the wait each time, so that a struggling dependency gets room to recover (Chapter 11).

**Fail open.** Admitting every request while a guard, such as a limiter's store, is down; failing closed refuses every request instead (Chapter 37).

**Failover.** Promoting a follower to leader when the leader dies; choose the follower with the longest log (Chapter 19).

**Failure.** The moment a component stops doing what its interface promises (Chapter F1).

**Failure domain.** A set of parts that one event can take down together, such as an enclosure, power feed, rack or purchase batch (Chapter 20).

**Failure isolation.** The measures (timeouts, breakers, bulkheads, fallbacks) that keep one service's trouble from spreading (Chapter 30).

**Fair-share queue.** A queue that takes the next run from the student with the fewest runs waiting, so that one student's resubmissions do not delay everyone else (Chapter 58).

**Fallback.** A reduced answer a caller gives when an optional service fails, so the request still succeeds (Chapter 30).

**Fan-out.** Turning one event into many messages, one for each recipient who should get it (Chapter 36).

**Fan-out on read.** Building each reader's feed when the app is opened, by reading the newest posts of every account they follow and merging them (Chapter 47).

**Fan-out on write.** Copying each new post into every follower's feed when it is posted, so that opening the app is one read (Chapter 47).

**Feature registry.** The record of each feature's definition, window, version and owner, against which a model's feature versions are checked (Chapter 72).

**Feedback loop.** A chain in which a system's output comes back to change its input; it steadies the system when it shrinks a gap and makes it run away when it widens one (Chapter F1).

**FEN.** The standard one-line text form of a chess position: board, side to move, castling rights and en passant square (Chapter 33).

**Fencing.** Giving each leader a rising term number that storage or clients check, so writes from an old leader are refused (Chapter 19).

**Fencing token.** A number that rises with each lease; the store refuses a write whose token is lower than one it has already seen (Chapter 44).

**FIFO eviction.** First in, first out: an eviction policy that removes the oldest entry, however often it is used (Chapter 14).

**Firm decision.** A choice the team has settled and will reopen only on a new fact (Chapter 85).

**First fit.** Giving each arrival the nearest free bay that fits, which lets small vehicles fill the large bays (Chapter 31).

**Fit criterion.** The measurable part of a quality requirement: a measure, a percentile, a unit and the least, planned and best values (Chapter 77).

**Fixed window counter.** A limiter that counts requests in each whole window and rejects once the count reaches the limit; it can let twice the limit through at a window boundary (Chapter 5).

**Fleet sizing.** Choosing the number of machines for a peak load from the capacity of one machine, a target utilisation and one spare (Chapter 13).

**Flow.** The movement of a message, a sum of money or a file between two components (Chapter F1).

**Focal loss.** A training loss that multiplies each example's log loss by the chance of being wrong raised to a power, so easy, confident examples count for little (Chapter 67).

**Folder.** A place on the disk that holds files and other folders (Chapter F6).

**Follower.** A node that applies the leader's log in order, so it holds a prefix of that log (Chapter 19).

**Foreign key.** A column that holds the primary key of a row in another table (Chapter F5).

**Forward proxy.** A proxy that acts for clients, such as a campus proxy that every browser goes through on the way out (Chapter 23).

**Friction cost.** The price an honest customer or agent pays when a transaction is held for a check, delayed or blocked (Chapter 66).

**Frontier.** In a program that collects web pages, the list of addresses found but not yet visited (Chapter 89).

**Full table scan.** Answering a query by reading every row of a table; its cost grows with the size of the table (Chapter 12).

**Function.** A named block of code that takes inputs and gives back a result (Chapter F7).

**Function as a service.** A platform that runs your function in instances it creates and destroys as requests come, and bills per request and running time (Chapter 29).

**Functional requirement.** A statement of something the system must do, such as booking an appointment (Chapter 77).

**Further training.** Changing a model's own numbers by showing it many more examples; also called fine-tuning (Chapter 90).

**Gateway aggregation.** Calling several services in parallel through the gateway and returning one combined response, which waits for the slowest call, not the sum (Chapter 25).

**Geohash.** A location written as a short text string by halving the longitude and latitude ranges in turn, so that points sharing a prefix lie in the same cell (Chapter 52).

**Git.** A program that records the history of a folder of files (Chapter F6).

**Golden set.** A fixed list of questions, each with words the answer must and must not contain, used to check output that differs from run to run (Chapter 84).

**Gossip.** A way for nodes to spread an update with no coordinator: each round, every node that knows it tells one random node (Chapter 7).

**Graph store.** A database that keeps nodes and edges for queries that follow relationships many steps deep (Chapter 17).

**Gravity formula.** A ranking score that divides a question's votes by a power of its age, so that old questions fall and the front page stays fresh (Chapter 53).

**Greedy settlement.** Settling balances by repeatedly letting the biggest debtor pay the biggest creditor; n members need at most n - 1 transfers (Chapter 32).

**Group sequence.** A number the server gives each message of a group, in the order it stores them, so that every member sorts the conversation the same way (Chapter 48).

**Group split.** A split that keeps every transaction of a customer or account on one side, so that the model cannot score well by remembering individuals (Chapter 69).

**Hash function.** A function that turns a key into a large number that looks random and is always the same for the same key (Chapter 15).

**Hash index.** An index that finds an exact match in one step but cannot serve ranges (Chapter 22).

**Hash placement.** Sending a row to the shard given by a hash of its key, which spreads rows evenly but scatters group and range queries (Chapter 21).

**Hash table.** A structure that turns a key into a slot number and goes straight to the slot, so lookup does not scan; Python's dictionary and set are hash tables (Chapter F8).

**Head-based sampling.** Deciding at the first span, before anything is known about the request, whether to keep its trace (Chapter 8).

**Head-of-line blocking.** One missing message holding back every later message that is waiting to be shown in order (Chapter 48).

**Header.** One line of extra information in a request or reply, written as a name, a colon and a value (Chapter F4).

**Health check.** A cheap question a balancer asks each back end on a schedule, so that it stops sending traffic to one that fails or answers too slowly (Chapter 39).

**Heap.** A structure that always gives the smallest item first and keeps that order cheaply as items come and go (Chapter F8).

**Heartbeat.** A small message sent at fixed intervals on a quiet connection, so that a dead peer is found and its resources freed (Chapter 24).

**Hedged request.** A second copy of a read, sent to another replica when the first is slower than usual; the first reply wins (Chapter 44).

**Hexadecimal.** Numbers written in base 16 with the digits 0 to 9 and a to f; two digits stand for one byte (Chapter F3).

**Hidden dependency.** A read or write that the code makes and the documents do not mention, found by comparing the declared use of data with the actual use (Chapter 87).

**Hinted handoff.** A repair in which another node accepts a write meant for a replica that is down, keeps it with a note, and hands it over when the replica returns (Chapter 41).

**Hit ratio.** The share of lookups a cache answers without going to the source; average latency is the hit share times the cache time plus the miss share times the source time (Chapter 14).

**Hold period.** How long a condition must last before it raises an alert, so that noise is ignored (Chapter 64).

**Home node.** The one node that counts for a given key, because the router sends all of that key's requests to it (Chapter 37).

**Horizontal scaling.** Adding capacity by running more machines behind a load balancer; grows in small steps and works best with stateless servers (Chapter 13).

**Hot counter.** A count, such as the likes on one listing, kept in one row whose lock lets only one write finish at a time, so heavy traffic queues behind it (Chapter 51).

**Hot key.** A key that carries a large share of the traffic, so one partition stays busy however many partitions there are (Chapter 34).

**HTTP.** The rules for a web request and its reply: plain text with a start line, headers, a blank line and a body (Chapter F4).

**Hybrid feed.** A feed that pushes posts from accounts with fewer followers than a threshold and pulls the rest when the feed is opened (Chapter 47).

**Hybrid search.** Running keyword and vector search and merging the two lists, so that a result high in either list rises (Chapter 89).

**Idempotency.** The property that doing an operation twice has the same effect as doing it once (Chapter 6).

**Idempotency key.** A unique value the client sends with a request so the server can recognise a retry and return the stored response without repeating the side effect (Chapter 6).

**Idempotent consumer.** A queue worker that records each job's key as done in the same step as the work and skips keys already recorded, so a repeated delivery does no repeated work (Chapter 26).

**Image variant.** A stored copy of a photo at one size (thumbnail, feed or large), so that a client can fetch the smallest that fills its screen (Chapter 51).

**Incident commander.** The one person who runs an incident, deciding what is tried next and who tells the users; the commander does not fix the fault (Chapter 83).

**In-sync replica set.** The leader plus the followers that are no further behind than a lag limit; a follower that falls behind leaves the set and rejoins when it catches up (Chapter 63).

**Independent events.** Events that do not affect each other, so the chance that all happen is the product of their chances (Chapter F10).

**Independent expected value.** The right answer for a test, worked out by a method other than the code under test, so that a bug in the code is not copied into the answer (Chapter 84).

**Inherited permission.** Access to a file taken from the nearest rule on a folder above it, instead of from a copy stored on the file (Chapter 61).

**Input and output.** An input crosses a system's boundary inward; an output crosses it outward (Chapter F1).

**Input validation.** A check, made before the system acts, that what the user typed is acceptable (Chapter 86).

**Interface.** The agreed way for one component to ask another for something (Chapter F1).

**Invalidation.** Deleting or updating a cached entry when its source changes, so the cache does not serve the old value (Chapter 14).

**Invariant.** A fact that must be true after every change, such as shares summing to the amount or balances summing to zero (Chapter 32).

**Inverted index.** An index that maps each word to the rows that contain it, used for text search (Chapter 22).

**IP address.** The number that names one machine on a network; 127.0.0.1 always means this machine (Chapter F4).

**Isolation.** Concurrent transactions do not see each other's partial work (Chapter 4).

**Item-to-item similarity.** A score for how alike two items are from the people who used both; here cosine similarity, the shared listeners divided by the square root of the product of each song's listeners (Chapter 50).

**Jitter.** Randomness added to a retry wait so that clients that failed together do not retry together (Chapter 11).

**Join.** A query step that pairs each row of one table with the matching rows of another by comparing keys (Chapter F5).

**JSON.** A text format that writes named values inside curly braces; most web services send data this way (Chapter F4).

**Keep-alive.** Reusing one TCP connection for many requests instead of opening a new one each time (Chapter 39).

**Key-value database.** A database that maps a key to an opaque value and can only look up by key (Chapter 17).

**Kilobit.** 1,000 bits; link speeds are given in kilobits per second, while file sizes are given in bytes, which are eight bits each (Chapter F10).

**Label delay.** The time between a fraud and its report, which is when it can first be labelled; recent transactions are not yet labelled (Chapter 66).

**Label maturity.** The share of a period's frauds that have been reported so far; a recall figure is shown with it and revised as labels arrive (Chapter 75).

**Largest-remainder method.** Splitting an amount by weight: give each member the whole part of their share, then hand the leftover units to the largest fractional remainders (Chapter 32).

**Language model.** A program that has learned from a very large body of text to continue a given text with the words most likely to follow; it writes fluent text, does not look facts up and can give a different answer on another run (Chapter 90).

**Last writer wins.** A conflict rule that keeps the write with the latest timestamp and silently discards the others (Chapter 3).

**Latency.** The time one request takes, from arrival until its response leaves; service time plus waiting time (Chapters F3 and 2).

**Lazy expiry.** Deleting an expired item only when someone asks for it, which leaves items nobody asks for in the store for ever (Chapter 35).

**Leader.** The one node in a replicated group that accepts writes and ships its log, in order, to the followers (Chapter 19).

**Leaderless replication.** The client writes to several nodes and reads from several, using quorums, and accepts conflicts in return for availability (Chapter 19).

**Leaky bucket.** A limiter that queues requests and releases them at a constant rate, which smooths bursts at the cost of delay (Chapter 5).

**Least connections.** A balancing rule that sends each request to the server with the fewest requests in progress, which adapts to a slow server (Chapter 16).

**Ledger invariant.** The rule that after every posting, reversal and retry the debits and credits of the ledger are equal, as are those of each posting (Chapter 81).

**Legacy system.** A system in use that matters, but that its current team did not build and does not fully understand (Chapter 87).

**LFU.** Least frequently used: an eviction policy that removes the entry used the fewest times (Chapter 14).

**Lifecycle.** The stages software passes through from idea to retirement, each ending in a gate (Chapter F2).

**List.** An ordered set of values in square brackets, read by position from zero (Chapter F7).

**Little's Law.** In a stable system, the average number of requests inside it equals the arrival rate times the average time each spends inside: L = λW (Chapter 2).

**Live position.** The last place a phone reported, shown together with its age so that nobody takes an old report for the present (Chapter 62).

**Load balancer.** A service that accepts requests and forwards each to a server in a pool, so that clients see one address and the pool can grow, shrink and lose members (Chapter 16).

**Load shedding.** Rejecting some requests early, when a queue is too long for them to meet their deadline, to protect the requests that can still succeed (Chapter 2).

**Lock.** A device that lets one thread at a time work on a shared value, which prevents a race (Chapter F3).

**Logarithm.** The number of times you multiply, or halve, to reach a value; the logarithm base 2 of 1,024 is 10 (Chapter F10).

**Long polling.** The client asks and the server holds the request open until something changes, then answers, and the client asks again at once (Chapter 24).

**Long-running workflow.** A business flow of several steps that takes longer than one request, so that a failure, a restart or a wait can stop it half way (Chapter 88).

**Loop.** A block of code that runs again and again, once for each item or while a test stays true (Chapter F7).

**Lost update.** Two nodes read the same value and both write back a change, so one of the changes disappears (Chapter 37).

**Low literacy.** A reading ability that makes long words and sentences hard; it shapes a design towards short words, examples and numbered choices (Chapter 86).

**LRU.** Least recently used: an eviction policy that removes the entry unused for the longest time (Chapter 14).

**Machine number.** The number that tells apart the machines making time-based IDs; it must be handed out by one authority so that no two share it (Chapter 46).

**Majority quorum.** A rule that an operation succeeds only if more than half the nodes take part, so two sides of a partition cannot both accept writes (Chapter 3).

**Map tile.** One square of the world map: 1 at zoom 0, 4 at zoom 1 and 4^z at zoom z, so a phone fetches only the tiles on screen (Chapter 62).

**Materialised path.** Each comment stores its chain of ancestors as text, with ids padded to one width, so that sorting by it returns a thread in display order in one query (Chapter 53).

**Maturity window.** The number of most recent days left out of training, about as long as the typical report delay, so that the labels kept are nearly final (Chapter 68).

**Median.** The middle value when the values are put in order; a few extreme values do not move it (Chapter F10).

**Memory.** Fast, small storage for the data the processor is working on now; it forgets when the power goes off (Chapter F3).

**Merkle tree.** A tree of hashes, with a hash for each record at the leaves and a hash of each pair above, so that two replicas can find the few records that differ by comparing roots and opening only the branches that disagree (Chapter 41).

**Mesh call.** A group call in which every phone sends its audio to every other, so each phone's uplink grows with the size of the call (Chapter 65).

**Method.** The first word of an HTTP request, such as GET or POST, which says what the client wants done (Chapter F4).

**Micro-batching.** Scoring several waiting requests in one call, with a cap on how long the first one waits, so that they share the fixed cost of the call (Chapter 76).

**Microservice.** A small service that one team deploys on its own, scales separately and gives its own data store (Chapter 30).

**Minimisation.** Collecting only the data the stated purpose needs (Chapter 80).

**Minimum in-sync size.** The fewest replicas that must be in sync for the leader to accept a write; below it the leader refuses writes instead of trusting one copy (Chapter 63).

**Minor unit.** The smallest whole piece of a currency; the book stores money as whole numbers of minor units (Chapter F5).

**Mixing server (MCU).** A server that decodes everyone in a call and sends each phone one mix: cheap for phones, expensive for the server (Chapter 65).

**Model registry.** The short list of runs allowed into production, each with a version number, whose history promotion and rollback add to and never erase (Chapter 71).

**Module.** A file of Python code that you can load with `import` (Chapter F8).

**Modulo hashing.** Choosing the server as the hash of the key modulo the number of servers; it spreads evenly but moves N out of N + 1 keys when a server is added (Chapter 15).

**Multi-leader replication.** Several sites each accept writes and exchange them; it suits offline branches but creates conflicts when two sites change the same record (Chapter 19).

**Mutual match.** A pairing that needs a yes from both sides, recorded once under a key that can exist only once, so that none is lost and none is doubled (Chapter 52).

**Nagle's algorithm.** A TCP rule that holds small pieces of data until the last one is acknowledged; on a kept-open connection it can add delay, so servers set TCP_NODELAY (Chapter 39).

**Navigation map.** A drawing of every screen of a menu and every move between screens, which shows the steps to a goal and the dead ends (Chapter 86).

**Net balance.** What a member paid minus what they owe over a season; the balances of a group always sum to zero (Chapter 32).

**Noisy neighbour.** A tenant that uses so much of a shared resource that the others slow down or fail; a limit for each tenant, counted apart, contains it (Chapter 82).

**Nonce.** A random value used once; the app sends it when sign-in starts and expects to find it inside the identity token that comes back (Chapter 43).

**Non-functional requirement.** A statement of how well the system must do its work or within what limits, such as speed, availability or security; this book also calls it a quality requirement (Chapter 77).

**Non-goal.** Something a design deliberately does not try to do, written down so that nobody expects it (Chapter 78).

**Normalisation.** Storing each fact once, in one place, and linking to it by key, so a change is written once (Chapter 17).

**NoSQL.** A name for several families of data stores that relax parts of the relational model: document, key-value, wide-column and graph (Chapter 17).

**NOT ASSESSED.** The words written in a record for a check that was not run, so that nothing is claimed about it (Chapter F9).

**OAuth 2.** A standard that lets an app act for a customer at another service without holding the customer's password; it grants authority, not identity (Chapter 43).

**Offered load.** The work that arrives in a period divided by the work the cores can do in it; near 100% the queue grows quickly and above it without limit (Chapter 76).

**Offset.** An event's position in its partition; a consumer commits the offset it has processed up to (Chapter 34).

**Offset pagination.** Paging by position, such as items 21 to 30, which repeats or skips items when rows are inserted or deleted between pages (Chapter 6).

**OLAP.** Online analytical processing: reading many rows but few columns, less often, such as monthly reports and dashboards (Chapter 12).

**OLTP.** Online transaction processing: reading and writing a few rows at a time, many times a second, such as payments and bookings (Chapter 12).

**One-time code.** A short code made from a shared secret and the current time step (TOTP, RFC 6238), used once to approve a risky action (Chapter 43).

**Online status.** Whether a member is connected now, or when they were last seen; also called presence (Chapter 48).

**OpenID Connect.** A layer on OAuth 2 that adds an identity token proving who signed in (Chapter 43).

**Operational transformation.** Rewriting a remote edit against each local edit it did not know about, so that every copy ends with the same text (Chapter 60).

**OPT.** Belady's optimal policy: evict the entry whose next use is furthest away; no real cache can see the future, but OPT gives the best hit ratio any policy could reach (Chapter 14).

**Option.** A word added to a command, such as `--seed 2`, that changes what a program does; `--help` lists them (Chapter F9).

**Orchestration.** A way to run a saga in which one coordinator tells each service what to do next and records the saga's state (Chapter 27).

**Origin shield.** A regional cache in front of the origin that answers the misses several edge caches share, so the origin sees each popular item about once (Chapter 40).

**Orphan.** An item with a missing link in a traceability table: a requirement with no test, a test with no requirement or a design item with no need (Chapter 78).

**Outbox.** A table written in the same database transaction as the data it describes; a relay reads it and publishes each message at least once (Chapter 44).

**Overbooking.** Accepting more bookings than there are rooms, because some guests never arrive; the right number follows the no-show rate and the cost of each mistake (Chapter 57).

**PACELC.** An extension of CAP: if there is a Partition, choose Availability or Consistency; Else, choose Latency or Consistency (Chapter 3).

**Paired comparison.** Scoring two models on the same resample, so that they share the luck of the test set and the interval on their difference is narrower (Chapter 73).

**Parallel run.** Running the old and new systems together on the same input and comparing their answers before anyone relies on the new one (Chapter 87).

**Partition.** One ordered slice of a log, held on one broker and replicated; a key decides which partition an event goes to (Chapter 34).

**Partition tolerance.** The system keeps operating when the network drops or delays messages between its nodes (Chapter 3).

**Partitioned log.** An append-only list of events split into partitions, which many consumers can read and read again (Chapter 34).

**Path.** The written address of a file or folder (Chapter F6).

**Peer to peer.** A system in which every machine is both client and server, so each new machine adds upload capacity (Chapter 28).

**Percentile.** The value that a stated share of observations do not exceed; p99 is the latency that 99% of requests do not exceed (Chapter 2).

**Performance.** How fast a system serves one unit of load (Chapter 1).

**Perft.** The number of legal move sequences of a given length from a chess position, used with published counts to test a move generator (Chapter 33).

**Perft divide.** Splitting a perft count by first move, to compare with a trusted program and find the move under which a bug lives (Chapter 33).

**Personal data.** Any information about a person who can be identified from it, alone or with other data (Chapter 80).

**PKCE.** Proof Key for Code Exchange: a mobile app sends the hash of a random secret when sign-in starts and the secret itself when it swaps the code for a token, so a stolen code is useless (Chapter 43).

**Platt scaling.** Fitting two numbers on later data so that a sigmoid of the model's linear score matches outcomes; it fixes what scores mean and leaves their order unchanged (Chapter 70).

**Point-in-time feature.** A feature computed for one transaction from only the events timestamped before it, so that it matches what production can know (Chapter 68).

**Poison message.** A message that fails every time it is processed, such as a job with an invalid phone number (Chapter 26).

**Popularity skew.** Uneven popularity, in which a few items receive most of the requests; it lets a small cache answer a large share of lookups (Chapter 14).

**Population stability index.** A score of how far the share of values in each bin today has moved from the share at training time; above 0.2 is commonly read as a large shift (Chapter 75).

**Port.** A number that picks one program on a machine, as a flat number picks one home in a building (Chapter F4).

**Post-incident review.** A written account made after recovery of what happened, in time order, and what will change, each change with an owner; it describes the system, not a guilty person (Chapter 83).

**Posting.** One balanced group of entries written to a ledger at one time under a key; it is added and never changed (Chapter 81).

**Posting list.** The list of posts that contain one word; an inverted index maps each word to its posting list and a query intersects the lists (Chapter 54).

**Power.** A number multiplied by itself a stated number of times; two to the power 10 is 1,024 (Chapter F10).

**Power of two choices.** A balancing rule that picks two servers at random and sends the request to the less busy one; it needs only two counts per decision (Chapter 16).

**PR-AUC.** The area under the precision-recall curve, or average precision; a random score's PR-AUC equals the fraud rate (Chapter 67).

**Precision at k.** The share of the top k results that are wanted (Chapter 89).

**Predictive fill.** A nightly copy of the films a region is expected to watch onto its servers, chosen from yesterday's regional views and scheduled releases (Chapter 56).

**Prefetch.** Fetching what is likely to be needed next before it is asked for, to hide the start-up delay (Chapter 50).

**Primary key.** A column whose value is different in every row, so that it names one row (Chapter F5).

**Priority queue.** A queue that serves the most urgent waiting message first instead of the oldest (Chapter 36).

**Probability.** A number from 0 to 1 that says how likely something is (Chapter F10).

**Processor.** The part of a computer that carries out instructions (Chapter F3).

**Promotion check.** An automatic test, such as calibration on matured labels or a gain larger than chance, that a challenger must pass before it enters the registry (Chapter 71).

**Prompt injection.** Text inside data that is worded as an instruction to a model, such as a product description that says to ignore the rules; the defence is the design, with limited rights and text treated as data, and not a phrase filter (Chapter 90).

**Provisional decision.** A choice the team acts on while knowing it may change, because a named fact is not yet known (Chapter 78).

**Provisioned instance.** An instance you pay to keep warm at all times, which removes cold starts for that many requests at once (Chapter 29).

**Pseudo-legal move.** A move the piece's own rules allow, ignoring whether it leaves the mover's king attacked (Chapter 33).

**Python interpreter.** The program that reads Python code and runs it (Chapter F6).

**Quality attribute.** A property of a system as a whole, such as speed, safety or ease of change (Chapter F2).

**Quality scenario.** One concrete situation that tests a quality requirement: who does what, under which conditions, and what response is measured (Chapter 77).

**Quantisation.** Storing a model's weights, and perhaps its inputs, as small integers with a scale, so the model is smaller and faster but every value is rounded and values outside the chosen range are clipped (Chapter 76).

**Query.** One question put to a database in SQL (Chapter F5).

**Query planner.** The part of a database that chooses how to answer a query, picking the plan it estimates to be cheapest from its indexes and statistics (Chapter 12).

**Queue.** A line in which the first to arrive is the first to be served (Chapter F8).

**Quick usability test.** A short test in which about five users per group try a task on a paper or clickable prototype while you note where they stop or err (Chapter 86).

**Quorum.** The number of replicas an operation must reach: a write succeeds once W replicas acknowledge, a read asks R, and R + W > N makes every read overlap the latest write (Chapter 41).

**Race condition.** A fault in which the result depends on which thread runs first; a lost update is one kind (Chapter F3).

**Range placement.** Giving each shard a range of key values, or mapping groups to shards by a directory, which keeps related rows together but can make one shard hot (Chapter 21).

**Ranking.** Putting matching results in order, best first, by a score that can be taken apart to say why one result is first (Chapter 89).

**Rate.** An amount per unit of time, such as 50 requests per second (Chapter F10).

**Rate limiting.** Capping how many requests a client may make in a span of time (Chapter 5).

**Read model.** A table that answers questions, derived from the event log and rebuildable from it (Chapter 27).

**Read repair.** A repair in which a read that finds an old version writes the newest one back to the replicas it asked (Chapter 41).

**Read replica.** A copy of a database that serves reads and applies every write the primary takes, so it divides reads and never writes (Chapter 18).

**Read-your-writes.** A routing rule that sends a user's reads to the primary for a short window after that user writes, so they see their own change (Chapter 18).

**Rebalance.** A consumer group's reassignment of partitions when a member joins or dies (Chapter 34).

**Recall at k.** The share of the wanted results that appear in the top k results (Chapter 89).

**Reconciliation.** Matching a ledger line by line against an outside record, such as a statement, and listing each line that is missing or differs (Chapter 81).

**Redundancy.** Keeping spare copies of a part so that one failure does not stop the system; it helps only when the copies fail independently (Chapter 11).

**Refresh token.** A longer-lived token that is exchanged for new access tokens (Chapter 43).

**Relational model.** A way of storing data in tables with a fixed set of columns, linking rows by keys and joining tables to read related data (Chapter 17).

**Replay.** Applying the event log from the start, or from a snapshot, to rebuild a read model (Chapter 27).

**Replication.** Keeping copies of the same data on several machines, so that losing one machine does not lose the data and reads can be spread (Chapter 19).

**Replication lag.** The time a write takes to reach every replica; a read that lands on a lagging replica is stale (Chapter 7).

**Repository.** A folder that Git tracks, together with its history (Chapter F6).

**Reproducible.** Giving the same answer when another person runs the same command on the same code (Chapter F9).

**Request coalescing.** Letting one request per key go to the origin on a cache miss while the others wait for its answer (Chapter 23).

**Requirement.** A statement of what a system must do or be (Chapter F2).

**Re-ranking.** Scoring a short list a second time with a slower, better method; it can reorder the list but cannot add an item that the first search missed (Chapter 89).

**Resource limit.** A cap on a program's CPU time, memory or output, set by the operating system before the program starts (Chapter 58).

**Resumable upload.** An upload sent in chunks that the server counts, so that after a drop the client sends only what is missing (Chapter 49).

**Retention.** How long something is kept. For a log, it sets how far back a consumer can replay (Chapter 34). For a kind of personal record, it comes with a reason and an action at the end: erase, anonymise or archive (Chapter 80).

**Reversal.** A new posting with the opposite entries of an earlier one, so that the two cancel and the trail stays (Chapter 81).

**Reverse proxy.** A proxy that acts for servers: one address in front of a site that receives every request and passes it to the servers behind (Chapter 23).

**Reversing entry.** A new record that cancels an earlier one, such as a posting of equal size in the opposite direction, so that the history stays and the undo is visible (Chapter 88).

**Review card.** A fixed list of questions asked of every design, each answered yes, no or unknown (Chapter 85).

**Revision keyframe.** A full copy of a story kept every few revisions, so that rebuilding any revision applies only the differences since the nearest keyframe (Chapter 59).

**Risk-based testing.** Choosing and ordering tests by the risk of each failure, how bad it is times how likely, so the strongest tests go to the worst risks (Chapter 84).

**robots.txt.** A file in which a site says which paths programs should leave alone; it is a request and not a lock (Chapter 89).

**Rollback.** Putting the previous working version back in place of a new one that is failing (Chapter 83).

**Rollup.** A per-window summary (minimum, maximum, sum and count) that replaces old raw points and still draws averages and extremes (Chapter 64).

**Room-night row.** One row for one room on one night, with a unique key on the pair, so that a second booking of the same night fails (Chapter 57).

**Round robin.** A balancing rule that sends requests to servers in turn; counts are even but it ignores how busy each server is (Chapter 16).

**Rounding rule.** A stated rule for the part that does not divide evenly, such as giving leftover shillings to the first shares or sending ties to the even neighbour (Chapter 81).

**Row.** One record in a table (Chapter F5).

**Row key.** The value by which a wide-column store sorts its rows and finds them, so rows with neighbouring keys are stored together (Chapter 17).

**Row store.** A layout that keeps all the fields of a row together, so one page read returns the whole record; suits OLTP (Chapter 12).

**Runbook.** A written list of steps, in order, for one known kind of failure, short enough to follow when tired (Chapter 83).

**Runs log.** An append-only file in which every training run adds a record of its input hashes, its model hash and its results (Chapter 71).

**Saga.** A business action across services split into local steps, each with a compensating step run in reverse order if a later step fails (Chapter 27).

**Salt.** Random bytes, different for each customer, mixed into a password or PIN hash so that one guess cannot test every customer at once (Chapter 43).

**Scalability.** How a system's throughput changes as you add resources such as threads, cores or servers (Chapter 1).

**Scan pollution.** Harm done when a one-off pass over many rarely used items pushes the popular entries out of a cache (Chapter 14).

**Scatter-gather.** A query that does not name the shard key, so it must ask every shard and combine the answers (Chapter 21).

**Scheduled scaling.** Adding capacity at a set time before a known event, such as salary day, so the fleet is ready before the load arrives (Chapter 13).

**Schema.** The set of rules about what a record may hold; relational databases check it on write, and document stores usually leave it to the application (Chapter 17).

**Schema migration.** A change to the shape of a database made while the system runs, done in small steps so that old and new code both work at each step (Chapter 83).

**Seed.** The starting number that fixes a random series, so that a run can be repeated exactly (Chapter F8).

**Selective forwarding unit (SFU).** A server that receives one stream from each phone and forwards copies, so each uplink stays at one stream and the server never decodes (Chapter 65).

**Selectivity.** The fraction of rows a query picks out; an index helps most when the fraction is small (Chapter 12).

**Semi-synchronous replication.** The leader acknowledges a write once at least one follower confirms it; nothing acknowledged is lost if failover picks the longest log, and one dead follower does not stop writes (Chapter 19).

**Sequence CRDT.** A text structure in which every character has a unique id and records which character it follows, so replicas that have seen the same edits build the same sequence in any order (Chapter 60).

**Server-sent events.** One HTTP response kept open to stream text events from the server to the client, in one direction only (Chapter 24).

**Service discovery.** How a caller finds the instances of a service: by looking them up in a registry or by calling a load balancer that does (Chapter 30).

**Service-level objective.** A target for how well a service must work, such as 99.5 per cent of requests succeed each month; what it allows to fail is the error budget (Chapter 83).

**Service registry.** A table of the healthy instances of each service, kept by registration and heartbeats and trimmed by a TTL (Chapter 30).

**Session guarantees.** Promises between strong and eventual consistency, such as read-your-writes and monotonic reads, given to one user (Chapter 7).

**Session windows.** Windows made of a burst of activity per user, closed after a gap of inactivity (Chapter 10).

**Shadow deployment.** Running a new version on all traffic without acting on it, and comparing its decisions with the old version's on the same transactions (Chapter 74).

**Shard key.** The column whose value decides which shard owns a row; a query that names it goes to one shard (Chapter 21).

**Shard map.** A small table saying which database holds each logical shard, so that adding a database moves whole logical shards and changes no id (Chapter 51).

**Shard-aware id.** A 64-bit id that packs creation time, a logical shard number and a sequence, so ids sort by time and the shard can be read from the id itself (Chapter 51).

**Sharding.** Splitting the rows of a table across several independent databases, called shards, so that writes are divided as well as reads (Chapter 21).

**Shared hot set.** The few films that would overload one server, copied to every server in a city so that their viewers spread across all of them (Chapter 56).

**Short polling.** The client asks the server for news every few seconds, whether or not anything has changed (Chapter 24).

**Signed upload link.** A web address that lets whoever holds it upload one named file for a short time (Chapter 49).

**Sliding log.** A limiter that keeps the timestamp of every accepted request and counts those inside the last window; exact, but memory grows with the limit (Chapter 5).

**Sliding window counter.** A limiter that keeps two counters, the current and previous windows, and estimates the count in the sliding window from them (Chapter 5).

**Sliding windows.** Windows of fixed length that overlap, such as the last 60 seconds updated every 10 (Chapter 10).

**SMS.** Short Message Service: a text message over the mobile network, cut into parts when it is longer than one part holds (Chapter 86).

**Snapshot.** A saved copy of a read model's state, so a restart replays only the events after it (Chapter 27).

**Source of record.** The one copy of a fact whose value wins when copies disagree; every other copy is checked against it, because "one source of truth" is usually a goal and not a fact (Chapter F5, Chapter 81).

**Spend cap.** The most money one run of an assistant may use before it is stopped, set by a number and not by the model (Chapter 90).

**Spill placement.** Keeping each room on one gateway until it is full, then continuing on the next, so that room messages touch few gateways (Chapter 65).

**Split brain.** Two nodes both believe they are the leader and both accept writes, so the ledgers diverge (Chapter 19).

**SQL.** The Structured Query Language, which nearly every database speaks (Chapter F5).

**Staged migration.** A move made in small steps, each leaving the system working and able to be undone, with the recorded behaviour checked at every stage (Chapter 87).

**Stakeholder.** Anybody affected by a system or able to affect it (Chapter F2).

**Stale-if-error.** A Cache-Control extension that lets a cache serve an expired copy while the origin is failing (Chapter 23).

**Stale-while-revalidate.** A caching rule in which a stale copy is served at once while a fresh one is fetched in the background (Chapter 40).

**Starvation.** Low-priority work that never runs because higher-priority work never stops arriving (Chapter 36).

**Statistical power.** The chance that a test detects an effect of a stated size when it is real; for fraud it depends on the number of frauds, not of transactions (Chapter 73).

**State.** In a sign-in, a random value the app sends out and must get back unchanged, which shows that the reply belongs to the sign-in it started (Chapter 43).

**Status code.** The three-digit number at the top of a reply; the first digit tells whether to read, fix the request or wait (Chapter F4).

**Status page.** A page kept apart from the system it reports on, saying what is broken, since when and when the next update comes (Chapter 83).

**Steering.** The choice, when a viewer presses play, of the server that will stream the film, one that has it and has room (Chapter 56).

**Step cap.** The most model calls one run may make before it is stopped, so that a loop ends at a number you set (Chapter 90).

**Step count.** The number of key presses or entries a user makes to reach a goal (Chapter 86).

**Step key.** A value that names one effect of one flow, checked before the step acts, so that doing the step twice changes nothing (Chapter 88).

**Sticky routing.** Sending a user's or key's requests to the same server each time, for example by hashing, at the cost of uneven load (Chapter 16).

**Stop word.** A common word, such as "the" or "of", that is dropped before indexing because it tells the search nothing (Chapter 89).

**Storage tiers.** A fast, dearer hot tier for songs that are played often and a cheap, slower cold tier that charges per read for the rest (Chapter 50).

**Strategy pattern.** Putting the rule that will change behind an interface, so a new rule is a new class and its callers do not change (Chapter 31).

**Strangler approach.** A staged migration in which a layer in front of the old system routes each piece of work to old or new code, moving pieces one at a time until the old code can be switched off (Chapter 87).

**Stream processing.** Running continuously over an unbounded flow of events and updating results as they arrive (Chapter 10).

**Stress test.** A test that raises users or request rate past the design limit to see how the system fails and whether it recovers (Chapter 84).

**Stub.** A stand-in for a part that the code under test calls, returning fixed answers so an integration test can run before the real part exists (Chapter 84).

**Strong consistency.** Once a write is acknowledged, every later read sees it, as if there were one copy; also called linearisability (Chapter 7).

**Sweep.** A periodic scan that deletes every expired item, whether or not anyone asks for it (Chapter 35).

**Synchronous replication.** The leader acknowledges a write only when every follower confirms it; nothing acknowledged is lost, but one unreachable follower stops all writes (Chapter 19).

**System.** A set of parts that work together to do something no part does alone (Chapter F1).

**Tail amplification.** The effect by which a request that must wait for many servers is as slow as the slowest, so rare slow responses become common (Chapter 2).

**Tail percentile.** The latency that the slowest few requests see, read as the 99th or 99.9th percentile, not the median (Chapter 74).

**Tail-based sampling.** Buffering each trace until it completes and then deciding which to keep, so that every error and slow trace is kept (Chapter 8).

**Target.** A number that says how good a quality must be, with a measure that says how it will be checked (Chapter F2).

**Target leakage.** A feature that carries the answer because the fraud itself changed it, such as a complaint or a frozen account; it flatters offline results and fails in production (Chapter 68).

**Task graph.** A set of tasks in which each names the tasks it needs first; any task whose inputs are ready may run on a free worker, and the longest chain sets the shortest total time (Chapter 49).

**TCP.** The protocol that opens a connection and makes sure every byte arrives in order (Chapter F4).

**Technical debt.** A shortcut taken on purpose that makes a design cheaper today and dearer later (Chapter 85).

**Tenancy model.** The way a shared system keeps its tenants' data apart: shared tables, separate schemas or separate databases (Chapter 82).

**Tenant.** One customer of a shared system, such as one school, with its own users and data; tenants share the code and machines and never each other's data (Chapter 82).

**Tenant context.** The identity of the tenant for the request in hand, set once at the door and carried to every read, write, cache, job and export (Chapter 82).

**Terminal.** A window where you type commands and read the replies (Chapter F6).

**Test.** A short program that runs part of the code and checks the answer against a value known to be right (Chapter F9).

**Test layer.** One level at which a test runs: unit (one function), integration (parts together) or end to end (the whole system) (Chapter 84).

**Test plan.** A short document written before testing that names the scope, the risks covered, the tests and the exit rule (Chapter 84).

**Test report.** A short document written after testing that names the version tested, what passed and failed and what did not run (Chapter 84).

**Testable requirement.** A requirement with a verb and a number, so that a test can pass or fail it (Chapter F2).

**TF-IDF.** A word's weight in a story: how often it appears there times the logarithm of how rare it is across all stories (Chapter 59).

**Thread.** One stream of work inside a running program; threads share the program's memory (Chapter F3).

**Thread pool.** A fixed number of threads that serve that many requests at once and queue the rest, which bounds memory (Chapter 28).

**Threat register.** A table of actors, what each can do and the limit on each, kept up to date and reviewed when the design changes (Chapter 79).

**Throughput.** How many requests a system completes per second (Chapter 2).

**Thundering herd.** Many requests for the same missing or expired entry reaching the origin at once (Chapter 23).

**Tier.** One layer of a system with its own servers, such as the web, application or database tier (Chapter 28).

**Time-based ID.** An ID made of milliseconds since an epoch, a machine number and a sequence within the millisecond, so that a machine can make it alone (Chapter 46).

**Tit-for-tat.** A sharing rule in which a peer uploads first to the peers that upload to it (Chapter 28).

**TLS.** The protocol that scrambles bytes on the wire so only the two ends can read them, and proves who the server is (Chapter F4).

**Token bucket.** A limiter with a bucket of tokens that refills at a steady rate; each request takes one token, and a full bucket allows a burst (Chapter 5).

**Token rotation.** Returning a new refresh token with each refresh and retiring the old one, so that a retired token presented again shows that a copy exists and every token descended from it can be revoked (Chapter 43).

**Tombstone.** A deleted character kept as a marker, because later edits from other replicas may still refer to it (Chapter 60).

**Traceability.** The ability to follow each need to its requirement, design item and test, and back again (Chapter 78).

**Traceback.** The report of the calls that led to a fault, with the fault named on the last line; read it from the bottom up (Chapter F7).

**Training-serving skew.** Any difference between the feature values a model learned from and the values it is served, from different code, windows, defaults, time zones or stale reference data (Chapter 72).

**Transaction.** A group of changes that the database treats as one: all happen or none does (Chapters F5 and 4).

**Trending word.** A word that is common enough to matter and much commoner than its usual rate, such as more than twice its average over the last 24 hours (Chapter 54).

**Trie.** A tree with one letter per edge, in which every name that starts with a prefix sits below one node, so a prefix is found in one step per letter (Chapter 38).

**Trust boundary.** A line around the parts of a system that trust each other; whatever crosses it is untrusted until checked (Chapter 79).

**TTL.** Time to live: how long a cached entry may be used after it was fetched, which bounds how stale it can be (Chapter 14).

**Tumbling windows.** Fixed, non-overlapping windows, such as every 10 seconds (Chapter 10).

**Type.** The kind of a value, which decides what you may do with it (Chapter F7).

**Universal Scalability Law.** A formula for throughput as workers grow, with one term for contention and one for coherence; it predicts the peak (Chapter 1).

**Unknown outcome.** What a caller knows after a timeout: the work may have been done, may not, or may be half done, so it is neither failed nor done (Chapter 88).

**Usage metrics.** Four layers of numbers about a running system, from the outside in: traffic, errors, latency and business use (Chapter 64).

**USSD.** Unstructured Supplementary Service Data: a short text menu opened over the mobile network by dialling a code, with no app or data plan (Chapter 86).

**UTF-8.** The common way to turn text into bytes; plain English letters take one byte and accented letters two or more (Chapter F3).

**Utilisation.** The fraction of time a server is busy: throughput divided by capacity (Chapter 2).

**Value.** One piece of data, such as the number 2500 or the text "maize" (Chapter F7).

**Variable.** A name that points at a value, so that the value can be used again (Chapter F7).

**Vector search.** Turning each text into a list of numbers and returning the texts whose numbers are nearest to the query's (Chapter 89).

**Verdict.** The result a judge returns for a submission, such as Accepted, Wrong Answer, Time Limit Exceeded or Runtime Error (Chapter 58).

**Version vector.** One counter for each node, raised when that node accepts a write. Comparing two shows whether one version had seen the other or neither had (Chapter 3).

**Vertical scaling.** Adding capacity by moving to a bigger machine with more cores, memory and disk; simple, but limited by the biggest machine on sale and a single point of failure (Chapter 13).

**Virtual environment.** A private folder of tools for one project, so that its packages do not mix with another project's (Chapter F6).

**Virtual node.** One of many points on a hash ring given to a single server, so that its many small arcs average out and load is close to even (Chapter 15).

**Visibility timeout.** How long a received queue message stays hidden from other workers; if it is not deleted by then it becomes visible again (Chapter 26).

**Visible status.** A line the user can read at any moment that says what is happening and is true, including pending and cancelled states (Chapter 88).

**Volume test.** A test that raises the amount of stored data, with users held steady, to see what slows or breaks as data grows (Chapter 84).

**Walk-forward validation.** Repeating the train-then-test step at several dates, training on everything before each date and testing on the next week, to see stability over time (Chapter 69).

**Walkthrough.** A meeting in which the author presents a design step by step and four named roles look for gaps with the review card (Chapter 85).

**Warm instance.** An idle instance a platform keeps for a while after its last request, so the next request skips the cold start (Chapter 29).

**WebSocket.** A protocol that turns one HTTP connection into a two-way channel after an upgrade handshake (Chapter 24).

**WebSocket frame.** The unit of data on a WebSocket: a header of 2 to 14 bytes and a payload (Chapter 24).

**Wide-column store.** A database that keeps rows with many sparse columns, partitioned by key, built for very high write rates (Chapter 17).

**Wilson lower bound.** The lower end of a confidence interval for the share of helpful votes, so that an answer with few votes scores low until it has earned confidence (Chapter 53).

**Write-ahead log.** A log in which the database records each change and forces it to disk before changing its data pages, so it can replay committed changes after a crash (Chapter 4).

**Write-through.** A caching pattern in which writes go through the cache to the database, so the cache is updated with them (Chapter 14).

**XOR parity.** One extra block holding the bytewise XOR of the data blocks, which rebuilds any one lost block but not two (Chapter 20).


**XOR values.** Consecutive readings stored as the XOR of their bit patterns, keeping only the bits between the runs of zeros, so close values cost a few bits (Chapter 64).
