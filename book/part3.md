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
