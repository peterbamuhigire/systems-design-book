# Chapter 25 answer key: API gateway

## Lab steps

- **Step 2.** Of 9,000 requests: 5,987 routed to a service, 200 rejected with 401 (no key or a forged key), 2,706 with 429 (over the client's rate limit) and 107 with 404 (no route). Every request got its own ID, 9,000 in all. Served: business registration 1,899, land search 1,884, permits 2,204.
- **Step 3.** Nearly all the 429s are client-07's retry loop: 3,000 requests in a minute at 50 a second against a limit of 5 a second with a burst of 10, so it gets about 310 through. The back ends never see the rest.
- **Step 4.** Calling the three services one after another, the dashboard takes 355 ms at p50 and 835 ms at p99. In parallel, 174 ms and 603 ms: the slowest call, not the sum. With a 300 ms timeout per service, p99 falls to 300 ms, but 13.81% of dashboards come back incomplete.
- **Step 5.** With `--timeout 600`, p99 is 600 ms and 1.02% of dashboards are incomplete: the timeout must sit above the slowest service's p99 (land search, about 600 ms) or it cuts off normal responses.
- **Step 6.** With land search slowed to 5 s and one shared pool of 60 workers, the gateway rejects 77.9% of business registration, 76.3% of land search and 74.1% of permit requests: one slow service takes every worker. With at most 20 workers per route, business registration and permits lose 0.0% and only land search suffers (92.1% rejected). With `--route-limit 40` land search gets more workers but still loses 84.2%; the others still lose nothing.
- **Step 7.** With `--slow-ms 500` the shared pool rejects nothing, but a limit of 20 per route rejects 26.5% of land search: 50 requests a second each holding a worker for 0.5 s need 25 workers (Little's Law, Chapter 2). Size each bulkhead from rate times latency, with headroom.

## Recall

1. One entry point that authenticates, rate-limits, routes, adds request IDs, terminates TLS, transforms and aggregates responses, and records metrics, so each service does not reimplement them.
2. A bulkhead gives each route its own limit of workers or connections, so a slow back end exhausts only its own share and the other routes keep working.
3. It becomes a single point of failure and a bottleneck, adds a network hop and latency, and tempts teams to put business logic in it. Run several instances, keep it thin, and keep shared state (such as rate-limit counters) in a shared store.

## Apply

4. Workers in use = rate × latency = 40 × 0.25 = 10 (Little's Law). With half again as much headroom the limit is 10 × 1.5 = 15. The common wrong answer is a limit of 40, which counts one worker per request in each second; a worker is held only for the 0.25 seconds each request takes.

## Extend the lab

5. Measured with `python -m solutions.ch25_api_gateway.extensions`: setting each service's timeout at its own p99 (business registration 200 ms, land search 592 ms, permits 322 ms) gives the dashboard p50 174 ms, p99 592 ms, and 3.03% incomplete, against 13.81% with one 300 ms timeout for all three: about 1 in 100 for each of three services.
6. Measured: if the signing key changes at t = 300 s and clients pick up the new key at random over the next 5 minutes, a gateway that accepts only the new key from the switch rejects 812 of 4,000 requests. Accepting both keys until every client has moved rejects none.
7. Measured: client-07's 3,000-request loop gets 309 requests through one gateway, and 618 through two gateway instances behind round robin, because each instance keeps its own buckets: two instances double the limit. Keep rate-limit counters in a shared store, or divide each instance's limit by the number of instances.

## Diagnose

8. One pool means one slow route can take every worker: at, say, 40 requests a second and 5 s each, the slow route alone asks for 200 workers, so the cheap route queues behind it. Give each route its own bulkhead (a worker limit near rate times time, plus headroom) and a timeout near that service's p99, so the slow registry fails fast and the others keep their workers.

9. First flaw: the rename leaked to callers; an adapter in the gateway should map `tax_id` to `taxpayer_number`, so the old client keeps working until it is retired. Second flaw: the penalty exemption is a business rule; it belongs in the tax service, where its owners can test it, and not in the gateway, where every team must change it. The adapter renames and reshapes; it never decides.

## Interview question

10. Put a gateway tier (at least two instances, in more than one zone) in front of the e-services. It terminates TLS, authenticates each calling system with keys or signed tokens, rate-limits per client from a shared counter store, adds a request ID that every service logs, and routes by path to each ministry's service. Give each route a timeout set from that service's p99 and a bulkhead sized from its rate times its latency, so one slow registry cannot take down the others. Build the citizen dashboard as a parallel fan-out with per-service timeouts and partial results clearly marked. Keep business rules out of the gateway. Rotate keys with an overlap period. Watch per-route latency, errors, 429s and rejections.

## Write your own

11. A good answer converts rate and time to the same unit, adds headroom before rounding up, and tests the limits against one slow service.

    Sample: a clinic reception handles 30 registrations an hour at 4 minutes, 12 insurance checks at 10 minutes and 20 result collections at 1.5 minutes. In hours, they keep 30 × 4 / 60 = 2, 12 × 10 / 60 = 2 and 20 × 1.5 / 60 = 0.5 staff busy. With half as much again for headroom, the limits are 3, 3 and 1. When the insurer's line slows to 30 minutes a check, that service wants 6 staff but is held at 3, and the other two carry on.

    The common mistake is to multiply 30 an hour by 4 minutes and get 120 staff.
