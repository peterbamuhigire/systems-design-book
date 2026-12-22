# Chapter 34 answer key: A distributed log for mobile-money transaction events

## Lab steps

- **Step 2.** The 20,000 transactions land 2,961, 2,606, 6,688, 2,825, 2,557 and 2,363 in the 6 partitions. The super agent's partition (2) holds 6,688, twice the average: all of one key's events go to one partition, however many there are.
- **Step 3.** With `--partitions 12`, the super agent's partition holds 5,207 and the ratio is 3.12: more partitions spread the other accounts thinner but cannot split one hot key.
- **Step 4.** When c2 dies during its fifth batch after processing it but before committing, its partitions move to the survivors, which re-read from the last committed offset: 20,100 events processed, 0 missing, 100 processed twice. Per-account order breaks 63 times, every break a replayed event arriving after newer ones from the same account. Global order breaks 89 times, which is normal: the log orders events within a partition, never across partitions.
- **Step 5.** With `--commit before`, the same crash loses 100 events and repeats none: the offset moved past a batch nobody processed. Committing after processing gives at-least-once; before gives at-most-once.
- **Step 6.** With 6 partitions, the busiest consumer handles 20,000 events with 1 consumer, 12,255 with 2, 9,513 with 3 and 6,688 with 6; with 8 consumers it still handles 6,688 and 2 consumers are idle. A group cannot use more consumers than there are partitions, and no number of consumers splits the hot partition.

## Recall

1. A partition is an append-only, ordered list of events; an offset is an event's position in it. A consumer reads from an offset and records (commits) the offset it has processed up to.
2. All of a key's events go to one partition, so their order is kept; events with different keys in different partitions have no order between them.
3. Each partition is read by exactly one member of a consumer group, so the group divides the work; different groups read the same log independently, each with its own offsets.

## Apply

4. The hot key makes 30% of 30,000 = 9,000 events. The other 21,000 spread evenly over 5 partitions, 4,200 each, so the hot partition holds 9,000 + 4,200 = 13,200. The average is 30,000 / 5 = 6,000, so the hot partition holds 2.2 times the average. The common wrong answer is 9,000, which forgets that the hot key's partition also receives its share of the other keys.

## Extend the lab

5. Measured with `python -m solutions.ch34_distributed_log.extensions`: applying an event only if its account sequence number is above the last one applied turns the 100 repeats and 63 order breaks into 0 and 0, with none missing. At-least-once delivery plus an idempotent consumer gives exactly-once effects.
6. Measured: keying the super agent's transactions by till (8 tills) spreads them, and the largest partition falls to 1.22 times the average (from 2.01). Order is kept per till; anything that needs the agent's overall order must merge the tills' streams.
7. Measured with 12 partitions and 6 consumers: when one member dies, recomputing the range assignment moves 3 to 8 partitions depending on which member died, while a sticky assignment moves only the dead member's 2. Every moved partition pauses and re-reads from its last commit.

## Diagnose

8. Order is kept only within one partition, and a transaction ID key scatters one account's events over all of them, so no partition holds an account in order. Key by account, and split a known hot account by till (exercise 6) if its partition grows too large.

## Interview question

9. Write every transaction event to a partitioned, replicated log keyed by account, so each account's events stay in order. Choose enough partitions for the peak consumer parallelism you expect, since a group cannot use more consumers than partitions, and split known hot keys (super agents) by till or sub-account. Replicate each partition to three brokers and acknowledge a write once a majority has it (Chapter 19). Consumers commit offsets after processing and apply events idempotently by account sequence number. Use sticky rebalancing, keep the log long enough to replay a day, and watch per-partition lag.

## Write your own

10. A good answer has a key that follows from the order the reader needs, all records with one key in one partition, and the busiest partition's count divided by the average.

   Sample: a dairy keys 20 deliveries by farmer, because each farmer's payments depend on their deliveries in order. The partitions get 4, 11 and 5 deliveries, and one large farm sent 8 of the 11. The average is 20 / 3 = 6.67, so the busiest partition holds 11 / 6.67 = 1.65 times the average. More partitions would not split that farm.

   The common mistake is to key by delivery number. The load is then even, and one farmer's deliveries land in different partitions and lose their order.
