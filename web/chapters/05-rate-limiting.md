---
title: "Rate limiting"
description: "One school's burst crowded out the others at a boundary. Implement five limiters and choose one for the traffic, then test it in a lab you run yourself."
chapter: 5
part: 1
needs: [2, 4]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter 2](ch:2) (latency and throughput limits); [Chapter 4](ch:4) (a read then a write loses updates). You will meet: rate limiting, quota, spike arrest, fixed window counter, sliding log, sliding window counter, token bucket, leaky bucket. Time: about 1.5 hours to read, 1 hour for the lab.*

![A guard stands at a narrow gate in a wall. Children in pale blue uniforms crowd through the gap, while three children from another school, in maroon, wait at the side behind the raised hand of the guard.](../images/ch05-opening.svg)

**Opening picture.** One school pours through the narrow gate at once. The others are held at the side, though the gate was meant to be shared fairly.

## 5.1 The problem: One school's burst crowded out the others at a boundary

A bulk short message service (SMS) gateway lets schools send fee reminders to parents, and limits each school to 10 messages a second so that one school cannot crowd out the rest. The team implements it the obvious way: count messages per calendar second, and reset the count when the second changes. A school's batch job sends 10 messages at 12:00:00.95 and 10 more at 12:00:01.05. All 20 are accepted within a tenth of a second, double the promised rate.

Rate limiting protects a service from overload, enforces fair use between customers, and controls cost. Which algorithm keeps the promised rate at a boundary? This chapter sends exactly this burst through the five standard ones.

## 5.2 Learning goals: Implement five limiters and choose one for the traffic

By the end of this chapter you will be able to:

- explain why services rate-limit, and where in a system the limiter sits;
- implement fixed window, sliding log, sliding window counter, token bucket and leaky bucket;
- predict how each behaves at a window boundary;
- choose an algorithm from the trade-off between accuracy, memory and burst tolerance;
- describe the response a limited client should receive and how it should react.

## 5.3 Core ideas: Five algorithms enforce one limit and differ in memory and strictness

**Rate limiting** caps how many requests a client may make in a span of time. Every algorithm below enforces "L requests per window W". They differ in what they remember and how strictly they hold the line.

Three kinds of limit work on two time scales. A **quota** caps total use over a long span, such as 100,000 checks a month. A rate limit caps requests per second or minute. **Spike arrest** caps a short burst, such as 50 requests in any 100 milliseconds, so a sudden crowd cannot reach the backend while the rate and the quota both still look fine. An unstructured supplementary service data (USSD) gateway for a national ID check needs all three on the day exam results are announced: a monthly quota for each partner, a rate for each partner, and a spike cap for the first minute, when every parent checks at once. The algorithms below enforce the rate and, with a small window, the spike cap.

**Fixed window counter.** Divide time into windows (each whole second), count requests in the current window, reject when the count reaches L. One integer per client. Its flaw is the boundary: L requests at the end of one window and L at the start of the next are 2L in a very short span.

**Sliding log.** Keep the timestamp of every accepted request. To decide, drop timestamps older than W and compare the count with L. Exact for any span of length W, but memory grows with L per client: a limit of 10,000 an hour stores up to 10,000 timestamps per client.

**Sliding window counter.** Keep only two counters: the current and the previous fixed window. Estimate the count in the last W seconds by weighting the previous window by how much of it still overlaps:

$$
\text{estimate} = \text{previous} \times (1 - f) + \text{current}
$$

where f is how far we are into the current window (0 to 1). It assumes the previous window's requests were spread evenly.

**Token bucket.** A bucket holds up to B tokens and refills at L/W tokens per second. Each request takes one token; with no token, it is rejected. A full bucket allows a burst of B at once, then the long-run rate settles at L/W. Storage is two numbers: tokens and the last refill time. Amazon Web Services (AWS) API Gateway, for example, throttles with a token bucket: its "rate" setting is the refill rate and its "burst" setting is the bucket's capacity.

**Leaky bucket.** Requests join a queue of size B that drains at a constant L/W per second. The queue absorbs bursts, and the backend sees a perfectly steady rate, at the cost of added delay for queued requests. With a queue of zero it becomes a strict spacer: at most one request every W/L seconds.

*Where limiters sit.* Usually in the API gateway ([Chapter 25](ch:25)) or a shared store such as Redis, so every server sees the same counts. A limiter on each server separately allows L times the number of servers. [Chapter 37](ch:37) builds a distributed limiter.

*What the client sees.* Hypertext Transfer Protocol (HTTP) 429 Too Many Requests with a `Retry-After` header. Well-behaved clients wait that long, with a random extra delay ([Chapter 11](ch:11)). Many APIs also send `RateLimit-Limit` and `RateLimit-Remaining` so clients can slow down before they reach the limit.

Figure 5.1 shows why a token bucket has two settings to choose. The capacity B decides the largest burst, and the refill rate decides the long-run limit.

![A bucket with round tokens in it stands above the limiter. An arrow into the top of the bucket is the refill, L/W tokens a second; the bucket holds B tokens at most. A client sends a request to the limiter, which asks whether a token is left. If yes, it takes one token from the bucket and passes the request on to the service. If no, it sends the client the reply 429 and the request goes no further.](../images/ch05-figure-5-1.svg)

**Figure 5.1.** Token bucket with refill, take, allow and reject. A request that finds no token gets a 429 and never reaches the service. Source: section 5.3.

*Takeaway.* Every limiter trades memory for strictness. Pick the algorithm by how much of a burst you can bear at the boundary.

## 5.4 Worked example: Only the fixed window lets twenty requests through in a tenth of a second

Limit: 10 per second. Ten requests arrive at 0.95 s and ten more at 1.05 s.

1. *Fixed window.* The count resets at 1.0 s, so all 20 pass.
2. *Sliding log.* It still holds ten timestamps from the last second, so none of the second ten pass.
3. *Buckets and counter.* By 1.05 s each has room for one more request, so one more passes.

Table 5.1 gives the state that each algorithm holds when the second ten arrive.

**Table 5.1.** Five algorithms at a window boundary

| Algorithm | Accepted at 0.95 s | Accepted at 1.05 s | Why |
| --- | --- | --- | --- |
| Fixed window | 10 | 10 | 1.05 s is a new window; the count resets to 0 |
| Sliding log | 10 | 0 | All 10 earlier timestamps are within the last second |
| Sliding window counter | 10 | 1 | At 1.05 s, f = 0.05: estimate = 10 × 0.95 + 0 = 9.5, so one more fits |
| Token bucket (B = 10) | 10 | 1 | 0.1 s of refill at 10/s gives 1 token |
| Leaky bucket (queue 10) | 10 queued | 1 queued | One request has drained by 1.05 s, freeing one place |

Only the fixed window lets 20 requests through in 0.1 s. The other four stay at or near the limit.

*Try it with.* Move the second burst to 1.5 s. How many of its ten does the sliding log accept?

## 5.5 Trade-offs: No algorithm wins on every column, so choose by the failure that matters

In Table 5.2, only the sliding log is exact without adding delay, and it pays for that with the most memory.

**Table 5.2.** Five algorithms compared on memory, accuracy, bursts and delay

| Algorithm | Memory per client | Accuracy at boundaries | Allows bursts | Adds delay |
| --- | --- | --- | --- | --- |
| Fixed window | 1 counter | Poor: up to 2L | Yes, at boundaries | No |
| Sliding log | Up to L timestamps | Exact | No | No |
| Sliding window counter | 2 counters | Close | Slightly | No |
| Token bucket | 2 numbers | Up to B plus the refill | Yes, up to B, by design | No |
| Leaky bucket | Queue of B | Exact output rate | Absorbed in the queue | Yes |

- *Token bucket* is the usual default for public APIs: it is cheap, and it lets a client that has been idle send a short burst. Avoid it when the service behind cannot take that burst.
- *Sliding window counter* suits per-minute or per-hour quotas when a sliding log would hold too many timestamps.
- *Leaky bucket* fits when the downstream needs a steady rate, such as handing messages to a mobile network's SMS centre that throttles you.
- *Fixed window* is the simplest. Accept it only when a brief double rate is harmless, as with daily quotas.

## 5.6 Common mistakes: Four ways a limiter lets traffic through or blocks the wrong clients

- *Per-server limits behind a balancer.* Ten servers each allowing 10/s allow 100/s in total.
- *Read-then-increment races.* Two servers read the count 9 from Redis and both allow. Use an atomic increment or a Lua script (the lost update from [Chapter 4](ch:4) again).
- *Rejecting with 500 or 503.* Many clients treat these as server faults and retry at once. Send 429 with Retry-After.
- *Limiting by Internet Protocol (IP) only.* Many users share one IP behind a corporate proxy or mobile carrier. Limit by API key or account where you can.

## 5.7 The lab: Race five algorithms through a boundary burst

*Goal.* Implement the five algorithms, send each the same traffic (a burst across the 1-second boundary, then a steady 5 requests per second), and measure how many requests each accepts in its worst 1-second span.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch05_rate_limiting/rate_limit_lab.py` in the companion repository. Every limiter has one method, `allow(t)`, which takes a time in seconds and returns True or False.

Three of the five, to compare:

```python
class FixedWindow:
    def __init__(self):
        self.window, self.count = None, 0

    def allow(self, t):
        w = math.floor(t / WINDOW)
        if w != self.window:
            self.window, self.count = w, 0
        if self.count < LIMIT:
            self.count += 1
            return True
        return False

class SlidingWindowCounter:
    def __init__(self):
        self.window, self.current, self.previous = 0, 0, 0

    def allow(self, t):
        w = math.floor(t / WINDOW)
        if w != self.window:
            self.previous = self.current if w == self.window + 1 else 0
            self.window, self.current = w, 0
        overlap = 1 - (t / WINDOW - w)
        if self.previous * overlap + self.current < LIMIT:
            self.current += 1
            return True
        return False

class TokenBucket:
    def __init__(self, capacity=LIMIT):
        self.capacity, self.tokens, self.last = capacity, capacity, 0.0

    def allow(self, t):
        self.tokens = min(self.capacity, self.tokens + (t - self.last) * LIMIT / WINDOW)
        self.last = t
        if self.tokens >= 1:
            self.tokens -= 1
            return True
        return False
```

The measuring function slides a 1-second span across the accepted requests and returns the most it ever contains. For the leaky bucket it measures the times requests *leave* the queue, because that is the rate the backend sees.

*Steps.*

1. Run `python -m labs.ch05_rate_limiting.rate_limit_lab`.
2. Confirm that the fixed window lets through twice the limit, and see which others go over by one.
3. Explain why the token bucket accepted 11 of the burst, not 10.
4. Give both buckets a capacity of 20: add `--bucket-capacity 20`. What is the token bucket's worst 1-second span now, and is that acceptable? Why does the leaky bucket still deliver at most 10 a second?
5. See how long messages wait in the leaky bucket: add `--show-waits`. What is the longest wait?
6. Work out, on paper, what happens to 100 messages spread evenly over 10 seconds (exactly 10 per second). Which algorithms reject any of them, and why? Check your answer in the answer key.
7. On paper, write the response a limited client should receive when the limiter rejects a request, and how that client should react. Use the status from Exercise 3 and a header that says when to retry. Check your answer in the answer key.

*Results to expect.* Table 5.3 is what the lab prints.

**Table 5.3.** Lab results: five algorithms through a boundary burst (from the lab)

| Algorithm | Accepted (of 60) | Accepted from the burst (of 20) | Most in any 1-second span |
| --- | --- | --- | --- |
| Fixed window | 60 | 20 | 20 |
| Sliding log | 50 | 10 | 10 |
| Sliding window counter | 51 | 11 | 11 |
| Token bucket | 51 | 11 | 11 |
| Leaky bucket | 51 | 11 | 10 (as seen by the backend) |

Every algorithm accepts all 40 steady requests. They differ only on the burst. The fixed window doubles the limit; the sliding log holds it exactly; the other three allow one extra request because of refill or overlap weighting, while the leaky bucket delivers it later so that the backend never sees more than 10 in a second.

Figure 5.2 sets the worst 1-second spans against the limit: each box is one request let through.

![Five rows of boxes, one box for each request in the busiest 1-second span, with a dashed line after the limit of 10. The fixed window lets through 20, twice the limit. The sliding log lets through 10, the sliding window counter 11 and the token bucket 11. The leaky bucket sends 10 on to the backend.](../images/ch05-figure-5-2.svg)

**Figure 5.2.** Most requests let through in any 1-second span by each algorithm, with the limit of 10. The leaky bucket's count is taken where the requests reach the backend. Source: lab ch05_rate_limiting, `python -m labs.ch05_rate_limiting.rate_limit_lab`.

Figure 5.3 follows the token bucket through the burst, with the 20 requests in order across and the tokens left up.

*When your result differs.* The burst times are fixed, so the table must match exactly. If the sliding window counter or token bucket accepts a different number, check how your clock rounds the 0.1 s gap.

![A bar chart of the tokens left after each of 20 requests, with a tick under each accepted request and a cross under each refused one. The bucket starts with 10 tokens. Requests 1 to 10, sent from 0.95 seconds, are accepted and the bars step down from 9 to almost 0. By 1.05 seconds the refill has added about one token. Request 11 finds a hair under one token and is refused, request 12 takes the token, and requests 13 to 20 are refused.](../images/ch05-figure-5-3.svg)

**Figure 5.3.** Tokens left in the bucket after each burst request. The bucket starts full, with 10 tokens. Request 11 is refused because rounding in the computer's arithmetic leaves the bucket very slightly under one token. Source: lab ch05_rate_limiting, `python -m labs.ch05_rate_limiting.rate_limit_lab`.

*Check your work.*

- [ ] My table matches.
- [ ] I can explain the sliding window counter's 11th request using the formula in 5.3.
- [ ] In step 4 I found that a larger bucket raises the worst span to about 20.
- [ ] I can say which algorithm I would put in front of a payment API and why.

## 5.8 Exercises: Recall the ideas, apply the buckets, extend the lab

*Recall*

1. A sliding log enforces 1,000 requests per hour. How many timestamps might it store per client?
2. What does a token bucket's capacity control, and what does its refill rate control?
3. Why should a rate-limited response be 429 rather than 503?

*Apply*

4. A token bucket holds at most 20 tokens, refills at 5 tokens a second and starts full. Forty requests arrive at once at time 0. How many are accepted? Two seconds later another 40 arrive at once. How many are accepted?

*Extend*

5. Implement a distributed fixed window using a dictionary standing in for Redis, shared by 3 "servers" in threads. Show the race with a non-atomic read then write, then fix it with a lock.
6. Add per-client limits: 3 schools, one sending 50 messages a second. Show that the other two are unaffected.
7. Implement the Generic Cell Rate Algorithm (GCRA), which stores one timestamp per client. Compare it with the token bucket on the lab traffic.

*Diagnose*

8. A review says: "The bucket holds 20 tokens and refills at 5 a second, so this limiter lets a client send 5 requests a second and no more." Find the error and say how many requests a client that was idle can send in its first 2 seconds.

*Interview question*

9. "Design rate limiting for an SMS gateway with 1 million sender accounts, a limit of 100 messages per minute per account, and 50 gateway servers. Where is the state, what algorithm, and what happens if the state store goes down?"

*Write your own*

10. Something at your school or workplace runs out when one person takes too much: printer pages, Wi-Fi data, free messages. Protect it with a token bucket. Choose B and the refill rate, then calculate the most one person can take in the first hour and in a full day.

The answers are under Chapter 5 in the free answers book, *Systems Design by Doing: Answers to the Questions*. Each states the answer, then the common wrong answer and why it is wrong.

## 5.9 Design record: A rate-limit decision record for the SMS gateway

The gateway needs two limiters, because it makes two promises: schools may send short bursts, and the SMS centre must never see one. In Table 5.4, a **decision record** (template in Appendix A), the lab's worst seconds settle both: 11 for the token bucket facing the schools and 10 for the leaky bucket facing the SMS centre.

**Table 5.4.** Rate-limit decision record for the school SMS gateway

| Item | Choice | Basis |
| --- | --- | --- |
| Rule | 10 messages a second for each school | assumption (set by the product) |
| Key | School account, not IP address | one school may send from many addresses |
| Algorithm | Token bucket with capacity 10 | allows short bursts; the lab's worst second was 11 |
| Smooth output to the SMS centre | Leaky bucket in front of it | the lab's backend saw at most 10 a second |
| State | Shared store with atomic increments | per-server counters allow 10 times the limit on 10 servers |
| Response | 429 with Retry-After | clients back off instead of retrying at once |
| Revisit when | Complaints about refused bursts, or worst second above 12 | from the lab, the fixed window reached 20 |

The rule and the key are the rows to rethink for your own service: who shares one limit, and how large a burst does an honest customer send? Set the bucket's capacity from the second answer.

## 5.10 Notes for practitioners: Where the state lives and what clients should see

Skippable on a first reading.

*Production realities.* A shared limiter adds a call to a store on every request, so decide what happens when the store is down: allow everything, or refuse everything. Step 6 shows a smaller trap. A school that sends at exactly its limit has some messages refused by the sliding log and the sliding window counter, because of rounding, so set limits with a little headroom.

*Review checklist.*

- Is the limit keyed by account, not only by address?
- Is the counter shared across servers and updated atomically?
- Does the response carry 429 and Retry-After?
- Is the failure mode of the limiter's store decided and tested?
- Is the algorithm chosen for the burst behaviour the client needs?
- Are limited requests counted, so the limit can be tuned?

*Failure stories.*

- Stripe describes four kinds of limiter it runs: one on request rate, one on concurrent requests and two load shedders that drop lower-priority traffic first when the fleet is busy. The load shedders protect critical requests when the others are not enough. Source: Paul Tarjan, "Scaling your API with rate limiters", Stripe engineering blog, 2017; read in December 2026.
- Cloudflare reports that its sliding window counter, which uses the approximation in 5.3, was accurate on real traffic. Source: Cloudflare engineering blog, "How we built rate limiting capable of scaling to millions of domains", 2017; read in December 2026.

*Further reading.* The two sources above, and [Chapter 25](ch:25) on the API gateway.

## 5.11 Summary: Limit centrally, count atomically and answer with 429

- Fixed windows are cheap but allow double the limit at boundaries.
- Sliding logs are exact but cost memory proportional to the limit.
- Sliding window counters approximate the log with two integers.
- Token buckets allow bursts up to their capacity; leaky buckets smooth output.
- Limit centrally, increment atomically, and answer with 429 and Retry-After.

Further reading: Cloudflare engineering blog, "How we built rate limiting capable of scaling to millions of domains", 2017. Stripe engineering blog, "Scaling your API with rate limiters", 2017. IETF draft "RateLimit header fields for HTTP".
