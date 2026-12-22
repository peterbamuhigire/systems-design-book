# Chapter 63 answer key: Replicated queue for mobile-money settlement

## Lab steps

- **Step 2.** With one settlement message a millisecond, follower B falling 2,000 ms behind at 3 s and the leader dying at 8 s: acknowledging once the leader has written (acks=1) acknowledges 8,000 messages and loses 4 of them when follower A takes over (the last 4 ms A had not yet copied); acknowledging once every in-sync follower has the message (acks=all) acknowledges 7,996, loses none, and costs 5 ms per acknowledgement; acks=all with an unclean election that makes lagging B the leader loses 1,995 acknowledged messages. When both followers fall behind from 5 s, a minimum in-sync size of 1 lets the leader acknowledge alone, and 1,999 acknowledged messages are lost when it dies; a minimum of 2 refuses 3,000 writes after 5 s and loses none.
- **Step 3.** With `--crash-ms 6000 --slow-lag-ms 800`: acks=1 still loses 4; the unclean election loses 795; with both followers behind, minimum in-sync 1 loses 799 and minimum 2 refuses 1,000 writes and loses none.

## Recall

1. The in-sync replica set is the leader plus the followers that are no further behind than a limit; only they may become leader in a clean election.
2. With acks=1 a message is acknowledged when the leader has it and is lost if the leader dies before a follower copies it; with acks=all it is acknowledged when every in-sync follower has it, so any in-sync follower that takes over has it.
3. If too few replicas are in sync, the leader refuses writes rather than acknowledging messages only it holds: the system chooses unavailability over losing acknowledged data.

## Apply

4. With acks=1, messages 0 to 1,999 are acknowledged and follower A holds those written up to 1,995 (it copies each 5 ms after the leader writes it), so messages 1,996 to 1,999, which is 4, are lost. With acks=all a message is acknowledged only after A has it, so 0 are lost. The loss with acks=1 is the copy delay, however early the leader dies.

## Extend the lab

5. Measured with `python -m solutions.ch63_settlement_queue.extensions`: counting a follower in sync while it is within 500 ms gives acknowledgements in 5 ms; within 3,000 ms keeps lagging B in the set, and acks=all then waits 2,000 ms (p50 and p99). A loose limit makes every write as slow as the slowest follower.
6. Measured: with an unclean election, a leader death at 3.2, 5 and 8 s loses 196, 1,995 and 1,995 acknowledged messages: the loss is everything the lagging follower had not yet copied, up to its lag.
7. Measured: with follower A in a recovery site 40 ms away, acks=all with minimum in-sync 2 acknowledges in 40 ms and loses nothing when the leader dies; acks=1 answers at once and loses 4. For settlement, 40 ms is a small price.

## Diagnose

8. acks=all protects a message only on followers that are in sync. If a lagging follower may take over (an unclean election), the messages it had not copied are lost although they were acknowledged (step 2: 1,995 lost). Allow only in-sync followers to become leader, and refuse writes when too few are in sync.

## Interview question

9. Each settlement stream is split into partitions by provider pair, each with a leader and two followers in different failure domains (one in a recovery site). Producers use acks=all, idempotent writes with sequence numbers, and retries; partitions require a minimum of 2 in-sync replicas and never elect an out-of-sync follower. Consumers (the settlement engine) commit offsets only after writing results with the offset in the same transaction, so a restart neither skips nor double-counts. Monitoring alerts on in-sync set shrinkage and consumer lag; daily totals are reconciled against both providers' records.

## Write your own

10. A good answer contains: (a) entries an hour and the age of the copy; (b) entries lost, the rate times the delay, for each copy that might take over; (c) the entries worth waiting for, with the cost of waiting.

Sample: a shop records 30 sales an hour. A phone gets a copy every 20 minutes, and a memory stick gets one after a week of 60 working hours. Losing the book costs up to 10 sales if the phone takes over and up to 1,800 if the stick does. For credit sales the customer waits until the entry is on the phone, about 20 seconds; cash sales need not wait.

The common mistake is to count the copies and not their age. Three copies that are a week old lose the same week of sales.
