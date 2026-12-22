---
title: "Microservices architecture"
description: "A farmer's question now crosses a dozen services. Split a system, find instances, and keep one failure from spreading, then test it in a lab."
chapter: 30
part: 3
needs: [8, 11, 16, 25]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-22
---

*Needs: [Chapter 8](ch:8) (a trace follows one request across services), [Chapter 11](ch:11) (a circuit breaker stops calls to a failing service), [Chapter 16](ch:16) (a load balancer spreads requests over instances) and [Chapter 25](ch:25) (a bulkhead limits what one dependency can use). You will meet: microservice, service registry, service discovery, fallback, failure isolation. Time: about 1.5 hours to read, 1 hour for the lab.*

![A farmer stands in a maize field and holds up a phone. Below the field a winding path runs away to the hills, past twelve small huts. Beside each hut one messenger in an orange shirt walks with an envelope.](../images/ch30-opening.svg)

**Opening picture.** One question now passes through a dozen hands. Each messenger must find the next, and if one is missing, no answer comes back.

## 30.1 The problem: A farmer's question now crosses a dozen services

A farm-advisory platform answers farmers' questions by short message service (SMS) and app: when to plant, what the weather will do, which pest is eating the maize, what beans fetch at the nearest market. It began as one application. Now four teams want to release their parts on their own schedules, and the weather part needs ten times the machines of the rest during the planting season.

Splitting it into services solves that, and creates two new problems. Services must find each other while instances start, stop and crash. And a farmer's request now passes through several services, so it fails if any of them fails. The question: how do services find each other as instances come and go, and how does a request survive when one of them is down?

## 30.2 Learning goals: Split a system, find instances, and keep one failure from spreading

By the end of this chapter you will be able to:

- decide when splitting a system into services pays, and name what it costs;
- define service discovery with a registry, heartbeats and TTLs, and compare client-side and server-side discovery;
- measure how long callers keep calling a dead instance, and shorten it;
- compute the availability of a request that needs several services;
- write the timeouts, fast retries on another instance, bulkheads and fallbacks that isolate a failure.

## 30.3 Core ideas: Services trade function calls for network calls that can fail

**Microservice.** A microservice is a small service that one team deploys on its own, scales separately and gives its own data store. Others reach that data only through its API or its events ([Chapter 27](ch:27)). The price is every function call that became a network call: slower, and able to fail.

**Service registry.** A service registry is a table of the healthy instances of each service. Each instance registers with it and sends heartbeats ([Chapter 24](ch:24)); the registry drops an instance that has been silent longer than its TTL ([Chapter 14](ch:14)).

**Service discovery.** Service discovery is how a caller finds the instances of a service, since their addresses cannot be written into configuration. Callers look up the healthy instances in the registry (client-side discovery) or call a load balancer that does (server-side discovery, [Chapter 16](ch:16)).

*Staleness.* After a crash, callers keep calling the dead instance until the registry drops it (up to the TTL) and they refresh their cached list. A short TTL detects crashes fast but drops healthy instances whose heartbeats were merely late; two or three heartbeat intervals is the usual compromise. Retrying a fast failure on another instance covers the gap.

*Availability multiplies.* A request that needs three services, each up 99.5% of the time and failing independently, succeeds 0.995 × 0.995 × 0.995 = 98.51% of the time. In symbols, the success rate is a^k, where a is each service's availability and k is the number of services the request needs. Eight services at 99.5% give 96.07%. Keep only what is essential on the synchronous path; make the rest optional, or move it to a queue.

*Latency adds hop by hop.* Each call in a chain adds its network round trip and its work. Say a farmer's advice request passes through five services, each costing 15 ms of network and 25 ms of work: 5 × (15 + 25) = 200 ms behind the gateway. A phone on 3G adds a round trip of about 400 ms (assumption) for each call it makes. A *chatty* app that calls the five services itself pays 5 × (400 + 25) = 2,125 ms. A *bulk* call to one coarse endpoint pays 400 + 200 = 600 ms. So start with coarse services and one coarse call from the phone, and split or merge when the measured chain gets long.

**Fallback.** A fallback is a reduced answer a caller gives when an optional service fails, such as cached prices or no price at all, so the request still succeeds.

**Failure isolation.** Failure isolation is the set of measures that keep one service's trouble from spreading: timeouts on every call, circuit breakers ([Chapter 11](ch:11)), bulkheads ([Chapter 25](ch:25)) and fallbacks.

This is drawn in Figure 30.1.

![A timeline in seconds after weather-2, one of four instances, crashes at 0. Its last heartbeat came 3.6 seconds before the crash. The registry goes on listing it for the TTL of 15 seconds after that heartbeat, until 11.4 seconds. The callers copied the registry's list just as the crash happened and keep that copy for 30 seconds. Calls therefore go to the dead instance until 30 seconds, when the callers copy a new list without it. In the lab 151 of 3,600 calls in the whole run fail, all of them in those 30 seconds, which hold about 600 calls; when callers retry on the next instance, 0 fail.](../images/ch30-figure-30-1.svg)

**Figure 30.1.** A dead instance keeps getting calls until the registry notices and callers refresh. Two delays overlap here: the registry drops the dead copy after 11.4 seconds, but the callers keep their old list for 30, so the longer delay decides. Source: section 30.3.

Two delays can add up after a crash: the registry's TTL and the caller's cache. In the lab each instance sends a heartbeat every 5 seconds. Here the callers copied the list just as weather-2 crashed, so they kept it for the full 30 seconds. Calls in that window go to the dead instance, unless the caller retries them elsewhere.

*Takeaway.* Every service on the synchronous path multiplies the failure odds, so keep that path short, time out every call and give optional services a fallback.

## 30.4 Worked example: Six services at 99.5% each answer only 97.04% of requests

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

## 30.5 Trade-offs: Independence costs network calls, and fast detection costs false alarms

- *Start with a few services.* Split where teams or load force it; every split adds network calls, deployments and dashboards. Choose this when one team or one deployment is still enough; split when teams block each other or one part needs to scale alone.
- *Detection speed against false alarms.* A short TTL finds crashes fast and drops healthy instances on a lost heartbeat. Choose a short TTL when failed calls cost more than flapping; choose a longer TTL when the network is unreliable.
- *Synchronous against asynchronous.* Calls give answers now and couple availability; events and queues decouple it and give answers later.
- *Shared libraries against duplication.* A shared client library spreads good practice (timeouts, retries) and couples releases.

## 30.6 Common mistakes: Four ways services keep the costs and lose the benefits

- *A distributed monolith.* Services that must be deployed together, or that share one database, keep the costs and lose the benefits. Fix: split along what changes and scales independently.
- *Long chains of synchronous calls.* Availability multiplies down the chain. Fix: keep the synchronous path short.
- *Calls without timeouts.* One slow service holds every caller's threads ([Chapter 25](ch:25)). Fix: set a timeout on every call.
- *A TTL of one heartbeat.* Healthy instances flap in and out of the registry. Fix: use two or three heartbeat intervals.

## 30.7 The lab: Crash an instance and chain the services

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
            if retry:  # a fast failure: try the next instance once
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

A crash costs every call made between the crash and the moment callers learn of it, unless they retry elsewhere. And every service added to the synchronous path takes its share off the success rate.

*When your result differs.* Part A uses a fixed seed and Part B is exact arithmetic, so every number must match Table 30.2. If the failures differ, check that `--ttl`, `--cache` and `--retry` are at their defaults for the default run.

*Limits of the lab.* Part A runs on a simulated clock with no real network, so it has no packet loss, slow replies or registry failure. Part B assumes each service fails independently, which shared databases and shared networks break in real systems.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can explain why the failures last 30 seconds here, and when the TTL adds to the cache.
- [ ] I can compute a chain's availability by hand.
- [ ] I can say which of the advice request's services could be optional.

## 30.8 Exercises: Recall the pieces, compute a chain, extend the lab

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

## 30.9 Design record: A discovery and dependency record for the advice service

The artefact here is a failure-mode table (template in Appendix A). Table 30.3 fills one from the lab results and the answer-key extensions.

**Table 30.3.** Discovery and dependency record for the advice request

| Failure or choice | Response | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| A weather instance crashes | Callers retry a fast failure on the next instance | 0 failed calls with retries against 151 without (from the lab, default TTL and cache) | Retries add too much load |
| Detection delay | TTL of just over two heartbeat intervals (11 s), cache of 5 s | A crash fails 52 calls (from the extensions), against 151 with a 15 s TTL and a 30 s cache (from the lab) | Healthy instances flap |
| Lost heartbeats | Do not use a TTL of one interval | With 5% lost, a 6 s TTL wrongly drops a healthy instance 129 times an hour, 11 s 7 times (from `solutions/ch30_microservices/extensions.py`) | The network gets worse |
| Required services | Profile, weather and soil only | 98.51% success with three; 96.07% with eight (from the lab, Part B) | A fourth service becomes essential |
| Optional services | Market prices, pest photo, officer notes behind fallbacks | 98.51% with fallbacks against 97.04% without (from the lab, Part B) | A fallback hides stale data too long |

Now do the same for your own system.

## 30.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Put a timeout on every call and make it shorter than the caller's own deadline. Pass one request identifier through every service so a trace can follow it ([Chapter 8](ch:8)). Version every API so teams can release on their own. Watch each dependency's error rate and latency, not only the service's own. Expect the registry itself to fail, and let callers keep using their last known list when it does.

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

## 30.11 Summary: Split for independence, and shorten the path a request must travel

- Split into services for independent teams, releases and scaling; pay with network calls and operations.
- Registries, heartbeats and TTLs track instances; the TTL plus the caller's cache is the window in which callers hit a dead one.
- Availability multiplies along synchronous calls: keep the path short and make optional parts optional.
- Isolate failures with timeouts, retries elsewhere, breakers, bulkheads and fallbacks.

Further reading: Sam Newman, *Building Microservices*, second edition, O'Reilly, 2021. Martin Fowler and James Lewis, "Microservices", martinfowler.com, 2014.
