# Chapter 30 answer key: Microservices architecture

## Lab steps

- **Step 2.** Of 3,600 calls, 151 go to the dead instance and fail, over 30.0 seconds. The callers' cache sets it here: they copied the list just as weather-2 crashed and kept it for 30 s, long after the registry dropped the instance at 11.4 s. The TTL adds to the cache when callers refresh just before the registry drops the instance. In the worst case the calls then go on for 15 + 30 = 45 s.
- **Step 3.** With `--retry`, no call fails: a call to the dead instance fails fast (connection refused) and is retried on the next instance. 201 calls still reach the dead instance first.
- **Step 4.** With `--ttl 6 --cache 5`, 27 calls fail over 5.2 seconds.
- **Step 5.** One required service up 99.5%: 99.50% of advice requests succeed; three required: 98.51%; three required and three optional, all needed: 97.04%, or 98.51% with fallbacks for the optional ones; eight required: 96.07%. Availability multiplies along a chain of synchronous calls.

## Recall

1. Each instance registers its address and sends heartbeats; the registry removes instances that miss heartbeats for the TTL; callers look up healthy instances (client-side discovery) or call a load balancer that does (server-side discovery).
2. Failure isolation keeps one service's failure from spreading: timeouts, retries on another instance, circuit breakers (Chapter 11), bulkheads (Chapter 25), and fallbacks for optional data.
3. Every network call can fail or be slow, data is split across services (no joins, no shared transactions), and operations multiply: deployment, monitoring and tracing (Chapter 8) for each service.

## Apply

4. Availability multiplies: 0.999 x 0.999 x 0.999 x 0.999 x 0.999 = 0.999^5 = 99.50%. The common wrong answer is 99.9%, which treats the chain as no weaker than one service; five services at 99.9% lose about half a point.
5. The app's four calls cost 4 × (400 + 30) = 1,720 ms. The coarse endpoint costs 400 + 4 × (15 + 30) = 580 ms. The common wrong answer counts the phone's round trip once for the chatty app; each call pays it again, and 3G is where it is largest.

## Extend the lab

6. Measured with `python -m solutions.ch30_microservices.extensions`: TTL 15 s and cache 30 s gives 151 failed calls over 30.0 s; cache 5 s, 78 over 15.4 s; TTL 6 s and cache 5 s, 27 over 5.2 s; TTL 6 s with no cache, 12 over 2.2 s. Detection time plus cache time sets how long callers hit a dead instance.
7. Measured: eight required services each up 99.5% give 96.07%; each up 99.9%, 99.20%. Making every service more reliable helps, but so does removing services from the synchronous path.
8. Measured, with 5% of heartbeats lost: a TTL of 6 s (just over one heartbeat) wrongly drops a healthy instance 129 times in an hour (556 s in all), against 7 times at 11 s and once at 16 s. A real crash then costs 27, 52 and 78 failed calls. Set the TTL to two or three heartbeat intervals and retry fast failures on another instance.

## Diagnose

9. One late or lost heartbeat is enough to expire a TTL that equals the interval, so healthy instances are dropped (exercise 8 counts 129 wrong drops an hour at a 6 s TTL with 5% of heartbeats lost). Set the TTL to two or three heartbeat intervals and retry a fast failure on another instance, accepting a slightly longer window of calls to a dead instance.

## Interview question

10. Split the advisory platform by what changes and scales independently: farmer profiles, weather, soil data, market prices, the advice engine, SMS delivery. Instances register with a registry and send heartbeats; callers cache the list briefly and retry a failed call on another instance. The advice request needs only the profile, weather and soil data synchronously; market prices, the pest photo and the officer's notes are optional, behind short timeouts with cached fallbacks, and the SMS goes out through a queue (Chapter 26). Each service owns its data; changes others need are published as events (Chapter 27). Trace requests across services and watch each dependency's error rate. Start with fewer, larger services, and split only when a team or a load needs it.

## Write your own

11. A good answer has a list of what is truly required, the availabilities multiplied together, and a second result in which the fallback has taken one item off the required list.

   Sample: lunch needs the cook (98 days in 100), piped water (95) and gas (97). 0.98 x 0.95 x 0.97 = 0.903, so lunch fails on about 10 days in 100. A filled water tank covers the dry days, so water is no longer required: 0.98 x 0.97 = 0.951, about 5 failures in 100.

   The common mistake is to take the weakest item, 95%, as the answer. Another is to multiply items that fail together, such as two machines on one power line.
