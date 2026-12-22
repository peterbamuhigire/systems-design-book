# Chapter 37 answer key: A per-subscriber rate limiter for a USSD gateway

## Lab steps

- **Step 2.** When 80 requests from one subscriber arrive at once on 8 nodes, reading the count, comparing and writing it back admits all 80 against a limit of 10: each node reads a count that other nodes are about to overwrite, so updates are lost. An atomic increment that returns the new value admits exactly 10.
- **Step 3.** With `--threads 2` (20 requests), read-then-write admits 20 and the atomic increment 10.
- **Step 4.** In one minute, 10,000 subscribers send 39,332 requests over 4 nodes. Asking the store on every request costs 39,332 round trips and admits 36,329, all correct. Batches of 2 tokens save a quarter of the round trips (28,425) but refuse 1,445 requests from subscribers still under their limit, because their tokens sit on another node; batches of 5 save little more (27,252) and refuse 10,287. Counting on each node alone (2 per node) needs no store and refuses 7,504.
- **Step 5.** Sending each subscriber to one home node, chosen from the phone number, needs no round trips and gives exactly the central answer: 36,329 admitted, 0 refused wrongly.
- **Step 6.** With `--nodes 2`, batches and per-node limits strand fewer tokens: batches of 2 refuse 501, batches of 5 refuse 1,195, per-node limits (5 each) 1,251; home nodes are still exact.

## Recall

1. Read-then-write lets two nodes read the same count and both write count + 1; an atomic increment (INCR in a shared store, or a lock) makes the read and the write one step.
2. Every request is one round trip to the shared store; batches trade round trips for tokens stranded on the wrong node.
3. Route all of one key's traffic to one node, so the count is local and exact.

## Apply

4. Node 1 receives three sessions and allows two, so it refuses one. Node 2 receives two and allows both, node 3 receives one, and node 4 receives two and allows both. One session is refused, although the subscriber made only 8 of the 10 allowed. A home node counts all 8 together and refuses none. The common wrong answer is 0, reasoning that 8 is under the limit: dividing the limit by the number of nodes refuses people whose sessions land unevenly.

## Extend the lab

5. Measured with `python -m solutions.ch37_ussd_rate_limiter.extensions`: when a home node fails halfway through the minute and its subscribers move to another node with no counts for them, 104 subscribers get 377 sessions over their limit. Home-node counting is exact only while nodes stay up; a failover that copies counts, or a short window that resets soon anyway, bounds the damage.
6. Measured: 10 requests at 0:59 and 10 at 1:01 are all admitted by a counter that resets each minute (20 in two seconds); a sliding window over the last 60 seconds admits 10.
7. Measured: one partner application sending 5,000 requests a minute with a limit of 6,000 over 4 nodes needs 5,000 round trips one by one, 502 with batches of 10 and 53 with batches of 100, and none is refused. Batches pay off for busy keys whose limit is far above what one node holds; for subscribers with a limit of 10 they strand tokens.

## Diagnose

8. Each node counts only the sessions it sees, so a subscriber whose sessions land unevenly is refused while under the limit. Exercise 4 refused one of 8 sessions; with batches of 2 the lab refused 1,445 requests from subscribers still under their limit. Route each number to a home node, or ask a shared store.

## Interview question

9. Store each subscriber's count for the current window in a shared in-memory store with an atomic increment and an expiry, or route each phone number to a home node and count there. Use a sliding window (or a token bucket) rather than a fixed minute, so bursts at the boundary do not pass twice. Decide what happens when the store is down: fail open (admit) for a short time is usual for a gateway, with an alarm. For busy partner keys, hand out token batches to each node. Return a clear USSD message when a session is refused, and measure refusals per subscriber.

## Write your own

10. A good answer contains: (a) the limit, the number of desks and the arrivals at each; (b) the refusals when the limit is split, against a shared count; (c) the most that could be admitted if every desk applied the whole limit alone.

    Sample: 30 meal tickets and three desks with 15, 8 and 5 people. Split into 10 each, the first desk refuses 5 people although only 28 came. One shared count refuses nobody. Three desks that each allow 30 could give out 90.

    The common mistake is to test only equal arrivals, which hide the problem: a split limit fails when one desk is busier than the others.
