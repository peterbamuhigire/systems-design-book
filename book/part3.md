# Part 3: Architectural patterns

Chapters 27 to 30 step back from single components to the shape of a whole system.

![In a site office an architect points a pencil at a table model. Three small buildings on the model are joined by orange paths. A site foreman in a hard hat, holding a rolled drawing, looks on from the other side.](../figures/illustrations/out/part3.svg)

**Opening picture.** Programs are like buildings on a site. The paths between them decide how the whole works, and they are cheap to move on a model.

*The problem.* Blocks alone do not tell you how many separate programs to build, where they run, or how they talk. That choice is costly to reverse.

*The ordering principle.* The chapters go from how the parts talk (27 and 28), to where the code runs (29), to how it is split (30). Read Chapter 27 after Chapter 26, since events ride on queues; Chapters 28 to 30 can follow your interest.

*The map.*

| Chapters | What they cover |
| --- | --- |
| 27 | Events: parts that react to facts |
| 28 | Client and server: parts that ask and answer |
| 29 | Serverless: code that runs only when called |
| 30 | Microservices: one system split into many |

*At the end of this part* you can set two shapes side by side, measure what each costs and choose one.

## Chapter 27: Event-driven architecture

*Needs: Chapter 4 (a log keeps changes in order and can be replayed), Chapter 6 (a repeated request must be safe) and Chapter 26 (a queue delivers at least once). You will meet: event, event log, read model, saga, compensating step, orchestration, choreography, replay, snapshot. Time: about 1.5 hours to read, 1 hour for the lab.*

![At a parcel office counter a tied parcel waits beside a clerk. The sender, with a receipt in hand, turns to look at a motorcycle-taxi stand. Its bench is empty, two helmets hang from the beam and there is no motorcycle.](../figures/illustrations/out/27.svg)

**Opening picture.** The sender has paid, but there is no rider to take the parcel. If none comes, the money must find its way back.

### 27.1 The problem: A parcel is paid for and no rider is free

A parcel-delivery service sends parcels across town on boda-bodas. Each order touches three services: the wallet service charges the sender, the dispatch service finds a free rider, and the rider app reports the delivery. Each service has its own database. There is no transaction that spans all three.

So what happens when the wallet is charged and no rider is free? Or a rider is assigned and the parcel cannot be delivered? The sender must get their money back and the rider must be freed, even if a message is lost or arrives twice. And when a report is wrong, someone must be able to work out what really happened. The question for this chapter: how do services that share no transaction still end every order in a state that balances?

### 27.2 Learning goals: Keep many services consistent with events and compensations

By the end of this chapter you will be able to:

- define events, event logs and read models, and say how they differ from requests and tables;
- write a saga with a compensating step for each step;
- compare orchestration and choreography;
- find the wrong total in a read model that applies events twice or out of order;
- rebuild a read model by replaying the log, with snapshots.

### 27.3 Core ideas: A log of facts and local steps replaces one shared transaction

**Event.** An event records a fact that happened: "PaymentCaptured for order 42, 7,000 shillings". It is named in the past tense and never changed. Services publish events; others react to them. The publisher does not wait for, or know, who listens.

**Event log.** The event log keeps every event, in order, append-only. It is the record of what happened.

**Read model.** A read model is a table that answers questions (a wallet's balance, a rider's status). It is derived from the log and can be rebuilt from it.

**Saga.** A saga splits a business action that spans services into local steps, each a transaction in its own service. If a later step fails, the saga runs the compensating steps for the earlier ones, in reverse order.

**Compensating step.** A compensating step undoes the effect of an earlier step: a refund undoes a charge, a release undoes an assignment. Compensation is not rollback: the charge happened and the refund is a new fact, both in the log.

**Orchestration.** An orchestrator (here, the delivery service) tells each service what to do next and records the saga's state; the flow lives in one place.

**Choreography.** With choreography each service reacts to the others' events and nothing coordinates. That couples services less and makes the flow harder to see.

*At least once, and out of order.* The event bus, the channel that carries events to the read models, may deliver one twice (Chapter 26). So read models must ignore events they have already applied, usually by event ID. Events about one order can also arrive out of order; a version number on each order lets a read model ignore stale ones.

**Replay.** Replaying the whole log rebuilds any read model, including one with a fixed bug or a new one.

**Snapshot.** A snapshot is a saved copy of a read model's state, so a restart replays only the events since the snapshot.

Figure 27.1 follows 1,000 orders through the three steps, with the undo steps running back underneath.

![Top row, left to right: the wallet service charges 7,000 shillings, the dispatch service assigns a rider and the rider delivers. Of 1,000 orders, 966 are charged; the other 34 fail to pay and need no undo. After that, 862 get a rider and 834 are delivered. Second row, right to left: the undo steps. In 104 orders no rider is found, so the charge is refunded. In 28 orders the delivery fails, so the rider is released and then the charge is refunded. Bottom: the log of one order whose delivery failed, seven events in order: order placed, payment captured, rider assigned, delivery failed, rider released, payment refunded, order cancelled.](../figures/part3/figure_27_1.svg)

**Figure 27.1.** Each failed step undoes the ones before it, and every step is an event in the log. The undo steps run from right to left, and the log at the bottom records them like any other step. Source: section 27.3.

*Takeaway.* Record facts as events and undo a failed step with a new compensating fact, because a saga cannot roll back, and make every read model safe to replay.

### 27.4 Worked example: 1,000 orders must leave 5,838,000 shillings in the wallet

Of 1,000 orders, 34 fail at payment and need nothing undone. 966 are charged. Of those, 104 find no rider and are refunded; 862 get a rider, 28 of those deliveries fail, and those riders are released and the senders refunded. 834 are delivered. So the wallet service should hold 834 × 7,000 = 5,838,000 shillings, and any read model that disagrees is wrong. Table 27.1 compares three ways to build the read models. A duplicate delivery there is an event the bus handed over twice, not a parcel. A rider's count goes up by 1 when a job is assigned and down by 1 when it is delivered or released, so every count should end at 0.

**Table 27.1.** Wallet total and wrong riders by read-model method

| Read model | Duplicate deliveries | Wallet total | Riders with a wrong count |
| --- | --- | --- | --- |
| Deduplicated by event ID | 34 | 5,838,000 | 0 |
| Not deduplicated | 34 | 5,866,000 (28,000 too much) | 10 |
| Rebuilt by replaying the log | 0 | 5,838,000 | 0 |

*Steps to check the table.*

1. Take the 34 payment failures away from 1,000 orders to leave 966 charged.
2. Take the 104 with no rider to leave 862 with a rider, and the 28 failed deliveries to leave 834.
3. Multiply 834 by 7,000 shillings to get 5,838,000.

*Try it with.* The platform takes 2,000 orders with the same shares failing at each step. How many are delivered, and what should the wallet hold?

### 27.5 Trade-offs: Loose coupling costs visibility, and compensations are business choices

- *Loose coupling against visibility.* Events let services change independently, but a flow spread across services is hard to follow; trace sagas end to end (Chapter 8).
- *Eventual consistency.* Read models lag the log; a user may see "assigning rider" for a moment after the rider is assigned. Choose this when a short delay in a screen costs less than coupling every service to one transaction.
- *Compensations are business decisions.* A refund may carry a fee; a parcel already picked up must be returned, not "un-picked".
- *The log grows.* Keep it as long as you may need to replay, and snapshot read models to bound restart time. Choose this when you must rebuild or audit a view; skip the log if no one will ever replay it.

### 27.6 Common mistakes: Four ways a saga leaves the books wrong

- *Applying events without deduplication.* Every redelivery changes the balance again. Fix: skip event IDs already applied.
- *Last-event-wins on reordered events.* An old event overwrites a newer state. Fix: keep a version per order and ignore older events.
- *Compensations that are not retried.* A refund that failed once is a sender who was never paid back. Fix: retry until it succeeds, keyed by the order.
- *Treating the read model as the truth.* It is a view; the log is the record. Fix: rebuild it by replay when in doubt.

### 27.7 The lab: Run the parcel saga, then break and rebuild its read models

*Goal.* Run 1,000 parcel orders through a three-step saga with compensations, and deliver the resulting events to two read models at least once. Then check the books with and without deduplication, and rebuild the read models by replaying the log.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch27_event_driven/parcel_saga_lab.py` in the companion repository. Every random choice uses a fixed seed.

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

*Steps.*

1. Run `python -m labs.ch27_event_driven.parcel_saga_lab`.
2. Record the event counts. Check that every refund has a cause and every failed delivery a rider release.
3. Compare the wallet total with 834 × 7,000. Is any rider's count wrong?
4. Turn deduplication off: `--no-dedupe`. What is wrong now, and what does the replay show?
5. Make the bus worse: `--duplicate-rate 0.05 --no-dedupe`, then the same rate with deduplication on.
6. Make riders scarce: `--rider-availability 0.6`. Do the books still balance?
7. On paper, write the compensating step for each of the three saga steps (charge, assign a rider, deliver). Which steps need one, and which event does each emit?

*Results to expect.* Table 27.2 gives the results (from the lab, seed 1 and its fixed seeds).

**Table 27.2.** Lab results: dedupe, duplicate rate and rider availability

| Run | Result |
| --- | --- |
| Default | 4,154 events; 34 payment failures, 104 no rider, 28 delivery failures; 132 refunds, 28 releases, 834 delivered; wallet 5,838,000, correct; 0 riders wrong |
| `--no-dedupe` | wallet 5,866,000, wrong by 28,000; 10 riders wrong; replay correct |
| `--duplicate-rate 0.05 --no-dedupe` | wrong by 245,000; 28 riders wrong (deduplicated: correct, 211 duplicates) |
| `--rider-availability 0.6` | 391 no rider, 402 refunds, 562 delivered |

In every run each refund has its cause in the log, and no sender is left paying for a parcel that did not arrive. The wrong totals are all in the read models, and a replay corrects them.

*When your result differs.* The bus and the riders use fixed seeds, so every count must match Table 27.2 exactly. If the event count differs, check that you did not change `--duplicate-rate` or `--rider-availability` in the default run, and that the file is unchanged.

*Limits of the lab.* The bus is a list in one process. Real brokers add network delay, partial failures between a step and its event, and consumers that crash mid-event, none of which the lab models.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can trace the 132 refunds to their causes.
- [ ] I can explain why replay is correct when the live read model was not.
- [ ] I can say which events need deduplication and which would be harmless twice.

### 27.8 Exercises: Recall the saga, price a failed order, extend the lab

The answers are under Chapter 27 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What is a saga, and what is a compensating step?
2. Compare orchestration and choreography.
3. What is the relationship between the event log and the read models?

*Apply*

4. Of 1,000 orders, 40 fail at payment, 60 find no rider and 50 fail at delivery. Each parcel costs 5,000 shillings. How much should the wallet hold, and how many refunds were made?

*Extend the lab*

5. Make each refund call fail 10% of the time. How many senders are refunded if the saga gives up after one try, and if it retries? Why is retrying safe?
6. Let the bus delay 2% of events by up to 10 places. How many orders show the wrong status with last-event-wins, and with a version check?
7. Snapshot the read models every 1,000 events. How many events does a restart replay, and is the state the same as a full replay?

*Diagnose*

8. A team says: "If the rider step fails, the saga rolls back the wallet charge like a database transaction, so the money was never taken." The customer's bank still shows the charge for two days. Find the error.

*Interview question*

9. "Design the order flow for a parcel-delivery service whose payments, dispatch and tracking are separate services. Nobody may pay for a delivery that did not happen, and support staff must be able to explain any order's history."

*Write your own*

10. Choose an action at your school, shop or clinic that passes through three or more people, such as booking a school trip. Write its steps and the compensating step for each. Then work out what the accounts must show after ten bookings, two of which fail partway.

### 27.9 Design record: A saga step record for the parcel flow

A saga is only as good as its undo steps, so this failure-mode table (template in Appendix A) sets each step, and each view built from the log, beside its failure and the response. The first row of Table 27.3 decides most: a single try pays back only 122 of 132 senders, so refunds are retried until they succeed. For your own system, replace the parcel steps with yours and begin with the step whose undo moves money.

**Table 27.3.** Saga step and read-model record for the parcel service

| Step or view | Failure and response | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Charge the wallet | Later step fails: refund, retried until it succeeds and keyed by order | 132 refunds in the lab; a single try refunds 122 of 132 (from `solutions/ch27_event_driven/extensions.py`) | Refunds carry a fee |
| Assign a rider | Delivery fails: release the rider | 28 releases for 28 failed deliveries (from the lab) | Riders can refuse a job |
| Wallet read model | Redelivery: skip event IDs already applied | Wallet 5,838,000; without it 5,866,000, wrong by 28,000 (from the lab) | Event IDs are not unique |
| Order status view | Reordering: ignore older versions per order | Wrong status for 14 orders with last-event-wins, 0 with versions (from the extensions) | Events cross regions |
| Restart | Replay from a snapshot every 1,000 events | 154 of 4,154 events replayed, same state (from the extensions) | The log grows fast |

### 27.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* A saga has no isolation: another request can read the state between two steps, so show such states honestly ("assigning rider") and keep money movements in one place. Give every saga an identifier, log every step with it, and alert on sagas stuck in one state too long. Put a retention period on the log and keep the snapshots with it.

*Last checked.* December 2026. The details of the cited book were checked, but the saga guidance was not read again; check broker and framework features against the version you run.

*Review checklist.*

- Does every step that has an effect have a compensating step?
- Are compensations retried, and idempotent by order ID?
- Does every read model skip events it has already applied?
- Is there a version per order, or whatever the events describe, to ignore stale ones?
- Can each read model be rebuilt by replay, and has that been tried?
- Are sagas stuck in one state found by an alert?
- Is the log kept as long as a replay may be needed?

*Failure stories.* Chris Richardson's account of the saga pattern points out that sagas lack the isolation of a database transaction, so concurrent requests can see or act on half-finished work. He recommends countermeasures such as semantic locks (marking a record as still in progress) and version checks. Source: Richardson, *Microservices Patterns*, Manning, 2018, the chapter on transactions with sagas, details checked in December 2026.

### 27.11 Summary: Events record facts, and compensations undo steps by adding new facts

- Events record facts; the log keeps them in order; read models are derived and can be rebuilt.
- A saga replaces a distributed transaction with local steps and compensations, run in reverse on failure.
- Delivery is at least once and sometimes out of order: deduplicate by event ID and version per entity.
- Replay fixes read models; snapshots keep replay short.

Further reading: Hector Garcia-Molina and Kenneth Salem, "Sagas", SIGMOD, 1987. Martin Kleppmann, *Designing Data-Intensive Applications*, O'Reilly, 2017, the chapters on derived data and stream processing.

## Chapter 28: Client-server architecture

*Needs: Chapter 2 (Little's Law links rate, wait and work in progress) and Chapter 16 (a load balancer spreads requests over servers). You will meet: tier, thread pool, event loop, peer to peer, tit-for-tat. Time: about 1.5 hours to read, 1 hour for the lab.*

![In a classroom with laptops on the desks, two pupils pass a heavy open box of books from one to the other. A third pupil holds out both hands for it next. Two more pupils work at laptops, and the teacher watches from the board.](../figures/illustrations/out/28.svg)

**Opening picture.** One teacher would take all morning to hand out the books. When pupils pass them along, everyone who has some helps the rest.

### 28.1 The problem: One small server must serve a class and send it 200 MB

A secondary school runs an e-library on one small server: students search the catalogue and open book pages during lessons. At the start of term the whole class also needs a 200 MB pack of textbooks on their laptops, and the school's Wi-Fi server can send only 20 megabits a second.

Two questions follow. How should the server handle many students at once when each page waits on storage, and how many students can it serve? And should the textbook pack come from the server at all, when 40 laptops sit in the same room, each able to pass on what it has? The question for this chapter: how many requests can one server hold at once, and when do peers beat a server at moving bytes?

### 28.2 Learning goals: Size a server and choose between a server and peers

By the end of this chapter you will be able to:

- define the client-server model and its tiers, and say where state lives on each side;
- compare server concurrency models: one thread, a pool, a thread per request, an event loop;
- compute a thread pool's size with Little's Law, and find the CPU-bound work that threads cannot speed up in Python;
- compute how long a file takes to reach N machines from a server and peer to peer;
- compare peer-to-peer distribution with its costs in control and security.

### 28.3 Core ideas: A server's capacity is shared, so bound it, and let peers move big files

**Client and server.** Clients ask; a server answers, holds the shared data and enforces the rules. The server's capacity is shared by every client, so it is what has to scale.

**Tier.** A tier is one layer of a system with its own servers. Most systems put several tiers behind the client (web, application, database).

*Concurrency models.* A server like this one spends most of each request waiting (on disk, a database, another service). With one thread it serves one request at a time. A thread per request has no bound, and so no protection.

**Thread pool.** A thread pool is a fixed number of threads that serve that many requests at once and queue the rest, which bounds memory.

**Event loop.** An event loop is one thread that switches between many waiting requests, using little memory per request.

*Sizing.* By Little's Law (Chapter 2), the requests in progress equal the arrival rate times the wait. To serve 300 requests a second that each wait 50 ms you need 300 × 0.05 = 15 requests in progress, so 15 threads. In symbols, L = R × W, where L is the requests in progress, R the arrival rate and W the wait. Waiting is what threads and event loops overlap; computing is not. In the standard build of CPython only one thread runs Python code at a time, so CPU-bound requests need processes, not threads. (A free-threaded build, offered since Python 3.13, removes that limit.)

**Peer to peer.** In a peer-to-peer system every machine is both client and server. From one server, sending a 200 MB file (1,600 megabits) to 40 laptops over a 20 megabit-a-second link takes 40 × 1,600 / 20 = 3,200 seconds. In symbols, the time is N × F / U, where N is the number of machines, F the file size in bits and U the server's upload rate. Peer to peer, there are three limits, and the time is at least the largest of them. The server must send every piece once, which takes F / U. Each peer must download the whole file at its rate d, which takes F / d. Together, the server and the peers must upload N copies, which takes N × F / (U + N × u), where u is each peer's upload rate. Every new peer adds capacity.

*The costs of peers.* Peers join and leave, may upload nothing, may lie, and cannot be made to delete what they have. Peer to peer moves bytes well; authority, search and access control usually stay on a server.

**Tit-for-tat.** Tit-for-tat is a rule in which a peer uploads first to the peers that upload to it, which rewards sharing and starves the ones that take without giving.

Figure 28.1 shows what crosses the server's link in each case.

![Left: one server with a 20 Mbit/s upload link sends the whole 200 MB pack to every laptop, so 40 copies cross the one link. Right: the same server on the same 20 Mbit/s link sends each laptop a different piece, and the laptops, each with 5 Mbit/s of upload, pass the pieces to one another. Two bars below compare the time until all 40 laptops have the pack: 53.3 minutes from the server and 4.9 minutes peer to peer.](../figures/part3/figure_28_1.svg)

**Figure 28.1.** From one server every copy crosses its link; peer to peer, laptops pass pieces on. The server's link is the same in both drawings; what changes is how many times each piece crosses it. Source: section 28.3.

*Takeaway.* A server's capacity is shared, so bound the work in progress with Little's Law, and let peers carry big files while the server keeps authority.

### 28.4 Worked example: A 200 MB pack takes 53 minutes from the server and 5 from peers

F = 200 MB = 1,600 megabits. Each laptop downloads at d = 20 megabits a second and uploads at u = 5. From the server: 40 × 1,600 / 20 = 3,200 s, 53.3 minutes. Peer to peer: F / U = 80 s, F / d = 80 s, and 40 × 1,600 / (20 + 40 × 5) = 291 s. The largest is 291 s, 4.8 minutes; the lab's simulation of 2 MB pieces takes 4.9. Table 28.1 shows the other half: how many requests a second each server model handles when each request waits. The last two models set no limit of their own, but the lab sends only 64 requests at a time, and 64 / 0.05 = 1,280.

**Table 28.1.** Requests per second by server model with a 50 ms wait

| Server model, each request waits 50 ms | Requests/s (build machine) | Little's Law limit |
| --- | --- | --- |
| One thread | 20 | 20 |
| Pool of 8 | 157 | 160 |
| Thread per request | 972 | 1,280 (64 clients) |
| Event loop | 991 | 1,280 (64 clients) |

*Steps to check the times.*

1. Convert the pack to megabits: 200 MB × 8 = 1,600.
2. Server alone: 40 × 1,600 / 20 = 3,200 s.
3. Peer to peer: take the largest of F / U, F / d and 40 × 1,600 / (20 + 40 × 5).

*Try it with.* The pack is 500 MB and the server's upload is still 20 Mbit/s for 40 laptops. How long does the server alone take, and how does that compare with the peer-to-peer lower bound at 5 Mbit/s a laptop?

### 28.5 Trade-offs: Bounds protect the server, and peers move bytes but not authority

- *Bound the server.* A pool or a connection limit queues extra work instead of letting it exhaust memory. Choose this when a burst of requests could otherwise use all the memory.
- *Event loops save memory*, but one slow computation blocks every request on that loop. Choose this when requests mostly wait on the network or a disk, not on the processor.
- *Thick or thin clients.* Logic in the client saves round trips and works offline, but every rule in the client must be checked again on the server.
- *Peer to peer for bulk bytes*, a server for identity, rules and the catalogue. Choose this when many clients want the same large file at once.

### 28.6 Common mistakes: Four ways a server is overloaded or underused

- *Unbounded threads.* A burst creates thousands of threads and the server falls over. Fix: use a pool or a connection limit.
- *Threads for CPU work in Python.* They wait for each other. Fix: use processes.
- *Blocking calls inside an event loop.* One slow call stops every request. Fix: move slow work to a pool.
- *Sending large files to every client from one server* when the clients could share them. Fix: seed once and let peers pass pieces on.

### 28.7 The lab: Load-test the e-library, then share the textbook pack

*Goal.* Load-test four server concurrency models with I/O-bound requests, and one with CPU-bound requests; then compute and simulate sending a 200 MB pack to 40 laptops from a server and peer to peer.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch28_client_server/elibrary_lab.py` in the companion repository. Part A starts real servers on 127.0.0.1 and sends real requests from 64 client threads: its figures vary by machine, so compare ratios, not exact numbers. Part B is a simulation with a fixed seed. Add `--skip-load-test` to run Part B alone.

A pool lets a fixed number of requests run and queues the rest:

```python
class Pool(socketserver.ThreadingMixIn, http.server.HTTPServer):
    """At most `size` requests handled at once; the rest wait in line. Each waiting
    request still has a thread here; a pool with fixed workers would not start one."""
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

*Steps.*

1. Run `python -m labs.ch28_client_server.elibrary_lab`.
2. In Part A, compare the four models on requests per second and median latency. Check one thread and the pool against Little's Law.
3. Compare the CPU-bound row with 1 / 0.02 = 50 requests a second. Why do 64 threads not help?
4. In Part B, compare the server alone with peer to peer.
5. Give the class 200 laptops: `--skip-load-test --peers 200`. How does each time change?
6. Slow every laptop's upload to 1 Mbit/s: `--skip-load-test --peer-mbps 1`. What limits peer to peer now?

*Results to expect.* Table 28.2 gives the results (Part A from the build machine, Part B from the lab, seed 1).

**Table 28.2.** Lab results: server models and textbook-pack distribution

| Run | Result |
| --- | --- |
| A (build machine; yours will differ) | one thread 20/s; pool of 8 157/s; thread per request 972/s; event loop 991/s; CPU-bound, thread per request 45/s |
| B: default | server 53.3 min; peer to peer best 4.8 min, simulated 4.9 min |
| B: `--peers 200` | server 266.7 min; peer to peer best 5.2, simulated 5.3 |
| B: `--peer-mbps 1` | server 53.3 min; peer to peer best 17.8, simulated 17.9 |

Concurrency multiplies a server's throughput only for the waiting part of each request.

*When your result differs.* Part A depends on the machine, so compare ratios and order, not exact requests per second: the pool should sit just under Little's Law, and the thread and event-loop models far above it. Part B has a fixed seed, so its times must match Table 28.2. If they differ, check `--peers` and `--peer-mbps`.

*Limits of the lab.* Part A runs client and server on one machine over the loopback address, so there is no network delay or packet loss. Its pool bounds the requests being worked on and not the number of threads, so it does not show the memory a fixed pool saves. Part B assumes peers stay until the end and always have the pieces others need; real swarms lose peers and pieces. It also assumes that the room's Wi-Fi can carry every upload at once, 20 + 40 × 5 = 220 megabits a second here.

*Check your work.*

- [ ] My Part B numbers match, and my Part A ratios have the same order.
- [ ] I can size a pool for 300 requests a second at 50 ms each.
- [ ] I can explain the CPU-bound row.
- [ ] I can work out the peer-to-peer bound by hand.

### 28.8 Exercises: Recall the models, size a pool, extend the lab

The answers are under Chapter 28 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. Describe four server concurrency models and when each fits.
2. Give the formulas for distribution time from a server and peer to peer.
3. What does peer-to-peer distribution make harder?

*Apply*

4. Each request waits 80 ms on storage. How many threads does a server need to serve 250 requests a second?

*Extend the lab*

5. Serve the CPU-bound requests with a process per request (`socketserver.ForkingMixIn`, Linux and macOS only). Compare with a thread per request.
6. Load-test pools of 8, 16 and 32 threads, and compare each with its Little's Law limit.
7. Make half the laptops upload nothing. How long does the pack take now?

*Diagnose*

8. A team says: "Our parser takes 20 ms of CPU per request, so we will serve it from 64 Python threads and expect about 3,200 requests a second." The lab shows about 50. Find the error.

*Interview question*

9. "Design the e-library for 200 schools, each with one small server and a slow link to the internet, where every class needs large content packs at the start of term."

*Write your own*

10. Watch one busy service point for 30 minutes, such as a clinic reception, a photocopier or a phone-charging stall. Count the arrivals and time a few customers. Use Little's Law to find how many people must be served at once, and compare that with the staff or machines there.

### 28.9 Design record: A server and distribution record for the e-library

Two choices are kept apart in this decision record (template in Appendix A): how the server handles requests, and who carries the textbook pack. In Table 28.3 the second is settled by 4.9 minutes against 53.3. The Part A figures are from the build machine and will differ on yours, so measure your own server. If you plan to use peers, count how many of your machines will really upload, because that number moves the time most.

**Table 28.3.** Server model and distribution record for the e-library

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Catalogue and search | A bounded pool or an event loop, sized from rate times wait | One thread 20 requests/s, pool of 8 157/s, event loop 991/s (from the lab, Part A) | Requests start to need CPU |
| Preview rendering | A separate process pool | Process per request 68/s against 43/s for threads on CPU-bound work (from `solutions/ch28_client_server/extensions.py`) | The machine has one core |
| Term-start textbook pack | Seed once from the server, then peers share pieces | 4.9 minutes simulated against 53.3 from the server alone (from the lab, Part B) | Laptops stop uploading |
| Peer upload | Assume every laptop uploads | If half upload nothing, 8.9 minutes (from the extensions) | Many laptops are on battery |
| Access and the catalogue | Kept on the server; a checksum on every piece | Not measured in the lab (assumption) | Content must be withdrawn |

### 28.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Real servers also limit connections, file handles and memory, so set a limit on each and return a clear "busy" answer instead of falling over. Put a reverse proxy in front for slow clients (Chapter 23). Peer-to-peer distribution needs a tracker or a list of peers, a way to check every piece, and a plan for peers that leave halfway.

*Review checklist.*

- Is the number of requests in progress bounded?
- Was the pool sized from rate times wait, with headroom?
- Does CPU-bound work run in processes, not threads?
- Does anything block inside the event loop?
- Does every rule in a thick client get checked again on the server?
- If peers share files, is every piece checked against a hash from the server?
- Does the server still decide who may read what?

*Failure stories.* Dan Kegel's essay on the C10K problem describes the move from a thread or process per connection to event-driven servers, because thousands of threads exhaust memory and scheduling time. Source: Kegel, "The C10K problem", kegel.com, first published 1999 and revised afterwards, details checked in December 2026. Bram Cohen's paper on BitTorrent describes tit-for-tat as the answer to peers that download without uploading (Cohen, "Incentives Build Robustness in BitTorrent", 2003, details checked in December 2026).

### 28.11 Summary: The server is shared by every client, so bound it and let peers carry bulk bytes

- The server is shared by every client: bound its concurrency, and size it with Little's Law.
- Threads and event loops overlap waiting, not computing; use processes for CPU-bound work in Python.
- From a server, distribution time grows with N; peer to peer, each peer adds capacity.
- Keep authority on the server; use peers to move bytes.

Further reading: James Kurose and Keith Ross, *Computer Networking: A Top-Down Approach*, eighth edition, Pearson, 2021, the section on peer-to-peer file distribution. Dan Kegel, "The C10K problem", kegel.com, first published 1999 and revised for years after, on server concurrency models.

## Chapter 29: Serverless architecture

*Needs: Chapter 2 (a percentile shows what the slowest requests wait) and Chapter 13 (scaling out adds machines as load grows). You will meet: function as a service, cold start, warm instance, provisioned instance. Time: about 1.5 hours to read, 1 hour for the lab.*

![At night a man sits at a table by a lamp and holds a keypad phone. Through his open window, across the dark town, an office block stands with every window dark except one, which has just lit up.](../figures/illustrations/out/29.svg)

**Opening picture.** At night nobody keeps the office lit. The first caller waits while someone wakes and finds the light: the price of an empty office.

### 29.1 The problem: A member dialling at 3 a.m. waits almost a second

A savings and loans cooperative lets members check balances and request loans by dialling an Unstructured Supplementary Service Data (USSD) code. The menu service is small, but its traffic is uneven: almost nothing at night, a morning rush, an evening rush, and sudden bursts when a short message service (SMS) promotion tells every member to dial in at noon. Two always-on servers sit idle most of the day.

A serverless platform runs the code only when a request comes, and bills per request. That looks ideal, until a member dialling at 3 a.m. waits almost a second for the platform to start an instance. The question: when is paying per request the better deal, and who pays the cold-start wait?

### 29.2 Learning goals: Judge when on-demand code beats servers, and what it costs in waits

By the end of this chapter you will be able to:

- define how a function-as-a-service platform runs, scales and bills code;
- find what makes cold starts more or less frequent;
- simulate a day of traffic and measure cold starts by hour;
- compare a serverless bill with always-on servers and find the break-even;
- compare mitigations: keeping instances warm, provisioned instances and shorter start-up.

### 29.3 Core ideas: The platform starts code on demand, so quiet hours and bursts pay in waiting

**Function as a service.** In a function-as-a-service platform you give the platform a function; it runs it in instances it creates and destroys as requests come and go, often one request per instance at a time. You do not manage servers, and you pay per request and per second of running time, not for idle time.

**Cold start.** A cold start is the wait of a request that finds no idle instance while the platform starts one: it loads the runtime and your code and runs your start-up (opening connections, reading configuration). That can take from a fraction of a second to several seconds.

**Warm instance.** A warm instance is an idle instance the platform keeps for a while after its last request (10 minutes in the lab), so the next request skips the cold start. Idle instances are reclaimed after that time.

*When cold starts happen.* When traffic is so sparse that instances are reclaimed between requests (nights), and when traffic rises faster than warm instances free up (bursts). Steady traffic keeps instances warm.

*The bill.* Serverless cost grows in proportion to traffic: at the lab's prices, 667,351 requests cost $0.29, so ten times the traffic costs about $2.93. Always-on servers cost the same whether busy or idle, and come in whole machines, with at least two for redundancy. At low and spiky traffic serverless is cheaper; past some steady rate, servers are.

**Provisioned instance.** A provisioned instance is an instance you pay to keep warm at all times, which removes cold starts for that many requests at once and brings back the cost of idle capacity.

*Limits.* Execution time limits, no reliable local state between requests, concurrency limits, and harder local testing. Session state (a USSD session spans several requests) must live in an external store.

Figure 29.1 times a warm request against a cold one, then marks the night's 18 requests.

![Two time bars on one scale. When a warm instance is idle, a request is answered in 60 ms. When none is idle, the platform first starts an instance for 800 ms and then answers, 860 ms in all. Below, a line from 00:00 to 05:00 marks the night's 18 requests; 7 of them, drawn as orange squares, had no request in the 10 minutes before them and were cold. The other 11, drawn as blue circles, found the instance still warm. Over the whole day 57 of 667,351 requests were cold.](../figures/part3/figure_29_1.svg)

**Figure 29.1.** A request waits for a cold start only when no warm instance is idle. Most requests at night still find a warm instance, and a gap of more than 10 minutes is what makes one cold. Source: section 29.3.

*Takeaway.* Serverless wins when traffic is low or spiky, and cold starts fall on the quiet hours and the bursts, so keep session state outside the function.

### 29.4 Worked example: A whole day has 57 cold starts, and 7 of them fall at night

The lab's day has 667,351 requests and only 57 cold starts, 0.009%, so the p99 is still 60 ms. But at night there are 18 requests, and 7 of them (39%) wait 860 ms instead of 60.

At the lab's prices (assumptions, not a provider's list), the day costs $0.29 serverless against $2.40 for two always-on servers. Serverless is charged at $0.20 per million requests plus $0.000004 for each second an instance runs. A server costs $0.05 an hour, or $1.20 a day, and answers 150 requests a second. The lab rents enough servers for the busiest hour (25 requests a second today) plus one spare, and never fewer than two. The serverless bill grows with traffic and the servers' bill in steps of one machine, as Table 29.1 shows.

**Table 29.1.** Daily cost of serverless against always-on servers as traffic grows

| Traffic | Serverless, $/day | Always-on servers | Servers, $/day |
| --- | --- | --- | --- |
| x1 | 0.29 | 2 | 2.40 |
| x10 | 2.93 | 3 | 3.60 |
| x30 | 8.79 | 6 | 7.20 |
| x100 | 29.31 | 18 | 21.60 |

Serverless first costs more at 16.5 times today's traffic. After that the servers are dearer again for two short stretches: from about 18.0 to 20.5 times, when a fifth server is added, and from about 24.0 to 24.6 times, when a sixth is. From there to 30 times, serverless costs more.

*Steps to check the bill.*

1. Count the night requests that were cold: 7 of 18 is 39%.
2. Price the day both ways: $0.29 serverless, 2 servers at $1.20 each is $2.40.
3. Scale the traffic and find where the serverless line crosses the servers' steps.

*Try it with.* At x30 traffic the lab gives $8.79 serverless and six servers at $7.20. Which is cheaper, by how much a day, and what does one more always-on server add to the servers' bill?

*A bill for twelve months.* Price a pay-per-request bill like any cost sheet (Chapter F10): count the units, multiply by the price per unit, and date every price. Then separate what flows from what is stored. Requests, running time and bytes sent are paid for once. Stored data is paid for again every month until someone deletes it.

Take the menu at 20,000,000 requests a month, about 30 of the lab's days. Each request runs for 60 ms, sends a 2 KB reply and leaves a 3 KB log record, so the logs grow by 60 GB a month. These example prices are made up for the exercise and are not quotes: UGX 100 a month for each GB held at the month's end, 750 per million requests, 15 per 1,000 seconds of running time and 350 per GB sent. Table 29.2 shows the bill.

**Table 29.2.** Twelve months of the USSD menu at example prices, in whole UGX

| Line | Kind | Month 1 | Month 12 | Twelve months | With logs kept 3 months |
| --- | --- | --- | --- | --- | --- |
| Log storage | stored | 6,000 | 72,000 | 468,000 | 198,000 |
| Requests | flows | 15,000 | 15,000 | 180,000 | 180,000 |
| Running time | flows | 18,000 | 18,000 | 216,000 | 216,000 |
| Bytes sent | flows | 14,000 | 14,000 | 168,000 | 168,000 |
| Total | | 53,000 | 119,000 | 1,032,000 | 762,000 |

Storage is the smallest line in month 1 and the largest over the year, because month 12 pays for twelve months of logs: 12 × 60 × 100 = 72,000. Deleting logs older than three months stops the growth and saves UGX 270,000. First check how long the cooperative must keep its records.

### 29.5 Trade-offs: Paying per use buys cheap quiet hours and sells off the first request

- *Pay per use against pay for capacity.* Servers win for high, steady traffic. Choose serverless when traffic is low, spiky or hard to forecast.
- *Cold starts against cost.* Keeping instances always warm (provisioned) removes cold starts and brings back the cost of idle capacity. Choose this when a slow first request costs users more than the idle capacity costs you.
- *Start-up time is yours to shrink.* Small packages, lazy initialisation and reused connections shorten every cold start.
- *Lock-in.* Function code is portable; triggers, permissions and the surrounding services often are not.

### 29.6 Common mistakes: Four ways serverless disappoints

- *Judging cold starts by the p99 of the whole day.* Fix: look at the quiet hours and the bursts, where they concentrate.
- *Heavy start-up code.* Every cold start pays for it. Fix: shrink the package and open connections lazily.
- *Keeping session state in the instance.* The next request may land in another instance. Fix: keep session state in an external store.
- *Moving to serverless without a bill forecast.* At high steady traffic it costs more. Fix: compute the break-even first.

### 29.7 The lab: Run a day of USSD traffic on a serverless platform

*Goal.* Simulate a day of USSD menu requests on a platform that starts instances on demand and reclaims idle ones. Measure cold starts by hour, add a noon burst, and compare the day's bill with always-on servers as traffic grows.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch29_serverless/ussd_serverless_lab.py` in the companion repository. Traffic follows an hourly profile with random arrivals and a fixed seed. Prices are lab assumptions of a realistic order, not any provider's price list.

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

*Steps.*

1. Run `python -m labs.ch29_serverless.ussd_serverless_lab`.
2. Record the day's cold starts and the p50 and p99. Why is the p99 still 60 ms?
3. Compare the hour after noon with the night. Who suffers cold starts?
4. Add the promotion: `--burst 200`. Where do the extra cold starts come from?
5. Reclaim idle instances after 1 minute: `--keep-warm-min 1`.
6. In Part B, find where serverless stops being cheaper.
7. Make start-up slow: `--cold-ms 3000`. What changes, and what does not?
8. Price twelve months: `--bill`, then `--bill --keep-months 3`. Which line is the largest each time?

*Results to expect.* Table 29.3 gives the results (from the lab, seed 1). Step 8 prints the figures in Table 29.2.

**Table 29.3.** Lab results: cold starts and cost for a day of USSD traffic

| Run | Result |
| --- | --- |
| Default | 667,351 requests; 57 cold starts (0.009%); p50 and p99 60 ms; 12:00 to 13:00: 3 cold; night: 18 requests, 39% cold |
| `--burst 200` | 181 cold starts, 127 of them between 12:00 and 13:00 |
| `--keep-warm-min 1` | 563 cold starts; 25 at noon; every night request cold |
| Part B | $0.29 against $2.40 today; serverless first dearer at 16.5 times today's traffic |
| `--cold-ms 3000` | 58 cold starts, each now 3 seconds |

The cost of both options is drawn in Figure 29.2. The horizontal axis is traffic as a multiple of today's, from 1 to 30 times, and the vertical axis is cost in dollars a day.

![A line chart of dollars a day, from 0 to 9, against traffic as a multiple of today's, from 1 to 30 times. The serverless line is straight and rises from $0.29 at today's traffic to $8.79 at 30 times. The always-on servers' line is a staircase: $2.40 for 2 servers today, $3.60 for 3 at 10 times and $7.20 for 6 at 30 times. The serverless line first passes above the staircase at 16.5 times today's traffic. A fifth and a sixth server each lift the staircase back above it for a short stretch, and from 25 to 30 times serverless costs more.](../figures/part3/figure_29_2.svg)

**Figure 29.2.** The serverless line first crosses the servers' step line at about 16.5 times today's traffic. The servers' line rises in steps because servers are bought whole, so the two lines cross more than once. Source: section 29.7.

Serverless is about eight times cheaper for this service today, and stays cheaper until traffic reaches about 16.5 times today's.

*When your result differs.* The seed and the hourly profile are fixed, so the counts must match Table 29.3 exactly. If the cold starts differ, check that `--burst`, `--keep-warm-min` and `--cold-ms` are at their defaults.

*Limits of the lab.* The platform is a simple model with made-up prices. Real providers reclaim instances by their own rules, charge for memory and duration in their own units, and change both over time. Use the lab to learn the shape of the cost and not to forecast a bill.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can explain why the day's p99 hides the cold starts.
- [ ] I can say why a burst causes cold starts even in the busiest hour.
- [ ] I can compute the cost of one more always-on server per day.

### 29.8 Exercises: Recall the platform, average a night, extend the lab

The answers are under Chapter 29 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What is a cold start, and when does it happen?
2. How does a serverless bill differ from a server bill?
3. Name three limits of serverless platforms.

*Apply*

4. In one night hour, 6 requests arrive: 3 are cold starts at 860 ms and 3 are warm at 60 ms. What is the mean latency, and what would a reader who quotes the warm 60 ms miss?

*Extend the lab*

5. Keep 5 and then 20 instances always warm (provisioned). How many cold starts does the noon burst cause now?
6. With the noon burst, compare cold starts of 200 ms, 800 ms and 3,000 ms. Why do slower start-ups cause more cold starts?
7. Compare the cost per 1,000 requests of serverless and two always-on servers at today's traffic.

*Diagnose*

8. A team prices one day of USSD traffic: serverless $0.29, two always-on servers $2.40. They conclude that serverless is cheaper and will stay so when the traffic grows 30 times. Find the error.

*Interview question*

9. "A cooperative's USSD menu has little traffic at night, rushes in the morning and evening, and bursts when promotions go out. Choose between serverless and always-on servers, and say how you would keep the menu responsive."

*Write your own*

10. Think of something your home, farm or business could either pay for per use or own, such as a maize sheller or a printer. Write both monthly costs, find the number of uses at which owning becomes cheaper, and decide which suits an ordinary month.

*Price a year*

11. A clinic's app stores 40 GB of new scans each month, deletes none, and sends 100 GB a month to doctors' phones. At the example prices of Table 29.2, what do storage and sending each cost over twelve months? In which month does storage first cost more than sending, and which line would you cut first?

### 29.9 Design record: A hosting decision record for the USSD menu

Where should the menu run? The number that could overturn the answer in Table 29.4 is the break-even, 16.5 times today's traffic, so this decision record (template in Appendix A) puts it in the last column of the first row. The prices are the lab's assumptions, not a provider's list. For your own service, use your provider's prices with the date you read them, and work out the break-even again.

**Table 29.4.** Hosting decision record for the USSD menu service

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Hosting | Serverless for now | $0.29 a day against $2.40 for two servers (from the lab, Part B; prices are assumptions) | Traffic passes 16.5 times today's |
| Idle time before reclaim | Keep the platform default | 57 cold starts a day; with 1 minute, 563 (from the lab) | Night users complain |
| Noon promotions | Provision 5 instances before a promotion | On a day with a noon burst, cold starts fall from 181 to 125; 20 instances give 12 (from `solutions/ch29_serverless/extensions.py`) | The idle cost of provisioned instances grows |
| Start-up time | Keep it near 200 ms | Cold starts at noon: 31 at 200 ms, 127 at 800 ms, 397 at 3,000 ms (from the extensions) | The code gains heavy start-up work |
| Session state | An external store, not the instance | Not measured in the lab (assumption) | A session spans many requests |
| Log records | Delete after three months, if the record-keeping rules allow | UGX 762,000 a year against 1,032,000 (from the lab, `--bill`; example prices) | An auditor needs older logs |

### 29.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Providers set their own limits on running time, memory, package size and concurrent instances, and change them; read the current figures from the provider's documentation before you design. Measure cold starts from real logs, by hour, since a cold start's cost depends on the runtime and the start-up code. Also budget for the services around the functions (gateways, queues, logs), which can cost more than the functions.

*Review checklist.*

- Is the p99 measured by hour, not only for the whole day?
- Does the start-up code open connections lazily and load only what it needs?
- Is session state held outside the instance?
- Is there a forecast of the bill at ten times today's traffic?
- Do you know the provider's time, memory and concurrency limits?
- Is the break-even point against always-on servers written down?
- Is a plan in place for promotions and other known bursts?

*Failure stories.* The Berkeley view of serverless computing lists cold starts, limits on running time and state, and the cost of steady heavy work as the main drawbacks of the model. Source: Jonas and others, "Cloud Programming Simplified: A Berkeley View on Serverless Computing", UC Berkeley technical report, 2019. Shahrad and others studied the invocation patterns of a large provider and found that many functions are called rarely, which is why cold-start policy matters. Source: "Serverless in the Wild", USENIX ATC, 2020. The details of both were checked in December 2026 (the works were not read again).

*Further reading.* The provider documentation for the platform you use, on execution limits and provisioned concurrency.

### 29.11 Summary: Cold starts fall on quiet hours and bursts, and the bill has a break-even

- Serverless runs code on demand, scales by starting instances, and bills per use.
- Cold starts fall on sparse traffic and on bursts; the day's p99 hides them.
- Provisioned instances and short start-up reduce cold starts; both have costs.
- Serverless is cheaper for low, spiky traffic; always-on servers win past a steady rate you can compute.

Further reading: Eric Jonas et al., "Cloud Programming Simplified: A Berkeley View on Serverless Computing", UC Berkeley technical report, 2019. Mohammad Shahrad et al., "Serverless in the Wild: Characterizing and Optimizing the Serverless Workload at a Large Cloud Provider", USENIX ATC, 2020.

## Chapter 30: Microservices architecture

*Needs: Chapter 8 (a trace follows one request across services), Chapter 11 (a circuit breaker stops calls to a failing service), Chapter 16 (a load balancer spreads requests over instances) and Chapter 25 (a bulkhead limits what one dependency can use). You will meet: microservice, service registry, service discovery, fallback, failure isolation. Time: about 1.5 hours to read, 1 hour for the lab.*

![A farmer stands in a maize field and holds up a phone. Below the field a winding path runs away to the hills, past twelve small huts. Beside each hut one messenger in an orange shirt walks with an envelope.](../figures/illustrations/out/30.svg)

**Opening picture.** One question now passes through a dozen hands. Each messenger must find the next, and if one is missing, no answer comes back.

### 30.1 The problem: A farmer's question now crosses a dozen services

A farm-advisory platform answers farmers' questions by short message service (SMS) and app: when to plant, what the weather will do, which pest is eating the maize, what beans fetch at the nearest market. It began as one application. Now four teams want to release their parts on their own schedules, and the weather part needs ten times the machines of the rest during the planting season.

Splitting it into services solves that, and creates two new problems. Services must find each other while instances start, stop and crash. And a farmer's request now passes through several services, so it fails if any of them fails. The question: how do services find each other as instances come and go, and how does a request survive when one of them is down?

### 30.2 Learning goals: Split a system, find instances, and keep one failure from spreading

By the end of this chapter you will be able to:

- decide when splitting a system into services pays, and name what it costs;
- define service discovery with a registry, heartbeats and TTLs, and compare client-side and server-side discovery;
- measure how long callers keep calling a dead instance, and shorten it;
- compute the availability of a request that needs several services;
- write the timeouts, fast retries on another instance, bulkheads and fallbacks that isolate a failure.

### 30.3 Core ideas: Services trade function calls for network calls that can fail

**Microservice.** A microservice is a small service that one team deploys on its own, scales separately and gives its own data store. Others reach that data only through its API or its events (Chapter 27). The price is every function call that became a network call: slower, and able to fail.

**Service registry.** A service registry is a table of the healthy instances of each service. Each instance registers with it and sends heartbeats (Chapter 24); the registry drops an instance that has been silent longer than its TTL (Chapter 14).

**Service discovery.** Service discovery is how a caller finds the instances of a service, since their addresses cannot be written into configuration. Callers look up the healthy instances in the registry (client-side discovery) or call a load balancer that does (server-side discovery, Chapter 16).

*Staleness.* After a crash, callers keep calling the dead instance until the registry drops it (up to the TTL) and they refresh their cached list. A short TTL detects crashes fast but drops healthy instances whose heartbeats were merely late; two or three heartbeat intervals is the usual compromise. Retrying a fast failure on another instance covers the gap.

*Availability multiplies.* A request that needs three services, each up 99.5% of the time and failing independently, succeeds 0.995 × 0.995 × 0.995 = 98.51% of the time. In symbols, the success rate is a^k, where a is each service's availability and k is the number of services the request needs. Eight services at 99.5% give 96.07%. Keep only what is essential on the synchronous path; make the rest optional, or move it to a queue.

*Latency adds hop by hop.* Each call in a chain adds its network round trip and its work. Say a farmer's advice request passes through five services, each costing 15 ms of network and 25 ms of work: 5 × (15 + 25) = 200 ms behind the gateway. A phone on 3G adds a round trip of about 400 ms (assumption) for each call it makes. A *chatty* app that calls the five services itself pays 5 × (400 + 25) = 2,125 ms. A *bulk* call to one coarse endpoint pays 400 + 200 = 600 ms. So start with coarse services and one coarse call from the phone, and split or merge when the measured chain gets long.

**Fallback.** A fallback is a reduced answer a caller gives when an optional service fails, such as cached prices or no price at all, so the request still succeeds.

**Failure isolation.** Failure isolation is the set of measures that keep one service's trouble from spreading: timeouts on every call, circuit breakers (Chapter 11), bulkheads (Chapter 25) and fallbacks.

Figure 30.1 times one crash, from the last heartbeat to the last failed call.

![A timeline in seconds after weather-2, one of four instances, crashes at 0. Its last heartbeat came 3.6 seconds before the crash. The registry goes on listing it for the TTL of 15 seconds after that heartbeat, until 11.4 seconds. The callers copied the registry's list just as the crash happened and keep that copy for 30 seconds. Calls therefore go to the dead instance until 30 seconds, when the callers copy a new list without it. In the lab 151 of 3,600 calls in the whole run fail, all of them in those 30 seconds, which hold about 600 calls; when callers retry on the next instance, 0 fail.](../figures/part3/figure_30_1.svg)

**Figure 30.1.** A dead instance keeps getting calls until the registry notices and callers refresh. Two delays overlap here: the registry drops the dead copy after 11.4 seconds, but the callers keep their old list for 30, so the longer delay decides. Source: section 30.3.

In the lab each instance sends a heartbeat every 5 seconds. With other timing the two delays can add up; step 2 of the lab asks when.

*Takeaway.* Every service on the synchronous path multiplies the failure odds, so keep that path short, time out every call and give optional services a fallback.

### 30.4 Worked example: Six services at 99.5% each answer only 97.04% of requests

The advice request needs farmer profile, weather and soil data (required), and market prices, a pest photo and an extension officer's notes (optional). Each is up 99.5% of the time. Table 30.1 shows how the success rate falls as the request needs more services.

**Table 30.1.** Request success rate as the number of required services grows

| Request needs | Succeeds |
| --- | --- |
| 1 service | 99.50% |
| 3 required | 0.995³ = 98.51% |
| 3 required + 3 optional, all needed | 0.995⁶ = 97.04% |
| 3 required + 3 optional with fallbacks | 98.51% |
| 8 required | 0.995⁸ = 96.07% |

*Steps to check the chain.*

1. Success of one service: 0.995.
2. Success of a chain: multiply the availabilities, so three give 0.995³ = 98.51%.
3. With fallbacks, only the required services count.

*Try it with.* A request needs four required services, each up 99.9% of the time. What share of requests succeeds, and how many failed requests is that in 100,000?

Fallbacks for the optional parts recover the 1.5 points that the extra services cost.

### 30.5 Trade-offs: Independence costs network calls, and fast detection costs false alarms

- *Start with a few services.* Split where teams or load force it; every split adds network calls, deployments and dashboards. Choose this when one team or one deployment is still enough; split when teams block each other or one part needs to scale alone.
- *Detection speed against false alarms.* A short TTL finds crashes fast and drops healthy instances on a lost heartbeat. Choose a short TTL when failed calls cost more than flapping; choose a longer TTL when the network is unreliable.
- *Synchronous against asynchronous.* Calls give answers now and couple availability; events and queues decouple it and give answers later.
- *Shared libraries against duplication.* A shared client library spreads good practice (timeouts, retries) and couples releases.

### 30.6 Common mistakes: Four ways services keep the costs and lose the benefits

- *A distributed monolith.* Services that must be deployed together, or that share one database, keep the costs and lose the benefits. Fix: split along what changes and scales independently.
- *Long chains of synchronous calls.* Availability multiplies down the chain. Fix: keep the synchronous path short.
- *Calls without timeouts.* One slow service holds every caller's threads (Chapter 25). Fix: set a timeout on every call.
- *A TTL of one heartbeat.* Healthy instances flap in and out of the registry. Fix: use two or three heartbeat intervals.

### 30.7 The lab: Crash an instance and chain the services

*Goal.* Simulate a registry with heartbeats and callers with cached lists, crash one of four weather instances, and count the calls that go to it. Then compute how often an advice request succeeds as it depends on more services, with and without fallbacks.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch30_microservices/advisory_registry_lab.py` in the companion repository. Part A is a step-by-step simulation with a fixed seed; Part B is exact arithmetic.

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

*Steps.*

1. Run `python -m labs.ch30_microservices.advisory_registry_lab`.
2. In Part A, record the failed calls and how long failures lasted. Which delay sets it here, and when would the other one add to it?
3. Retry failed calls on the next instance: `--retry`.
4. Shorten both delays: `--ttl 6 --cache 5`.
5. In Part B, compare the chains, and the effect of fallbacks.

*Results to expect.* Table 30.2 gives the results (from the lab, seed 1).

**Table 30.2.** Lab results: discovery, a crash and a chain of services

| Run | Result |
| --- | --- |
| Default (TTL 15 s, cache 30 s) | 3,600 calls; 151 to the dead instance; 151 failed, over 30.0 s |
| `--retry` | 0 failed (201 reached the dead instance first) |
| `--ttl 6 --cache 5` | 27 failed, over 5.2 s |
| Part B | 99.50%; 98.51%; 97.04%, or 98.51% with fallbacks; 96.07% |

A crash costs every call made between the crash and the moment callers learn of it, unless they retry elsewhere.

*When your result differs.* Part A uses a fixed seed and Part B is exact arithmetic, so every number must match Table 30.2. If the failures differ, check that `--ttl`, `--cache` and `--retry` are at their defaults for the default run.

*Limits of the lab.* Part A runs on a simulated clock with no real network, so it has no packet loss, slow replies or registry failure. Part B assumes each service fails independently, which shared databases and shared networks break in real systems.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can explain why the failures last 30 seconds here, and when the TTL adds to the cache.
- [ ] I can compute a chain's availability by hand.
- [ ] I can say which of the advice request's services could be optional.

### 30.8 Exercises: Recall the pieces, compute a chain, extend the lab

The answers are under Chapter 30 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. How does a registry with heartbeats and a TTL work?
2. What isolates one service's failure from the others?
3. What do microservices cost that a single application does not?

*Apply*

4. A request needs five services, each up 99.9% of the time and failing independently. What share of requests succeeds?
5. The advice app calls four services itself, one after another, each costing a 3G round trip of 400 ms plus 30 ms of work. A coarse endpoint instead does the same four calls behind the gateway at 15 ms of network plus 30 ms of work each. Compare the two totals.

*Extend the lab*

6. Try TTL 15 s with a 5 s cache, and TTL 6 s with no cache. How many calls fail, and for how long?
7. Eight required services: compare each being up 99.5% and 99.9%.
8. Lose 5% of heartbeats. How often does a TTL of 6, 11 and 16 seconds wrongly drop a healthy instance in an hour, and how many calls does a real crash cost with each?

*Diagnose*

9. A team sets the registry TTL equal to one heartbeat interval so that a crashed instance is dropped quickly. After launch, healthy instances keep vanishing from the list. Find the error.

*Interview question*

10. "An agricultural advisory platform has grown from one application to a dozen teams. Decide which parts become services, how they find each other, and how a farmer's question still gets an answer when one of them is down."

*Write your own*

11. List the three or more people, machines or suppliers that one daily job depends on, such as cooking school lunch. Estimate how many days in 100 each is available and multiply to get the job's success rate. Then add one fallback and work out the new rate.

### 30.9 Design record: A discovery and dependency record for the advice service

For the advice service the main risk is another service being down, so its choices go in a failure-mode table (template in Appendix A). The row to argue over in Table 30.3 is which services are required: three give 98.51%, and eight would give 96.07%. List every service that your own request calls, mark each one required or optional, and write the reduced answer that stands in for each optional one.

**Table 30.3.** Discovery and dependency record for the advice request

| Failure or choice | Response | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| A weather instance crashes | Callers retry a fast failure on the next instance | 0 failed calls with retries against 151 without (from the lab, default TTL and cache) | Retries add too much load |
| Detection delay | TTL of just over two heartbeat intervals (11 s), cache of 5 s | A crash fails 52 calls (from the extensions), against 151 with a 15 s TTL and a 30 s cache (from the lab) | Healthy instances flap |
| Lost heartbeats | Do not use a TTL of one interval | With 5% lost, a 6 s TTL wrongly drops a healthy instance 129 times an hour, 11 s 7 times (from `solutions/ch30_microservices/extensions.py`) | The network gets worse |
| Required services | Profile, weather and soil only | 98.51% success with three; 96.07% with eight (from the lab, Part B) | A fourth service becomes essential |
| Optional services | Market prices, pest photo, officer notes behind fallbacks | 98.51% with fallbacks against 97.04% without (from the lab, Part B) | A fallback hides stale data too long |

### 30.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Put a timeout on every call and make it shorter than the caller's own deadline. Pass one request identifier through every service so a trace can follow it (Chapter 8). Version every API so teams can release on their own. Watch each dependency's error rate and latency, not only the service's own. Expect the registry itself to fail, and let callers keep using their last known list when it does.

*Last checked.* December 2026. The details of the Eureka documentation were checked, but its text was not compared line by line; check the registry version you run.

*Review checklist.*

- Does each service own its data, with no shared database?
- Can each service be deployed without the others?
- Is the TTL at least two heartbeat intervals?
- Do callers retry a fast failure on another instance?
- Does every call have a timeout?
- Is the synchronous path as short as it can be, with optional parts behind fallbacks?
- Can a request be traced across every service it touches?
- Do callers keep working if the registry is briefly unavailable?

*Failure stories.* Netflix's Eureka registry has a self-preservation mode: when many instances miss heartbeats at once, it stops removing them, on the reasoning that a network fault is likelier than a mass crash. Source: Netflix Eureka project documentation, details checked in December 2026. Sam Newman warns of the distributed monolith, where services must be released together; source: Newman, *Building Microservices*, second edition, O'Reilly, 2021, details checked in December 2026.

*Further reading.* Chris Richardson, *Microservices Patterns*, Manning, 2018, on service discovery and decomposition.

### 30.11 Summary: Split for independence, and shorten the path a request must travel

- Split into services for independent teams, releases and scaling; pay with network calls and operations.
- Registries, heartbeats and TTLs track instances; the TTL plus the caller's cache is the window in which callers hit a dead one.
- Availability multiplies along synchronous calls: keep the path short and make optional parts optional.
- Isolate failures with timeouts, retries elsewhere, breakers, bulkheads and fallbacks.

Further reading: Sam Newman, *Building Microservices*, second edition, O'Reilly, 2021. Martin Fowler and James Lewis, "Microservices", martinfowler.com, 2014.

#### Part 3 closer: Looking back

The labs in this part put a number on independence: refunds after a failed step, waits for a cold start, and calls to an instance that is already dead.

*Mixed exercise.* A team of three is building a clinic booking app. Someone proposes twelve microservices. Using Chapter 30, give two reasons to start with fewer and one sign that would justify splitting later.

*Answer.* Each call between services can fail and adds delay, and six services that are each up 99.5% of the time answer only 97.04% of requests together (Chapter 30). Three people also have to run every service. Split when one part needs to scale or change on its own schedule and the cost of its network calls is measured and accepted.

*Next.* Part 4 goes inside one component and designs it in code.
