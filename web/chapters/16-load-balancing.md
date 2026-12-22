---
title: "Load balancing"
description: "A fair balancer sends a failing server its full share. Compute a slow server's load and compare four algorithms at p99, then test it in a lab."
chapter: 16
part: 2
needs: [2, 13]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter 2](ch:2) (queues grow without limit as load reaches full capacity) and [Chapter 13](ch:13) (a fleet of machines shares the load). You will meet: load balancer, round robin, least connections, power of two choices, sticky routing. Time: about 1.5 hours to read, 1 hour for the lab.*

![A public hall with ten service counters in a row. Nine have two people waiting. At the other, brightly painted, a clerk holds a stamp that has come apart, and the queue bends round and stretches across the whole hall.](../images/ch16-opening.svg)

**Opening picture.** Like ten servers, every counter gets an equal share of people. One clerk's stamp is broken, so that queue keeps growing.

## 16.1 The problem: A fair balancer sends a failing server its full share

Banks, SIM-card shops and mobile-money agents verify national ID numbers against a fleet of ten servers. A load balancer in front hands each check to a server, in turn. One morning a disk starts failing on one server, and it slows to half speed. Its dashboard still shows it as healthy. Within minutes, one check in ten waits longer than a minute, and agents queue customers out of the door.

The balancer was fair: every server got the same number of requests. That was the problem. This chapter compares four ways of choosing a server. The question: which way of choosing a server notices that one server is struggling?

## 16.2 Learning goals: Compute a slow server's load and compare four algorithms at p99

By the end of this chapter you will be able to:

- explain what a load balancer does and where it sits;
- describe round robin, random, least connections and power of two choices;
- explain why balancing by count fails when servers differ in speed;
- compute a slow server's utilisation under round robin;
- compare p50 and p99 latency for the four algorithms with a slow server in the fleet.

## 16.3 Core ideas: Balance by work in progress, not by count

**Load balancer.** A load balancer accepts connections or requests and forwards each one to a server in a pool, so that clients see one address and the pool can grow, shrink and lose members. Layer 4 balancers forward Transmission Control Protocol (TCP) connections; layer 7 balancers read Hypertext Transfer Protocol (HTTP) and can route by path or header ([Chapter 25](ch:25)). Health checks remove dead servers; [Chapter 39](ch:39) builds one.

*Four ways to pick a server.*

- **Round robin** sends requests to servers in turn. Even counts, no knowledge of how busy each server is.
- *Random* sends each request to any server. Even on average, with random bunching.
- **Least connections** (least outstanding requests) sends the request to the server with the fewest in progress. It adapts to slow servers, because a slow server holds on to its requests longer, so its count rises and it gets fewer new ones. It needs an up-to-date count for every server, which is hard when there are many balancers.
- **Power of two choices** picks two servers at random and sends the request to the less busy one. It needs only two counts per decision, and it works well with many independent balancers.

*Why counts are not enough.* Round robin sends each server 1/n of the requests. If one server runs at half speed, it receives the same share as the others with half the capacity. Take ten servers, nine that handle 100 requests a second and one that handles 50, at 80% of their total capacity. Each then receives 76 requests a second. A healthy server runs at 76/100, or 76% of its capacity, but the slow one at 76/50, or 152%. Its queue grows without limit, and every request sent to it waits behind all the earlier ones. [Chapter 2](ch:2)'s 1/(1 − ρ) has no answer here, because the utilisation ρ is above 1.

*Why two samples are enough.* Picking the less busy of two random servers sounds like a small improvement on random. It is a large one: in theory, the longest queue drops from about log n / log log n to about log log n. In practice, a slow server is quickly avoided, because whenever it is one of the two sampled, its long queue loses the comparison.

**Sticky routing.** Some requests must go to the same server each time (a session held in memory, a cache partition). Hashing the user or key to a server ([Chapter 15](ch:15)) gives stickiness, at the cost of uneven load.

Figure 16.1 shows one decision made by power of two choices, with a slow server among the ten.

![A bank's ID check reaches a load balancer in front of 10 servers. Step 1: it picks two servers at random, here 3 and 7, and reads their counts: server 3 has 2 requests in progress and server 7 has 9. Step 2: it sends the check to server 3, the less busy one, and avoids server 7, the slow one. The other 8 counts are not read.](../images/ch16-figure-16-1.svg)

**Figure 16.1.** Power of two choices, one decision. Two counts are read and eight are not, yet server 7, the slow one, is avoided. Source: section 16.3.

*Takeaway.* Balance on work in progress, not on request counts, because a slow server holds its requests longer and so its count tells you to avoid it.

## 16.4 Worked example: Round robin sends a half-speed server 152% of its capacity

Ten servers: nine handle 100 checks a second each at full speed; one runs at half speed. Total capacity: 9 × 100 + 50 = 950 checks a second. At 80% load, 760 checks a second arrive. Table 16.1 shows what the slow server receives.

**Table 16.1.** Checks sent to the slow server by algorithm

| Algorithm | Checks/s sent to the slow server | Its utilisation |
| --- | --- | --- |
| Round robin or random | 760 / 10 = 76 | 76 / 50 = 152%: its queue grows without limit |
| Least connections, power of two | fewer, as its queue grows | settles below 100% |

With round robin, 10% of all checks land on a server that can never catch up. Their wait grows for as long as the overload lasts, so the fleet's p99 is set by how long the morning has been running, not by the servers.

Compare what arrives at the slow server with what it can finish:

1. *Capacity.* Nine servers at 100 checks a second plus one at 50: 950.
2. *Load.* At 80%, 760 checks a second arrive.
3. *Share.* Round robin gives each of ten servers 760 / 10 = 76.
4. *Utilisation.* The slow server runs at 76 / 50 = 152%, so its queue never drains.

*Try it with.* The slow server runs at a quarter of normal speed (25 checks a second). Total capacity, load at 80%, and the slow server's utilisation under round robin?

## 16.5 Trade-offs: The more a balancer knows, the better it chooses and the more it must track

- *Least connections when one balancer sees everything.* It is the best of the four, but needs exact counts. Choose it when every connection passes through the same balancer.
- *Power of two with many balancers.* Each balancer keeps its own counts. Sampling two still works when those counts are a little out of date.
- *Round robin only for identical servers and identical requests.* It counts requests and never looks at how long they take.
- *Weight by capacity when servers differ by design.* A server with twice the cores gets twice the weight, but weights do not fix a server that slows down unexpectedly.
- *Combine with health checks and outlier detection.* Remove servers whose error rate or latency is far above their peers'.

## 16.6 Common mistakes: Four ways a balancer hides a slow server

- *Trusting "healthy" health checks.* A server that answers the health check can still be slow.
- *Round robin across servers of different sizes.* The smallest server sets the fleet's tail latency.
- *Counting connections when requests vary.* One connection may carry a heavy report, another a tiny check; count outstanding requests where you can.
- *Watching the average.* The p50 can look fine while the p99 is minutes long.

## 16.7 The lab: Compare four algorithms at p99

*Goal.* Send 200,000 ID checks to ten servers, one of them at half speed, at 80% of total capacity. Compare the p50 and p99 latency of round robin, random, least connections and power of two choices.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch16_load_balancing/id_verify_lab.py` in the companion repository. Checks arrive at random (Poisson) and take 10 ms on average on a healthy server, 20 ms on the slow one. Each server works through its own queue in order.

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

*Steps.*

1. Run `python -m labs.ch16_load_balancing.id_verify_lab`.
2. Explain why round robin's p50 looks reasonable while its p99 is about two minutes.
3. Make all servers healthy: add `--slow 0`. Which algorithms are still far apart, and why is random worse than round robin?
4. Lower the load: add `--load 0.5`. Does round robin recover? Compute the slow server's utilisation to explain.
5. Raise the load with healthy servers: add `--slow 0 --load 0.95`. How do the gaps between algorithms change?
6. Predict, on paper: if least connections used counts that were 50 ms old, how much of its advantage would it keep? (Exercise 6 measures it.)

*Results to expect.* Table 16.2 gives the results (from the lab, default seed).

**Table 16.2.** Lab results: p50 and p99 latency by algorithm

| Algorithm | p50 (ms) | p99 (ms) |
| --- | --- | --- |
| Round robin | 20.0 | 122,843.9 |
| Random | 32.4 | 123,447.5 |
| Least connections | 10.1 | 72.4 |
| Power of two | 17.4 | 99.9 |

Figure 16.2 has one dot for each algorithm. The axis is the p99 latency in milliseconds, on a logarithmic scale from 10 ms to 1,000 seconds.

![A dot for each algorithm's p99 latency, on a log scale from 10 milliseconds to 1,000 seconds. Round robin 122,843.9 ms; Random 123,447.5 ms; Least connections 72.4 ms; Power of two 99.9 ms. The first two wait about two minutes; the last two wait about a tenth of a second or less.](../images/ch16-figure-16-2.svg)

**Figure 16.2.** The p99 latency of four load balancing algorithms, on a logarithmic scale. Each mark on the axis is ten times the one before it: the first two algorithms wait minutes, and the last two wait a tenth of a second or less. Source: section 16.7.

With one slow server, round robin and random push 152% of its capacity at it. The slowest 1% of checks wait about two minutes, and the wait grows for as long as the run lasts. Least connections and power of two notice the slow server's growing queue and send it less. With `--slow 0`, round robin's p99 is 133.9 ms, random's 236.5 ms, least connections' 58.9 ms and power of two's 81.0 ms. At `--load 0.5` with the slow server, round robin's p99 is still 720.5 ms, because the slow server runs at 47.5/50 = 95% of its capacity.

*When your result differs.* The arrivals are seeded, so a rerun must match. Round robin and random give huge p99 values because the queue grows for the whole run, so those numbers scale with the run length. If least connections is not far below round robin, check that the slow server is still at half speed.

*Limits of the lab.* The lab models the queues at the servers only. It has no network delay, health checks or connection reuse, and the balancer sees exact counts.

*Check your work.*

- [ ] My table matches.
- [ ] I computed the slow server's utilisation under round robin at 80% and 50% load.
- [ ] I can explain why power of two is nearly as good as least connections with far less information.
- [ ] My step 6 prediction says how much least connections depends on fresh counts.

## 16.8 Exercises: Recall the rule, compute a load, extend the lab

The answers are under Chapter 16 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. Eight servers handle 200 requests a second each; one slows to 100. At 70% of total capacity, what is its utilisation under round robin?
2. Why does least connections send fewer requests to a slow server?
3. When would you choose power of two choices over least connections?

*Apply*

4. Four servers: three handle 100 checks a second and one handles 50. At 60% of total capacity, what does round robin send the slow server, and what is its utilisation?

*Extend the lab*

5. Add weighted round robin with the slow server at weight 0.5. Compare it with least connections when the slow server unexpectedly recovers to full speed halfway through.
6. Make the counts stale: change least connections to use counts from 50 ms ago. How much of its advantage does it keep? Then run three independent balancers, each seeing only its own in-flight counts, and compare least connections and power of two.
7. Add outlier ejection: remove a server from rotation for 30 seconds when its recent mean latency is more than three times the fleet median, ejecting at most one server at a time. How close does round robin with ejection get to least connections?

*Diagnose*

8. A team says: "One slow server out of 40 takes only 1 request in 40, so it cannot move our p99." Find the error.

*Interview question*

9. "Our ID verification API runs behind four load balancers in front of 40 servers. Occasionally one server becomes slow and our p99 jumps. Design the balancing and the health checking."

*Write your own*

10. Picture a row of tills, registration desks or water taps where one is slower than the rest. Estimate each one's rate and the arrivals an hour. Compute the slow one's utilisation if people are sent to each in turn, and the arrivals at which it reaches 100%.

## 16.9 Design record: A balancing decision record for the ID-check fleet

This record has to survive two facts about the fleet: one server may slow down without failing, and four balancers cannot share exact counts. Table 16.3 (template in Appendix A) therefore chooses power of two choices, on the evidence of a p99 of 99.9 ms against 122,843.9 ms for round robin. In your own record, write down how many balancers you run before you name an algorithm. With only one, least connections is the better first line.

**Table 16.3.** Balancing decision record for the ID-check fleet

| Choice | Setting | Reason | Revisit when |
| --- | --- | --- | --- |
| Algorithm | Power of two choices | Four balancers cannot share exact counts; p99 99.9 ms against 122,843.9 ms for round robin (from the lab) | One balancer sees all traffic: use least connections |
| Signal | Requests in progress, not connections | One connection may carry a heavy report | Requests become uniform |
| Health check | A real ID lookup, not a ping | A slow disk answers a ping | The lookup is too costly to run every second (assumption) |
| Outlier ejection | Remove a server for 30 seconds at three times the fleet median latency | A slow server must leave rotation even if it is "healthy" | Ejection removes more than one server at a time |
| Alert | p99 latency per server | The p50 hid a two-minute p99 (from the lab) | Never relax this |
| Weights | Equal | The servers are the same size | Mixed sizes are bought |

## 16.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Managed balancers from cloud providers offer round robin and least outstanding requests, and some offer weighted choices; check which one is the default. Envoy and similar proxies offer power of two choices as "least request". Connection reuse (keep-alive) means that a balancer decides once per connection, not once per request, unless it works at layer 7.

*Review checklist.*

- Which algorithm is in use, and is it the default or a choice?
- Do health checks exercise the real work?
- Is p99 latency watched per server?
- Is a slow server ejected automatically?
- Are connections or requests counted?
- Do several balancers share counts, or sample independently?
- Is a server's weight right after a hardware change?

*Failure stories.* No outage is described here, only the theory behind the choice. Mitzenmacher's paper (2001) records that two random choices cut the longest queue from about log n / log log n to about log log n, which is why the method appears in proxies. The details of the named works were checked in December 2026; the passages themselves were not read again.

*Further reading.* Michael Mitzenmacher, "The Power of Two Choices in Randomized Load Balancing", *IEEE Transactions on Parallel and Distributed Systems*, 2001. Betsy Beyer et al. (eds.), *Site Reliability Engineering*, O'Reilly, 2016, the chapters on load balancing in the datacenter.

## 16.11 Summary: Balance by work in progress and watch p99

- Balancing by count ignores speed; a slow server under round robin can be overloaded while the rest have capacity to spare.
- Least connections adapts to slow servers but needs fresh counts for every server.
- Power of two choices gets most of that benefit from two samples.
- Watch p99, and pair balancing with health checks and outlier ejection.

Further reading: Michael Mitzenmacher, "The Power of Two Choices in Randomized Load Balancing", *IEEE Transactions on Parallel and Distributed Systems*, 2001. Betsy Beyer et al. (eds.), *Site Reliability Engineering*, O'Reilly, 2016.
