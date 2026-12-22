---
title: "Client-server architecture"
description: "One small server must serve a class and send it 200 MB. Size a server and choose between a server and peers, then test it in a lab you run yourself."
chapter: 28
part: 3
needs: [2, 16]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter 2](ch:2) (Little's Law links rate, wait and work in progress) and [Chapter 16](ch:16) (a load balancer spreads requests over servers). You will meet: tier, thread pool, event loop, peer to peer, tit-for-tat. Time: about 1.5 hours to read, 1 hour for the lab.*

![In a classroom with laptops on the desks, two pupils pass a heavy open box of books from one to the other. A third pupil holds out both hands for it next. Two more pupils work at laptops, and the teacher watches from the board.](../images/ch28-opening.svg)

**Opening picture.** One teacher would take all morning to hand out the books. When pupils pass them along, everyone who has some helps the rest.

## 28.1 The problem: One small server must serve a class and send it 200 MB

A secondary school runs an e-library on one small server: students search the catalogue and open book pages during lessons. At the start of term the whole class also needs a 200 MB pack of textbooks on their laptops, and the school's Wi-Fi server can send only 20 megabits a second.

Two questions follow. How should the server handle many students at once when each page waits on storage, and how many students can it serve? And should the textbook pack come from the server at all, when 40 laptops sit in the same room, each able to pass on what it has? The question for this chapter: how many requests can one server hold at once, and when do peers beat a server at moving bytes?

## 28.2 Learning goals: Size a server and choose between a server and peers

By the end of this chapter you will be able to:

- define the client-server model and its tiers, and say where state lives on each side;
- compare server concurrency models: one thread, a pool, a thread per request, an event loop;
- compute a thread pool's size with Little's Law, and find the CPU-bound work that threads cannot speed up in Python;
- compute how long a file takes to reach N machines from a server and peer to peer;
- compare peer-to-peer distribution with its costs in control and security.

## 28.3 Core ideas: A server's capacity is shared, so bound it, and let peers move big files

**Client and server.** Clients ask; a server answers, holds the shared data and enforces the rules. The server's capacity is shared by every client, so it is what has to scale.

**Tier.** A tier is one layer of a system with its own servers. Most systems put several tiers behind the client (web, application, database).

*Concurrency models.* A server like this one spends most of each request waiting (on disk, a database, another service). With one thread it serves one request at a time. A thread per request has no bound, and so no protection.

**Thread pool.** A thread pool is a fixed number of threads that serve that many requests at once and queue the rest, which bounds memory.

**Event loop.** An event loop is one thread that switches between many waiting requests, using little memory per request.

*Sizing.* By Little's Law ([Chapter 2](ch:2)), the requests in progress equal the arrival rate times the wait. To serve 300 requests a second that each wait 50 ms you need 300 × 0.05 = 15 requests in progress, so 15 threads. In symbols, L = R × W, where L is the requests in progress, R the arrival rate and W the wait. Waiting is what threads and event loops overlap; computing is not. In the standard build of CPython only one thread runs Python code at a time, so CPU-bound requests need processes, not threads. (A free-threaded build, offered since Python 3.13, removes that limit.)

**Peer to peer.** In a peer-to-peer system every machine is both client and server. From one server, sending a 200 MB file (1,600 megabits) to 40 laptops over a 20 megabit-a-second link takes 40 × 1,600 / 20 = 3,200 seconds. In symbols, the time is N × F / U, where N is the number of machines, F the file size in bits and U the server's upload rate. Peer to peer, there are three limits, and the time is at least the largest of them. The server must send every piece once, which takes F / U. Each peer must download the whole file at its rate d, which takes F / d. Together, the server and the peers must upload N copies, which takes N × F / (U + N × u), where u is each peer's upload rate. Every new peer adds capacity.

*The costs of peers.* Peers join and leave, may upload nothing, may lie, and cannot be made to delete what they have. Peer to peer moves bytes well; authority, search and access control usually stay on a server.

**Tit-for-tat.** Tit-for-tat is a rule in which a peer uploads first to the peers that upload to it, which rewards sharing and starves the ones that take without giving.

Figure 28.1 shows what crosses the server's link in each case.

![Left: one server with a 20 Mbit/s upload link sends the whole 200 MB pack to every laptop, so 40 copies cross the one link. Right: the same server on the same 20 Mbit/s link sends each laptop a different piece, and the laptops, each with 5 Mbit/s of upload, pass the pieces to one another. Two bars below compare the time until all 40 laptops have the pack: 53.3 minutes from the server and 4.9 minutes peer to peer.](../images/ch28-figure-28-1.svg)

**Figure 28.1.** From one server every copy crosses its link; peer to peer, laptops pass pieces on. The server's link is the same in both drawings; what changes is how many times each piece crosses it. Source: section 28.3.

*Takeaway.* A server's capacity is shared, so bound the work in progress with Little's Law, and let peers carry big files while the server keeps authority.

## 28.4 Worked example: A 200 MB pack takes 53 minutes from the server and 5 from peers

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

## 28.5 Trade-offs: Bounds protect the server, and peers move bytes but not authority

- *Bound the server.* A pool or a connection limit queues extra work instead of letting it exhaust memory. Choose this when a burst of requests could otherwise use all the memory.
- *Event loops save memory*, but one slow computation blocks every request on that loop. Choose this when requests mostly wait on the network or a disk, not on the processor.
- *Thick or thin clients.* Logic in the client saves round trips and works offline, but every rule in the client must be checked again on the server.
- *Peer to peer for bulk bytes*, a server for identity, rules and the catalogue. Choose this when many clients want the same large file at once.

## 28.6 Common mistakes: Four ways a server is overloaded or underused

- *Unbounded threads.* A burst creates thousands of threads and the server falls over. Fix: use a pool or a connection limit.
- *Threads for CPU work in Python.* They wait for each other. Fix: use processes.
- *Blocking calls inside an event loop.* One slow call stops every request. Fix: move slow work to a pool.
- *Sending large files to every client from one server* when the clients could share them. Fix: seed once and let peers pass pieces on.

## 28.7 The lab: Load-test the e-library, then share the textbook pack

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

## 28.8 Exercises: Recall the models, size a pool, extend the lab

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

## 28.9 Design record: A server and distribution record for the e-library

Two choices are kept apart in this decision record (template in Appendix A): how the server handles requests, and who carries the textbook pack. In Table 28.3 the second is settled by 4.9 minutes against 53.3. The Part A figures are from the build machine and will differ on yours, so measure your own server. If you plan to use peers, count how many of your machines will really upload, because that number moves the time most.

**Table 28.3.** Server model and distribution record for the e-library

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Catalogue and search | A bounded pool or an event loop, sized from rate times wait | One thread 20 requests/s, pool of 8 157/s, event loop 991/s (from the lab, Part A) | Requests start to need CPU |
| Preview rendering | A separate process pool | Process per request 68/s against 43/s for threads on CPU-bound work (from `solutions/ch28_client_server/extensions.py`) | The machine has one core |
| Term-start textbook pack | Seed once from the server, then peers share pieces | 4.9 minutes simulated against 53.3 from the server alone (from the lab, Part B) | Laptops stop uploading |
| Peer upload | Assume every laptop uploads | If half upload nothing, 8.9 minutes (from the extensions) | Many laptops are on battery |
| Access and the catalogue | Kept on the server; a checksum on every piece | Not measured in the lab (assumption) | Content must be withdrawn |

## 28.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Real servers also limit connections, file handles and memory, so set a limit on each and return a clear "busy" answer instead of falling over. Put a reverse proxy in front for slow clients ([Chapter 23](ch:23)). Peer-to-peer distribution needs a tracker or a list of peers, a way to check every piece, and a plan for peers that leave halfway.

*Review checklist.*

- Is the number of requests in progress bounded?
- Was the pool sized from rate times wait, with headroom?
- Does CPU-bound work run in processes, not threads?
- Does anything block inside the event loop?
- Does every rule in a thick client get checked again on the server?
- If peers share files, is every piece checked against a hash from the server?
- Does the server still decide who may read what?

*Failure stories.* Dan Kegel's essay on the C10K problem describes the move from a thread or process per connection to event-driven servers, because thousands of threads exhaust memory and scheduling time. Source: Kegel, "The C10K problem", kegel.com, first published 1999 and revised afterwards, details checked in December 2026. Bram Cohen's paper on BitTorrent describes tit-for-tat as the answer to peers that download without uploading (Cohen, "Incentives Build Robustness in BitTorrent", 2003, details checked in December 2026).

## 28.11 Summary: The server is shared by every client, so bound it and let peers carry bulk bytes

- The server is shared by every client: bound its concurrency, and size it with Little's Law.
- Threads and event loops overlap waiting, not computing; use processes for CPU-bound work in Python.
- From a server, distribution time grows with N; peer to peer, each peer adds capacity.
- Keep authority on the server; use peers to move bytes.

Further reading: James Kurose and Keith Ross, *Computer Networking: A Top-Down Approach*, eighth edition, Pearson, 2021, the section on peer-to-peer file distribution. Dan Kegel, "The C10K problem", kegel.com, first published 1999 and revised for years after, on server concurrency models.
