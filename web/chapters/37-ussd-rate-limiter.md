---
title: "A per-subscriber rate limiter for a USSD gateway"
description: "Four gateway nodes must agree on one count without slowing every session. Count safely, count the round trips and remove the coordination, with a lab."
chapter: 37
part: 5
needs: [4, 5]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter 4](ch:4) (a lock or a transaction makes a read and a write one step) and [Chapter 5](ch:5) (a limiter counts requests per key in a window). You will meet: quota, spike arrest, lost update, atomic increment, home node, fail open. Time: about 1.5 hours to read, 1 hour for the lab.*

![A hall with four open doors, one doorkeeper beside each. All four look at a single tally board with an orange frame that stands in the middle of the floor. It carries eight chalk strokes. A visitor waits in each of the two far doorways.](../images/ch37-opening.svg)

**Opening picture.** Four doorkeepers, one count. If each must walk to the board before letting anyone in, every visitor waits.

## 37.1 The problem: Four gateway nodes must agree on one count without slowing every session

An Unstructured Supplementary Service Data (USSD) gateway connects phones dialling a short code (balance checks, mobile-money menus, voting) to the services behind it. Scripts on a few phones can open sessions in a tight loop and starve everyone else, so the gateway allows each phone number 10 sessions a minute. The gateway runs on four nodes, and a request can land on any of them.

[Chapter 5](ch:5) built rate limiters on one machine. Here the count must hold across machines: how do four nodes agree on a number that each of them changes, without a network round trip slowing every session?

## 37.2 Learning goals: Count safely, count the round trips and remove the coordination

By the end of this chapter you will be able to:

- show how read-then-write loses updates on a shared counter, and fix it with an atomic increment;
- count the round trips a shared limiter costs;
- weigh local token batches against stranded tokens;
- route each number to one home node, and say what a node failure then costs;
- choose between a fixed and a sliding window.

## 37.3 Core ideas: A shared count needs one indivisible step, and a home node needs none

**Lost update.** A lost update happens when two nodes read the same count and both write back, so one change disappears. If a node reads the count (9), compares it with the limit, and writes 10, another node can read 9 in between and also write 10: two sessions, one count. The read and the write must be one indivisible step ([Chapter 4](ch:4)).

**Atomic increment.** An atomic increment adds one to a count and returns the new value as one indivisible step (INCR in an in-memory store). A compare-and-set or a lock does the same job.

*The price of sharing.* A shared store means one round trip per session. At a few thousand sessions a second that is manageable, but it adds latency to every session and makes the store a dependency: if it is down, the gateway must decide whether to admit everyone or no one.

**Fail open.** A gateway that fails open admits every session while its limiter's store is down; one that fails closed refuses every session.

*Local batches.* A node can take several tokens at once from the store and spend them locally. That saves round trips when one key is busy (a partner application), but for a person with a limit of 10 whose sessions land on different nodes, tokens sit unused on one node while another refuses.

**Home node.** A home node is the one node that counts for a given phone number. If the gateway sends every request from a number to the same node (number modulo the node count, or consistent hashing, [Chapter 45](ch:45)), that node can count alone: no round trips, no sharing, exact. The cost appears when a node fails and its numbers move to a node that knows nothing of their counts.

*Quota and spike arrest.* The same shared count serves a monthly quota (a counter that resets on the calendar) and a spike cap (a counter over a very short window). The overshoot is the same: when each of N nodes counts alone, a limit of L can admit up to N times L.

*Windows.* A counter that resets each minute admits a burst just before the minute and another just after. A sliding window (the last 60 seconds) or a token bucket smooths the edge.

Figure 37.1 follows one phone number through the shared store and through a home node.

![Two ways for four gateway nodes to count one phone number's sessions. Left: the sessions reach all four nodes, and every node calls one store that adds one and reads the count in one step. The lab's 39,332 sessions, from all numbers, cost 39,332 round trips and 36,329 are admitted. Right: a router uses the phone number to choose node 2, the home node, which keeps the count inside itself; the other three are idle for this number. The same sessions cost 0 round trips and 36,329 are admitted.](../images/ch37-figure-37-1.svg)

**Figure 37.1.** A shared count needs an atomic step per request, while a home node per number needs none. Both designs admit the same 36,329 sessions; only the number of round trips differs. Source: section 37.3 and the lab in section 37.7.

*Takeaway.* Make read-and-increment one indivisible step, or route each subscriber to a home node that counts alone, and decide in advance whether the gateway fails open or closed.

## 37.4 Worked example: 1,200 sessions a second cost 1,200 store calls, or none with a home node

The gateway handles 1,200 sessions a second at peak. A round trip to the shared store takes 1 ms inside the data centre (both are assumptions). The three designs are compared in Table 37.1.

**Table 37.1.** Three ways to count per subscriber: store, batches and home node

| Design | Store calls a second | Added delay per session | When the store is down |
| --- | --- | --- | --- |
| Shared store, every request | 1,200 | 1 ms | fail open or closed |
| Batches of 5 | fewer, but few people make 5 sessions on one node | 1 ms on most sessions | tokens already held keep working |
| Home node | 0 | 0 | no store to fail; a failed node loses its counts |

The delay is small either way; the real differences are what breaks and what is wrongly refused.

*Steps to check the table.*

1. With every request sent to the store, 1,200 sessions a second make 1,200 store calls a second, each adding 1 ms.
2. With batches of 5, a node takes 5 tokens at once, but a number that makes fewer than 5 sessions on that node wastes the rest, so few calls are saved.
3. With a home node, the phone number picks one node by hash, so there are no store calls and no added delay.

*Try it with.* The limit is 12 sessions a minute across 3 gateway nodes, and each node alone enforces 4. A subscriber makes 9 sessions in a minute, and all 9 land on one node. How many are refused, and how many would a shared count refuse?

## 37.5 Trade-offs: Exactness, round trips and what breaks when something fails

- *Exactness against dependence.* A shared store is exact while it is up; a home node is exact while nodes stay up. Choose the shared store when you can keep one store running and want exact counts; choose a home node when store calls would slow every session.
- *Batches.* Choose batches for a busy key, such as a partner application; for a person with a limit of 10 they leave tokens stranded.
- *Fail open or closed.* For a gateway, failing open for a short time usually hurts less than refusing every session. Fail closed when the limit protects money.
- *Window shape.* Fixed windows are cheapest to store; sliding windows and buckets treat edges fairly.

## 37.6 Common mistakes: Four ways a shared limiter lets bursts through or refuses honest people

- *Read, compare, write.* Lost updates let bursts through. Fix: one atomic increment.
- *Dividing the limit by the number of nodes.* Uneven routing refuses people under their limit. Fix: count centrally or route each number to one node.
- *Forgetting expiry.* Counters for numbers that went quiet fill the store. Fix: give every counter a time to live.
- *Testing with one node.* The race needs several nodes and real concurrency. Fix: test with several threads, as the lab does.

## 37.7 The lab: Race one subscriber, then count a minute of traffic five ways

*Goal.* Send 80 requests from one number at once through 8 nodes and count the sessions admitted with read-then-write and with an atomic increment; then run a minute of traffic from 10,000 subscribers over 4 nodes through five designs.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch37_ussd_rate_limiter/limiter_lab.py` in the companion repository. Part A uses real threads; Part B is a simulation with a fixed seed that counts round trips instead of timing them.

The tempting version and the atomic one:

```python
def allow_read_then_write(store, key, gap):
    """The tempting version: read, compare, write back. Two requests can both
    read 9 and both write 10."""
    n = store.get(key)
    if n >= LIMIT:
        return False
    time.sleep(gap)  # the network round trip between read and write
    store.set(key, n + 1)
    return True

def allow_atomic(store, key):
    return store.incr_by(key) <= LIMIT
```

*Steps.*

1. Run `python -m labs.ch37_ussd_rate_limiter.limiter_lab`.
2. In Part A, compare the sessions admitted by the two versions.
3. Try two nodes: `--threads 2`.
4. In Part B, compare round trips and wrong refusals for the store on every request, batches of 2 and 5, and per-node limits.
5. Compare the home-node design with the shared store.
6. Try two gateway nodes: `--nodes 2`.

*Results to expect.* Table 37.2 gives the results (from the lab, default seeds).

**Table 37.2.** Lab results: the race for one number, and five ways to count a minute of traffic

| Run | Result |
| --- | --- |
| Part A | read-then-write: 80 admitted; atomic: 10 |
| `--threads 2` | read-then-write: 20 admitted; atomic: 10 |
| Part B, store on every request | 39,332 round trips; 36,329 admitted; 0 refused under the limit |
| Part B, batches of 2 / 5 | 28,425 / 27,252 round trips; 1,445 / 10,287 refused under the limit |
| Part B, each node alone (2 each) | 0 round trips; 7,504 refused under the limit |
| Part B, home node per number | 0 round trips; 36,329 admitted; 0 refused under the limit |
| `--nodes 2` | batches of 2 / 5 refuse 501 / 1,195; per-node limits 1,251; home node 0 |

No design admits anyone over the limit in Part B; they differ in round trips and in how many honest sessions they refuse.

*When your result differs.* Part A depends on thread timing, so the read-then-write count may vary from run to run; what must hold is that it is above 10 and that the atomic count is exactly 10. Part B uses a fixed seed, so its round trips and refusals must match Table 37.2.

*Limits of the lab.* The store is an object in one process, and a round trip is counted, not timed. There are no real network delays, node crashes, clock differences or rejoining nodes, which is where a home-node design is tested in practice.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can explain the 80 sessions in Part A step by step.
- [ ] I can say why batches save so few round trips here.
- [ ] I can describe what happens to home-node counts when a node fails.

## 37.8 Exercises: Recall the pieces, split a limit, extend the lab

The answers are under Chapter 37 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. Why does read-then-write fail, and what fixes it?
2. What does a shared counter cost per request, and what do batches trade for it?
3. How does routing each number to one node remove the need for a shared store?

*Apply*

4. A gateway has 4 nodes and gives each node 2 sessions a minute per subscriber (so the limit of 10 becomes 2 a node). One subscriber makes 8 sessions in a minute, which land on nodes 1, 1, 1, 2, 2, 3, 4 and 4. How many sessions are refused? How many would a home node refuse?

*Extend the lab*

5. With home nodes, node 0 fails halfway through the minute and its numbers move to node 1. How many sessions are admitted over the limit, for how many subscribers?
6. A script sends 10 requests at 0:59 and 10 at 1:01. How many does a fixed one-minute window admit, and a sliding 60-second window?
7. A partner application sends 5,000 requests a minute with a limit of 6,000 over 4 nodes. Count round trips with batches of 1, 10 and 100.

*Diagnose*

8. A team splits a limit of 10 sessions a minute over 4 nodes, giving each node 2, and says no subscriber under 10 sessions can be refused. Find the error.

*Interview question*

9. "Design a per-number rate limit for a USSD gateway running on several nodes. What happens when the counter store is down, and when a node dies?"

*Write your own*

10. Think of a daily limit that several desks or entrances enforce together, such as meal tickets or library loans. Give each desk a number of arrivals. Count who is wrongly refused if the limit is split, and how far it can be passed if each desk applies it alone.

## 37.9 Design record: A decision record for the gateway limiter

Where should the count live? Table 37.3 answers with a home node, because it admitted the same 36,329 sessions as the shared store with no round trips. The rows after it say what that choice costs when a node fails. The template is in Appendix A.

**Table 37.3.** Decision record for the gateway limiter

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Shared count | One atomic increment | Eight racing nodes admit 80 sessions with read-then-write and 10 with an atomic increment; with two nodes, 20 against 10 (from the lab) | One thread does all the counting for a number |
| Where to count | A home node per phone number | 0 round trips, 36,329 admitted, 0 refused under the limit, against 39,332 round trips for a store on every request (from the lab) | Nodes fail often enough to matter |
| Node failure | Accept the risk, and alarm | When one node fails halfway through the minute, 104 subscribers get 377 sessions over the limit (from `solutions/ch37_ussd_rate_limiter/extensions.py`) | Extra sessions cost money, so copy the counts |
| Token batches | Only for busy partner keys | A partner at 5,000 requests a minute needs 5,000 round trips one by one, 502 with batches of 10 and 53 with 100; for subscribers, batches of 5 refuse 10,287 under the limit (from the extensions and the lab) | A subscriber's limit rises far above one node's share |
| Per-node limits | Rejected | 7,504 sessions refused under the limit (from the lab) | The limit is many times the number of nodes |
| Window | Sliding, not fixed | A fixed minute admits 20 sessions in two seconds across a boundary; a sliding window admits 10 (from the extensions) | A token bucket is easier to run |
| Store down | Fail open for a short time, with an alarm | Judgement, not measured: refusing every session costs more than admitting a few extra | The gateway guards something costly per session |

If your limiter guards money, start your record from the last row, and write down who may switch the limiter to fail closed. Then rework the node-failure row with your own limit and number of nodes.

## 37.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Set the expiry in the same atomic step as the increment, so a counter can never outlive its window. Turn phone numbers into store keys with a hash that also takes a secret key; a plain hash can be reversed by trying every number. Return a clear USSD message when a session is refused, and measure refusals per subscriber, because a rising count of refusals under the limit means the design is wrong, not that users are abusing it. Keep node clocks synchronised, since windows depend on them.

*Review checklist.*

- Is every shared count changed by one atomic step?
- Does every counter expire?
- Is it decided what happens when the store is down, and is there an alarm?
- Is each key routed to one node, or counted centrally?
- Is it known what a node failure does to the counts?
- Is the window sliding, or is the boundary burst accepted on purpose?
- Are batches used only for busy keys?
- Is there a test that races several nodes at once?

*Failure stories.* The Redis documentation for INCR describes a simple limiter that increments a counter and then sets its expiry. It warns that if the client fails between the two calls, the counter never expires and the key stays blocked. It also gives a way to make the two steps one. Source: Redis documentation, INCR, pattern "rate limiter", details checked in December 2026; no numbers are taken from it.

## 37.11 Summary: Count atomically, route by key and prefer sliding windows

- A shared count needs an atomic update.
- Every shared check is a round trip; batches help busy keys and strand tokens for quiet ones.
- Routing each key to one node removes coordination, until a node fails.
- Prefer sliding windows or buckets to fixed windows.

Further reading: the Redis documentation for INCR, including its rate-limiter patterns (redis.io). Stripe, "Scaling your API with rate limiters", Stripe engineering blog, 2017.
