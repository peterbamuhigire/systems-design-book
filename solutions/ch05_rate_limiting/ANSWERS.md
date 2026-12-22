# Chapter 5 answer key: Rate limiting

## Lab steps

- **Step 2.** The fixed window is worst: it accepts 20 in 0.1 s, double the limit. The sliding window counter and the token bucket also pass 10, by one: each accepts 11, the counter because its weighting is an estimate and the bucket because it refills while it empties. The sliding log and the leaky bucket stay at 10.
- **Step 3.** The bucket was full (10 tokens) at 0.95 s and gave all 10 away. By 1.05 s, 0.1 s of refill at 10 tokens a second added 1 token, so one more request passed.
- **Step 4.** With `--bucket-capacity 20`, the token bucket accepts all 20 burst messages: its worst 1-second span is 20. A capacity above the per-window limit allows that much burst by design; whether that is acceptable depends on whether the downstream can absorb it. The leaky bucket also accepts all 20, but it still releases them at 10 a second, so the downstream never sees more than 10 in a second; the cost is waiting (up to 1.89 s with `--show-waits`).
- **Step 5.** The longest wait in the leaky bucket is 1.0 s: it joins a queue of 9, and each of the 10 requests, itself included, takes 0.1 s to leave.
- **Step 6.** Traffic at exactly the limit (100 requests at 0.0, 0.1, ... 9.9 s) is the hardest case. Fixed window, token bucket and leaky bucket accept all 100. The sliding log rejects 2 and the sliding window counter 5. The reason is floating point: 0.1 cannot be represented exactly in binary, so some timestamps land a hair inside the previous second and the window briefly holds 11. Production limiters use integer milliseconds or nanoseconds for this reason, and set limits with a little headroom.
- **Step 7.** The limited client should receive status 429 (Too Many Requests) with a `Retry-After` header giving the seconds to wait, and a short body naming the limit. The client should stop sending, wait at least that long plus a random delay (jitter), then retry. Retrying at once, or on a fixed timer shared by all clients, makes the overload worse.

## Recall

1. Up to 1,000 timestamps per client.
2. Capacity is the largest burst allowed at once; the refill rate is the long-run average rate.
3. 503 means the server failed, and many clients retry it immediately. 429 says "you are sending too fast" and, with Retry-After, tells the client when to try again.

## Apply

4. The bucket starts full, so 20 of the first 40 are accepted and 20 are refused. After 2 seconds the bucket has refilled 2 x 5 = 10 tokens, so 10 of the next 40 are accepted. The common wrong answer is 20 again: that treats the bucket as refilling completely each period, which is how a fixed window behaves, not a token bucket.

## Extend the lab

5. Measured with `python -m solutions.ch05_rate_limiting.extensions`: three servers each handling 10 requests in one window, with the limit at 10. The script forces the worst interleaving (every server reads the count before any writes): **30 requests allowed** without a lock, 10 with one. A real race allows extra requests only some of the time, which is why it slips through testing. An atomic increment-and-return in the store (as Redis INCR does) fixes it without a lock.
6. Measured over 3 seconds, one token bucket per school: the school sending 50 a second gets 39 of 150 through (its burst of 10, then 10 a second); the two schools sending 5 a second get 15 of 15 each. Separate state means one school cannot use up another's limit.
7. Measured: GCRA accepts 51 of the 60 lab requests and the token bucket 51, with at most 11 in any second for both. They differ on one request: GCRA accepts the one at exactly 1.05 s, the moment the next token is due, while the bucket's floating-point refill comes out a hair short of 1 and accepts the next request (1.051 s) instead. Same policy, one stored number instead of two.

## Diagnose

8. The error is that the refill rate is only the long-run average; capacity sets the burst. A client that was idle starts with a full bucket, so it can send 20 at once and then 5 more each second: 20 + 2 × 5 = 30 requests in its first 2 seconds; the average over a long time stays 5 a second. The common wrong answer is to say "5 a second, so 10 in 2 seconds": that forgets the stored tokens. If bursts must be smaller, lower the capacity, not the refill rate.

## Interview question

9. Keep counters in a shared store (a Redis cluster, sharded by school account) and use a sliding window counter or token bucket implemented as an atomic script: about 2 numbers x 1 million accounts, a few tens of megabytes. Gateways call it on every request; add a small local token cache per server to cut round trips (Chapter 37). If the store is down, fail open with a conservative local limit per server (limit / number of servers) rather than rejecting all traffic, and alert.

## Write your own

10. A good answer contains: (a) who or what each bucket belongs to (a pupil, an account); (b) B chosen from the largest fair burst and the refill from the fair long-run rate; (c) the most in a period, which is B plus the refill rate times the period.

    Sample: one bucket for each pupil at a school printer. B = 20 pages, enough for one essay, and the refill is 10 pages an hour. In the first hour a pupil can print at most 20 + 10 = 30 pages, and in a full 8-hour day 20 + 8 x 10 = 100.

    The common mistake is to forget the full bucket and answer 10 and 80. If 100 pages a day is too many, lower the refill; lowering B only shrinks the burst.
