---
title: "Fault tolerance"
description: "Retries turned a three-second blip into a long outage. Choose retry, breaker and redundancy policies and measure their cost, then test it in a lab."
chapter: 11
part: 1
needs: [2, 9]
read_minutes: 120
lab_minutes: 90
updated: 2026-12-23
---

*Needs: [Chapter 2](ch:2) (load and waiting); [Chapter 9](ch:9) (queues and timeouts). You will meet: fault, failure, exponential backoff, jitter, circuit breaker, redundancy. Time: about 2 hours to read, 1.5 hours for the lab.*

![A door in the front of an office has opened only part of the way and an attendant holds up a hand in the gap. People press in from both sides and from the front, two with phones in their hands, and nobody can pass.](../images/ch11-opening.svg)

**Opening picture.** Everybody turned away has come back at once, so nobody gets through. Apps that all try again together do the same to a database.

## 11.1 The problem: Retries turned a three-second blip into a long outage

The ledger database behind a mobile-money agent app fails over to its standby, and for three seconds every query fails. Every agent's app was written to be resilient: on error, retry. Within a second the failing database is receiving four times its normal traffic: every original request plus three retries. When it comes back it must serve that crowd as well. It slows down, more requests time out, and those retry too. A three-second blip has become a long outage.

A retry can rescue a request, and thousands of retries can turn a small failure into a large one. What does each protection (retry strategies, circuit breakers and redundancy) save, and what does it cost?

## 11.2 Learning goals: Choose retry, breaker and redundancy policies and measure their cost

By the end of this chapter you will be able to:

- explain how retries amplify load, and how they can keep a recovered system overloaded;
- implement exponential backoff with jitter, and explain what jitter is for;
- implement a circuit breaker with closed, open and half-open states;
- compute the availability of redundant replicas, and explain why shared failures cap it;
- measure load, lost requests and recovery time for five retry policies.

## 11.3 Core ideas: Retries amplify load, so add backoff, jitter and a breaker, and count failure domains

A **fault** is one component misbehaving: a crashed process, a dropped packet, a slow disk. A **failure** is the system as a whole not doing its job. Fault tolerance keeps faults from becoming failures, by retrying, isolating, or having a spare.

*Retries amplify load.* If each request is retried up to r times and the dependency fails every attempt, the dependency receives up to (r + 1) times its normal traffic. This happens when it is least able to cope. Retries at several layers multiply: 3 retries in the app, 3 in a library and 3 in a proxy can turn 1 request into 64 attempts.

**Exponential backoff** waits before each retry and doubles the wait each time: 0.5 s, 1 s, 2 s. Spreading retries over time gives a struggling dependency room to recover, and gives a short outage time to end before the last retry.

**Jitter** is randomness added to the wait. If many clients fail at the same moment (a restart, a network blip), plain backoff makes them all retry at the same moment too, in waves. *Full jitter* picks a random wait between 0 and the backoff value, so that retries spread out instead of arriving together. The lab in this chapter draws from 0 to twice the backoff value. Its waits then have the same mean as plain backoff, so the comparison shows the effect of the spread alone.

*Retry only what is safe.* Retry timeouts and 503s on idempotent operations ([Chapter 6](ch:6)). Do not retry 400s or 422s; they will fail again. Honour 429's Retry-After ([Chapter 5](ch:5)).

A **circuit breaker** wraps calls to a dependency and watches their outcomes. It has three states:

- *Closed:* calls pass through. If too many fail recently (say over half of at least 20 calls in the last second), the breaker *trips*.
- *Open:* every call fails immediately, without touching the dependency, for a cool-down period (2 s here). Users get a fast error or a fallback instead of a slow one, and the dependency gets a rest.
- *Half-open:* after the cool-down, one probe call goes through. If it succeeds, the breaker closes; if it fails, it opens again.

A call refused by an open breaker must not be retried by the client. Otherwise the retries pile up and hit the dependency the moment the breaker closes, trip it again, and the cycle never ends. The lab first got this wrong and never recovered; section 11.7 shows the fix.

**Redundancy** means keeping spare replicas. If one replica is down a fraction p of the time, independently, then n replicas are all down a fraction pⁿ of the time:

$$
A_n = 1 - p^n
$$

The word *independently* carries the weight. Replicas that share a power supply, a network, a region or a deploy pipeline can fail together. If a shared fault takes everything down a fraction s of the time, availability can never exceed 1 − s, however many replicas you add.

Figure 11.1 shows the breaker with the lab's thresholds. Notice that the only way back to closed is through one successful probe.

![Three states, each drawn as a switch between the app and the database. Closed: the switch is shut and calls pass. When over half of at least 20 calls in the last second fail, it trips to open: the switch is up and every call fails at once. After 2 seconds it moves to half-open, where exactly one probe goes through. If the probe succeeds, the breaker returns to closed; if it fails, it goes back to open.](../images/ch11-figure-11-1.svg)

**Figure 11.1.** A breaker fails fast while open and lets one probe test recovery. While the switch is open, calls fail at once and the database is left alone to recover. Source: section 11.3.

*Takeaway.* Retry with backoff and jitter, trip a breaker when most calls fail, and count shared failures, because they cap what extra replicas can buy.

## 11.4 Worked example: A third replica adds almost nothing once a shared failure dominates

Each replica is down 2% of the time.

1. *One replica.* Availability is 1 − 0.02 = 98%.
2. *Two.* Service fails only if both are down: 1 − 0.02² = 99.96%.
3. *Three.* 1 − 0.02³ = 99.9992%.
4. *Shared failure.* Add a 0.5% fault that takes all replicas down together, and the gain stops near 99.5%.

Compare the two right-hand columns of Table 11.1 row by row.

**Table 11.1.** Availability of one, two and three replicas with and without a shared failure

| Replicas | Independent failures only | With a 0.5% shared failure |
| --- | --- | --- |
| 1 | 98.0% | about 97.5% |
| 2 | 1 − 0.02² = 99.96% | about 99.46% |
| 3 | 1 − 0.02³ = 99.9992% | about 99.50% |

Going from 2 to 3 replicas buys almost nothing once the shared failure dominates. The next gain comes from removing the shared failure (separate regions, staged deploys), not from more copies.

*Retry amplification.* New traffic is 80 requests a second and the database fails for 3 seconds. With 3 immediate retries, every new request makes 4 attempts during the outage: up to 320 attempts a second on a server built for 100.

*Try it with.* Each replica is down 5% of the time. What is the availability of two replicas, with no shared failure?

## 11.5 Trade-offs: Every protection buys safety with load, errors or cost

- *Retries trade load for success.* Backoff with jitter wins back requests only when the outage ends before the last retry, and pays for them with extra load afterwards. Cap the extra load with a *retry budget*: retries may add at most 10% to normal traffic. In a full outage the budget gives up most retries, so more requests are lost.
- *Breakers trade errors for protection.* An open breaker gives users fast errors, so more requests fail outright, but it keeps a struggling dependency from being buried. It earns its place when outages outlast your retries, and more so with a fallback (a cached result, a default).
- *Timeouts come first.* Without a timeout, a slow dependency holds your threads until you run out. Every network call needs one, shorter than the caller's own deadline.
- *Keep the control path apart from the data path.* A service that hands out configuration, leaders or routes is the control path; the requests it helps route are the data path. Let the data path keep working from its last known answer when the control path is down, as a till keeps selling when the head office is unreachable.
- *Redundancy needs independence.* Spread replicas across failure domains: racks, zones, regions. Each step costs more and protects against a rarer, larger fault.

## 11.6 Common mistakes: Five ways fault tolerance causes outages

- *Retrying at every layer.* Pick one layer to retry, usually the one closest to the user, and make the others fail fast.
- *Backoff without jitter* for clients that fail together.
- *Retrying fast failures* from an open breaker.
- *Counting replicas instead of failure domains.* Three replicas in one rack are one replica during a rack power failure.
- *No retry limit.* Infinite retries turn every outage into a permanent overload.

## 11.7 The lab: Compare retry storms, jitter, circuit breakers and redundancy

*Goal.* Simulate a 3-second database outage under five client policies (no retry, immediate retry, exponential backoff, backoff with jitter, and a circuit breaker). Measure peak load, calls that reached the failing database, lost requests and recovery time. Then measure the availability of redundant replicas with and without a shared failure.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch11_fault_tolerance/retry_lab.py` in the companion repository. Time moves in 0.1-second steps. The server processes up to 100 requests a second; clients send 80 new requests a second; every call between t = 10 s and t = 13 s fails. Each request may be retried up to 3 times. A request is "lost" when its last attempt fails.

The retry delays:

```python
def policy_delay(name, attempt, rng):
    if name == "immediate":
        return TICK
    base = 0.5 * 2 ** (attempt - 1)          # 0.5 s, 1 s, 2 s
    if name == "backoff":
        return base
    if name in ("backoff+jitter", "breaker"):
        return rng.uniform(0, base * 2)      # jitter: the mean wait is still base
```

The circuit breaker:

```python
class Breaker:
    def __init__(self, open_for=2.0):
        self.state, self.open_for = "closed", open_for
        self.opened_at = 0.0
        self.recent = collections.deque()        # (time, ok)
        self.probe_in_flight = False

    def allow(self, t):
        if self.state == "open" and t - self.opened_at >= self.open_for:
            self.state, self.probe_in_flight = "half-open", False
        if self.state == "closed":
            return True
        if self.state == "half-open" and not self.probe_in_flight:
            self.probe_in_flight = True          # exactly one probe
            return True
        return False

    def record(self, t, ok):
        if self.state == "half-open":
            if ok:
                self.state = "closed"
                self.recent.clear()
            else:
                self.state, self.opened_at = "open", t
            return
        self.recent.append((t, ok))
        while self.recent and self.recent[0][0] <= t - 1.0:
            self.recent.popleft()
        fails = sum(not k for _, k in self.recent)
        if len(self.recent) >= 20 and fails / len(self.recent) > 0.5:
            self.state, self.opened_at = "open", t
```

In the simulation loop, a call refused by the breaker is counted as lost straight away and is not retried:

```python
elif policy != "none" and tries < MAX_RETRIES and not fast_fail:
    due = s + max(1, round(policy_delay(policy, tries + 1, rng) / TICK))
    pending[due].append(tries + 1)
```

*A note from writing this lab.* The first version did retry fast failures. Its breaker tripped at 10.4 s and then reopened every 2 seconds until the end of the run, long after the database had recovered: each time it closed, the retries it had held back arrived together, overloaded the server and tripped it again.

*Steps.*

1. Run `python -m labs.ch11_fault_tolerance.retry_lab`.
2. Explain why immediate retries reach a peak of exactly 320 a second, and why they save almost no requests.
3. Compare backoff with and without jitter. Which loses fewer requests? Did jitter lower the peak? Explain why not in this scenario (look at when each client's first failure happens).
4. Make the failures synchronised: add `--burst 300`, so that 300 extra requests arrive and fail together at t = 10 s (a connection-pool reset). Compare the busiest 0.1-second tick after the burst with and without jitter.
5. Predict what happens if the client retries calls that the open breaker refused. Describe the cycle and say why it never ends.
6. Make the outage 30 seconds: add `--outage 30`. Which policy now loses the fewest requests, and which protects the database best?

*Results to expect.* Table 11.2 and Table 11.3 give the results.

**Table 11.2.** Lab results: retry, backoff, jitter and circuit breaker policies

| Policy | Peak load (per second) | Calls during the outage | Requests lost | Recovered after |
| --- | --- | --- | --- | --- |
| No retry | 80 | 240 | 240 | 0 s |
| Immediate retry | 320 | 912 | 234 | 1 s |
| Backoff | 240 | 560 | 170 | 4 s |
| Backoff with jitter | 246 | 575 | 140 | 5 s |
| Circuit breaker | 80 | 42 | 352 | 2 s |

The server's capacity is 100 a second and new traffic is 80 a second, 4,800 requests in total. "Recovered after" is the first full second after the outage in which 99% of calls succeed.

**Table 11.3.** Lab results: replica availability with independent and shared failure

| Replicas (each down 2%) | Independent | With 0.5% shared failure |
| --- | --- | --- |
| 1 | 98.03% | 97.52% |
| 2 | 99.96% | 99.46% |
| 3 | 99.9995% | 99.50% |

The independent figures in Table 11.3 differ slightly from Table 11.1 because the lab draws failures at random.

Immediate retries quadrupled the load and saved only 6 requests, because all three retries fell inside the 3-second outage. Backoff saved more by retrying after the outage ended, but its delayed retries landed on a server already busy with new traffic, pushing load above capacity and delaying full recovery to 4 to 5 seconds. Jitter saved a further 30 requests. The breaker sent only 42 calls to the failing database instead of 240 to 912, and recovered in 2 seconds, at the cost of the most lost requests: users got fast errors. No single policy wins every column. Production systems combine them: jittered backoff with a retry budget, behind a breaker. Figure 11.2 plots the load each policy puts on the database through the outage, with time in seconds across and calls a second up.

![Five small bar charts, one under another, of calls reaching the database in each second from 8 to 20 seconds. All use the same scale. The outage, 10 to 13 seconds, is shaded, and a dashed line marks the capacity of 100 calls a second. Peak load: no retry 80, immediate retry 320, backoff 240, backoff with jitter 246, circuit breaker 80. Bars above capacity are hatched. During the outage the breaker lets through 41, 0 and 1 calls a second. Backoff, with or without jitter, stays above capacity from second 10 to second 16.](../images/ch11-figure-11-2.svg)

**Figure 11.2.** Load on the database each second through the outage, for five retry policies. Bars above the dashed line are more than the database can carry, and of the four policies that retry or react, only the breaker stays below it. Source: lab ch11_fault_tolerance, `python -m labs.ch11_fault_tolerance.retry_lab`.

*When your result differs.* The outage is scripted and the jitter is seeded, so the table must match exactly. If plain backoff shows no wave of retries, check that all clients start their delay at the same moment.

*Limits of the lab.* It models one dependency and identical clients in one process. Real outages have mixed clients, partial failures and dependencies that fail one behind another.

*Check your work.*

- [ ] My table matches.
- [ ] I can explain each policy's "requests lost" in one sentence.
- [ ] In step 4 I saw plain backoff send its retries back as one wave of over 300 calls in a single tick, and jitter spread them to under 70 per tick.
- [ ] In step 5 I explained why a breaker whose refusals are retried never recovers.
- [ ] My redundancy numbers stop improving after 2 replicas when the shared failure is on.

## 11.8 Exercises: Recall the ideas, compute availability, extend the lab

The answers are under Chapter 11 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. A request passes through 3 layers, each retrying up to 2 times. In the worst case, how many attempts reach the bottom service?
2. What problem does jitter solve that backoff alone does not?
3. Why must a half-open breaker allow only a few probe calls?

*Apply*

4. Each replica is down 5% of the time, independently. Find the availability of two replicas. A shared failure takes both down 1% of the time as well: what is the ceiling, and what is the availability of two replicas?

*Extend the lab*

5. Add a retry budget: retries may not exceed 10% of new requests in the last second. Compare load and lost requests with plain backoff with jitter.
6. Add a fallback to the breaker: when open, serve a cached answer that is good enough for 70% of requests. How many requests are lost now?
7. Model a dependency that slows down under load instead of failing: latency grows as in [Chapter 2](ch:2), and calls time out after 200 ms. Show a retry storm keeping it overloaded after the trigger is gone (a metastable failure).

*Diagnose*

8. A service runs three replicas, each 99% available and failing independently, behind one load balancer that is 99.5% available. The team says: "Three replicas give 99.9999%, so that is what we promise." Find the error and compute the availability a customer can expect.

*Interview question*

9. "Our prepaid-electricity service calls a mobile-money operator's API that occasionally has 30-second outages. Design the client side: timeouts, retries, circuit breaking and what the user sees. How do you avoid debiting a customer twice?"

*Write your own*

10. Your clinic, farm or business needs one supply, such as power, water or internet. Estimate how often it and a backup are down. Calculate the availability of the main supply, of the pair, and of the pair with one shared failure. Decide what to fix first.

## 11.9 Design record: A fault-tolerance decision record for the ledger client

No policy in the lab won every column, so the ledger client combines several, and each one costs something. Table 11.4, a **decision record** (template in Appendix A), sets the price beside the gain: jittered retries cut lost requests from 240 to 140, and the breaker cuts calls to the failing database to 42 but fails more users fast.

**Table 11.4.** Fault-tolerance decision record for the ledger client

| Decision | Choice | Reason | Revisit when |
| --- | --- | --- | --- |
| Timeout | On every call, shorter than the caller's deadline | A slow dependency must not hold threads | Calls often finish just after the timeout |
| Retries | Up to 3, exponential backoff with jitter, in one layer only | From the lab, 140 requests lost against 240 with no retry | A dependency is down for longer than the retries last |
| Retry budget | Retries add at most 10% to normal traffic (assumption) | Caps the load added after an outage, at the price of more lost requests | Capacity changes |
| Circuit breaker | Trip when over half of at least 20 calls in a second fail; open 2 s; refused calls are not retried | From the lab, 42 calls reached the failing database instead of 240 to 912 | Fast errors cost more than slow ones |
| Replicas | Two, in separate zones | From the lab, 99.96% independent and 99.46% with a 0.5% shared failure | The shared failure is removed |
| Fallback | Show the last known balance, marked stale (assumption) | Users prefer a flagged old answer to an error | The ledger is the only source of truth for a decision |

The 2 seconds, the 20 calls and the 3 retries suit a three-second failover. Put the length of your own usual outage into the lab with `--outage`, and write down the shared failure that could take both your replicas away.

## 11.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Marc Brooker's article in the Amazon Builders' Library, "Timeouts, retries and backoff with jitter", argues for jitter on every retry and for retrying at one layer only. Google's *Site Reliability Engineering* book describes retry budgets in its chapter on cascading failures. Michael Nygard's *Release It!* made the circuit breaker a common pattern, and Martin Fowler's short article describes the same three states used here.

*Review checklist.*

- Does every network call have a timeout shorter than its caller's deadline?
- Do retries happen in one layer only?
- Is there backoff with jitter and a retry cap?
- Is there a retry budget for the whole client?
- Are refused calls from an open breaker left unretried?
- Are replicas spread across failure domains, not only counted?
- Is there a fallback for when the breaker is open?

*Failure stories.* The chapter's own story, a three-second failover that became a long outage, is built for this book from the pattern the sources describe, not from one named incident. The sources in this section were cited from memory of the named documents and were not reopened for this edition (December 2026).

*Further reading.* Marc Brooker, "Timeouts, retries and backoff with jitter", Amazon Builders' Library. Betsy Beyer et al., *Site Reliability Engineering*, O'Reilly, 2016, the chapter on cascading failures. Michael Nygard, *Release It!*, Pragmatic Bookshelf, 2nd edition, 2018.

## 11.11 Summary: Retry with backoff and jitter, trip a breaker and remove shared failures

- Retries multiply load on a failing dependency; limit them, back off, and add jitter.
- Retry only idempotent operations and only retryable errors.
- Circuit breakers fail fast to protect a dependency; fast failures must not be retried.
- Redundancy multiplies availability only for independent failures; shared failures set the ceiling.
- Measure the trade-offs: requests saved, load added and recovery time pull in different directions.

Further reading: Marc Brooker, "Exponential Backoff and Jitter", Amazon Web Services (AWS) Architecture Blog, 2015. Michael Nygard, *Release It!*, second edition, Pragmatic Bookshelf, 2018. Nathan Bronson et al., "Metastable Failures in Distributed Systems", HotOS, 2021.
