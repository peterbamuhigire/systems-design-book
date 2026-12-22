---
title: "API gateway"
description: "Build one door for many services and keep one slow service from hurting the rest. A worked example, plain explanations and a lab to run yourself."
chapter: 25
part: 2
needs: [5, 11, 23]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter 5](ch:5) (a rate limiter protects a service from one caller), [Chapter 11](ch:11) (timeouts and isolation limit a failure) and [Chapter 23](ch:23) (a reverse proxy is one front door). You will meet: API gateway, gateway aggregation, bulkhead. Time: about 1.5 hours to read, 1 hour for the lab.*

![A government office hall. Four callers with papers stand in a line at one long reception desk, where a woman checks the first caller's card. Behind her are three closed office doors, each with a different picture sign, and nobody is waiting at them.](../images/ch25-opening.svg)

**Opening picture.** Every caller stops first at one desk, which checks who they are. The three offices behind it can then do their own work.

## 25.1 The problem: Every service checking keys and limits its own way fails in its own way

A government offers its services online: business registration, land searches, building permits. Each is run by a different agency with its own system. Banks, law firms and other agencies' systems call them all day, and the citizen portal shows a dashboard that pulls from all three.

If every caller talks to every service directly, every service must check keys, limit abusive callers, log requests and survive the others' bad days, and each does it slightly differently. One misbehaving client in a retry loop can flood a registry. One slow registry can hang the portal. An API gateway puts one door in front of all of them. The question: which checks belong at the door and which in each service?

## 25.2 Learning goals: Build one door for many services and keep one slow service from hurting the rest

By the end of this chapter you will be able to:

- list what a gateway does and what it should not do;
- build a request pipeline: request ID, authentication, rate limiting, routing;
- aggregate several services into one response, in parallel, with timeouts;
- protect routes from each other with bulkheads sized by Little's Law;
- recognise the gateway's own risks: single point of failure, shared state, logic creep.

## 25.3 Core ideas: A gateway does the shared work once, and each route gets its own limit

**API gateway.** An API gateway is a reverse proxy ([Chapter 23](ch:23)) that knows about APIs. It terminates Transport Layer Security (TLS) and gives each request an ID that every service logs. It authenticates the caller once and limits each caller's rate ([Chapter 5](ch:5)). It routes by path or version and records metrics. Services behind it trust the gateway's word about who is calling.

*Authentication at the door.* Callers present an API key or a signed token. The gateway checks the signature with a key only it and the issuer hold; services receive the caller's identity in a header the gateway sets and clients cannot.

**Gateway aggregation.** A page that needs three services can call them through the gateway in parallel: the wait is the slowest call, not the sum. Each call needs a timeout, and the response must say which parts are missing.

**Bulkhead.** A gateway has a limited number of workers or connections. If one back end slows down, requests to it hold workers longer, and soon nothing is left for the healthy routes. Give each route its own limit. A route that receives 50 requests a second and normally answers in 0.15 seconds keeps 50 × 0.15 = 7.5 workers busy, so a limit of 12 leaves headroom. This is Little's Law ([Chapter 2](ch:2)): L = λ × W, where L is the workers in use, λ (lambda) the request rate and W the time each request takes. Add headroom to L.

*Keep it thin.* Business rules belong in the services. A gateway full of special cases becomes a shared monolith every team must change.

*Adapter layer.* The gateway can translate between the outside contract and the inside one, so callers see a stable shape while services change. An e-services gateway keeps the old field name `tax_id` for existing callers and maps it to the `taxpayer_number` that the renamed service now expects. The translation stays a rename or a reshape, never a decision.

*Its own risks.* Every request passes through it, so run several instances in more than one zone. State it keeps in memory, such as rate-limit counters, splits across instances; keep it in a shared store.

Figure 25.1 follows 9,000 requests through the steps of the gateway and shows how many are refused at each.

![9,000 requests flow left to right through four steps of an API gateway; the height of the flow is the number of requests. Step 1 gives every request an ID. Step 2 checks the key and refuses 200 with status 401. Step 3 limits the rate and refuses 2,706 with status 429. Step 4 routes, and refuses 107 with status 404 because no such path exists. The other 5,987 reach a service: business registration 1,899, land search 1,884, permits 2,204. In all, 3,013 never reach one.](../images/ch25-figure-25-1.svg)

**Figure 25.1.** One door: every request gets an ID, then must pass the key check, the rate limit and the routing. The height of the flow shows the number of requests. Source: section 25.7, lab Part A.

A third of the morning's requests never reach a service: forged or missing keys, a client in a retry loop, and paths that do not exist.

*Takeaway.* A gateway does the shared checks once, and giving each route its own worker limit keeps one slow service from taking the rest down.

## 25.4 Worked example: A slow land registry takes down every route unless each route has a limit

The citizen dashboard needs business registration (median 80 ms), land search (150 ms) and permits (100 ms). Called one after another, the dashboard takes their sum: 355 ms at p50 and 835 ms at p99. In parallel it takes the slowest: 174 ms and 603 ms.

Now land search slows to 5 seconds. At 50 requests a second, it would need 50 × 5 = 250 workers. With one shared pool of 60, it takes them all, and three quarters of the requests to every route are rejected. With at most 20 workers per route, business registration and permits lose nothing. Table 25.1 shows the rejected share for each setting.

**Table 25.1.** Rejected requests with one shared pool of 60 and with at most 20 per route

| Setting | Business registration rejected | Land search rejected | Permits rejected |
| --- | --- | --- | --- |
| One shared pool of 60 | 77.9% | 76.3% | 74.1% |
| At most 20 per route | 0.0% | 92.1% | 0.0% |

Two sums explain the example, one for waiting and one for workers:

1. *Sequential.* The dashboard waits for the sum of three calls: 355 ms at p50 and 835 ms at p99.
2. *Parallel.* It waits for the slowest: 174 ms and 603 ms.
3. *Slow back end.* Land search at 5 seconds and 50 requests a second needs 50 × 5 = 250 workers.
4. *Bulkhead.* A limit of 20 workers per route keeps the other routes working.

*Try it with.* Land search slows to 2 seconds at 50 requests a second. How many workers would it need, and how many requests a second does a 20-worker limit let through?

## 25.5 Trade-offs: The gateway centralises control and becomes a thing that can fail

- *One gateway or one per client type.* A gateway per front end (backend for frontend) means more gateways to run. Choose it when each app needs its own response shapes.
- *Tight timeouts against complete answers.* A timeout below a service's p99 cuts off normal responses; set each from its own service.
- *Bulkheads cost capacity.* Size each limit from rate times latency. A limit of 20 rejects healthy traffic when the route needs 25 workers.
- *Central control against a bottleneck.* The gateway is where policy is enforced and where an outage stops everything.

## 25.6 Common mistakes: Four ways a gateway becomes the outage

- *One pool for all routes.* One slow back end takes the whole gateway down.
- *Rate limits in each instance's memory.* Two instances double every client's limit.
- *Rotating keys with no overlap.* Every client that has not updated is locked out at once.
- *Business logic in the gateway.* It grows into the hardest system to change. Renaming a field in the adapter is fine; deciding who may file late is a business rule and belongs in a service.

## 25.7 The lab: A gateway for e-services

*Goal.* Send a morning's requests through a gateway pipeline and count what each step stops. Build the citizen dashboard sequentially and in parallel, with and without timeouts. Then slow one back end and compare a shared worker pool with a bulkhead per route.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch25_api_gateway/eservices_gateway_lab.py` in the companion repository. Keys are signed with HMAC-SHA-256 using a lab secret; Parts B and C are simulations with fixed seeds.

The pipeline is four steps, each able to stop the request:

```python
def gateway(requests):
    """Run requests (t, key, path) through the pipeline. Returns status counts,
    per-service counts, and the request IDs issued."""
    buckets = collections.defaultdict(Bucket)
    status, served, ids = collections.Counter(), collections.Counter(), []
    for n, (t, key, path) in enumerate(requests):
        rid = f"req-{n:06d}"  # 1. every request gets an ID, logged by every hop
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

*Steps.*

1. Run `python -m labs.ch25_api_gateway.eservices_gateway_lab`.
2. In Part A, record how many requests each step stopped and how many reached each service.
3. Most 429s come from one client. Which, and how many of its requests got through?
4. In Part B, compare sequential and parallel, and the effect of a 300 ms timeout.
5. Raise the timeout: `--timeout 600`. What happens to p99 and to incomplete dashboards, and why?
6. In Part C, compare the shared pool with the per-route limit. Then give land search more room: `--route-limit 40`.
7. Make land search only a little slow: `--slow-ms 500`. Why does the bulkhead of 20 now reject land search requests that the shared pool accepts?

*Results to expect.* Table 25.2 gives the results (from the lab; Parts B and C use fixed seeds).

**Table 25.2.** Lab results: status codes, sequential and parallel calls, timeouts and route limits

| Run | Result |
| --- | --- |
| A | 200: 5,987; 401: 200; 429: 2,706; 404: 107; 9,000 request IDs |
| B: sequential / parallel | p50 355 / 174 ms; p99 835 / 603 ms |
| B: parallel, 300 ms timeout | p99 300 ms; 13.81% incomplete |
| B: `--timeout 600` | p99 600 ms; 1.02% incomplete |
| C: shared pool / 20 per route | 77.9%, 76.3%, 74.1% rejected / 0.0%, 92.1%, 0.0% |
| C: `--route-limit 40` | 0.0%, 84.2%, 0.0% |
| C: `--slow-ms 500` | shared 0.0% everywhere; 20 per route rejects 26.5% of land search |

The gateway stops a third of the traffic before any service sees it, and parallel calls halve the dashboard's wait. A bulkhead turns one slow registry from an outage of everything into an outage of one route, provided each bulkhead is sized for its route's normal load.

*When your result differs.* Part A is exact; Parts B and C use fixed seeds, so a rerun must match. If the bulkhead run rejects traffic on healthy routes, the per-route limit is below rate times latency.

*Limits of the lab.* Only Part A sends requests through a gateway, and it does so on one machine. Parts B and C are simulations with invented service times, no network and no retries from callers.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can explain the 2,706 from the client's rate and the limit.
- [ ] I can say why a 300 ms timeout leaves 13.81% of dashboards incomplete.
- [ ] I can size a bulkhead from rate and latency.

## 25.8 Exercises: Recall the duties, size a bulkhead, extend the lab

The answers are under Chapter 25 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. List six things an API gateway does.
2. What is a bulkhead, and what does it protect?
3. What are the gateway's own risks, and how do you reduce them?

*Apply*

4. A route receives 40 requests a second and normally answers in 0.25 seconds. How many workers does its bulkhead need, and what limit would you set with half again as much headroom?

*Extend the lab*

5. Instead of one timeout, set each service's timeout at its own p99. What are the dashboard's p99 and incomplete share now?
6. Rotate the signing key at t = 300 s while clients pick up the new key over the next 5 minutes. How many requests are rejected if the gateway accepts only the new key from the switch, and if it accepts both for a while?
7. Run client-07's retry loop through two gateway instances behind round robin, each with its own buckets. How many requests get through?

*Diagnose*

8. A team gives its gateway one shared pool of 50 workers for every route, sized for the average load. The land registry slows to five seconds a call, and soon even the cheap business-name route times out. Find the flaw.
9. The tax service renames `tax_id` to `taxpayer_number`. A bank's old client breaks, so the team adds the rule "skip the late-filing penalty for charities" to the gateway while it is already editing the mapping. Find the two flaws.

*Interview question*

10. "Design the gateway in front of a country's e-services, used by banks, law firms, agencies and a citizen portal. One registry is often slow. What does the gateway do, how does it keep one service from hurting the others, and how does it avoid becoming the outage itself?"

*Write your own*

11. One desk often stands in front of several services: a school secretary, a council counter, a clinic reception. List three services behind such a desk, with requests an hour and minutes for each. Compute the staff each keeps busy with Little's Law, then set a limit for each.

## 25.9 Design record: A route policy record for the e-services gateway

Table 25.3 (template in Appendix A) is the policy an operator would read when land search slows down at nine in the morning. Its main row, 20 workers per route, comes from Part C: with that limit the other two routes lost 0.0% of their requests, where a shared pool lost about three quarters. Do not copy the 20. Multiply each of your own routes' requests a second by its seconds per request, add headroom, and enter that.

**Table 25.3.** Route policy record for the e-services gateway

| Decision | Setting | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Isolation | A bulkhead of 20 workers on each route | Business registration and permits lose 0.0% when land search takes 5 s (from the lab, Part C) | A route's rate times latency passes its limit |
| Land search limit | Sized from rate times latency, with headroom | 50 requests a second at 0.5 s need 25 workers, and a limit of 20 rejected 26.5% (from the lab) | Land search latency changes |
| Dashboard calls | In parallel, one timeout per service at its own p99 | Median 174 ms against 355 ms in sequence; 3.03% incomplete against 13.81% at 300 ms for all (from the extensions) | A service's p99 moves |
| Rate limits | Counters in a shared store | Two instances with their own buckets let 618 requests through against 309 (from the extensions) | The store becomes the bottleneck |
| Key rotation | Accept old and new keys for an overlap | 812 of 4,000 requests rejected without an overlap, none with one (from the extensions) | Clients cannot update inside the overlap |

## 25.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Last checked.* December 2026. Gateway products differ in the features listed below, so read the documentation of the version you run.

*Production realities.* Real gateways add API versioning, request and response transformation, quotas per plan, developer portals, mutual TLS between gateway and services, and canary routing. Most teams adopt a product rather than write one; the lab shows what to ask of it. Keep gateway configuration in version control and review changes as code.

*Review checklist.*

- Does every request get an ID that every service logs?
- Is each caller authenticated once, with the identity passed in a header clients cannot set?
- Is each route's limit sized from its rate times its latency?
- Is every downstream call given a timeout set from that service's p99?
- Are rate-limit counters shared between instances?
- Do key rotations overlap?
- Are there at least two gateway instances in more than one zone?
- Is business logic kept out of the gateway?

*Failure stories.* Nygard's book describes outages in which one slow integration point used up the shared threads of a larger system, which is the pattern that bulkheads and timeouts exist to stop. Source: Michael Nygard, *Release It!*, second edition, 2018; its details were checked in December 2026, but the passage was not read again.

*Further reading.* Chris Richardson, *Microservices Patterns*, Manning, 2018, on the API gateway pattern.

## 25.11 Summary: One door does the shared work once, and each route keeps its own limit

- A gateway is one door: request IDs, authentication, rate limits, routing and metrics, done once.
- Aggregate in parallel, with a timeout per service set from that service's p99.
- Give each route a bulkhead sized from rate times latency, so one slow service hurts only itself.
- Run several instances, keep shared state shared, and keep business logic out.

Further reading: Sam Newman, *Building Microservices*, second edition, O'Reilly, 2021, the chapters on communication styles and resilience. Michael Nygard, *Release It!*, second edition, Pragmatic Bookshelf, 2018, on bulkheads and timeouts.
