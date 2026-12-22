# Chapter 19 answer key: Data replication

## Lab steps

- **Step 2.** Acknowledgement p50: async 2.0 ms, semi-sync 266.5 ms, sync 561.1 ms (p99 2.0, 454.7 and 963.3 ms). Acknowledged but lost after the crash: async 11, semi-sync 0, sync 0.
- **Step 3.** The 14 (semi-sync) and 30 (sync) "waiting" transactions were on the leader when it died but had not been acknowledged; the teller was still waiting. Their outcome is unknown to the client, which must check, or retry with an idempotency key (Chapter 6), before telling the member anything.
- **Step 4.** With `--down "second site"`, sync acknowledges nothing: 1,517 transactions wait, so the branch cannot take deposits at all. Semi-sync carries on with head office alone (1,500 acknowledged, p50 267.5 ms) and still loses none. Async loses 12.
- **Step 5.** With `--down "head office"`, semi-sync must wait for the slower second site: p50 549.6 ms, p99 899.2 ms. Async loses 21, because the follower it promotes is further behind.
- **Step 6.** With `--rate 200`, async loses 53 acknowledged transactions; semi-sync and sync lose none. Rate times delay gives only 200 × 0.15 = 30. The link delivers in order, so one late entry holds up the ones behind it.

## Recall

1. Async acknowledges once the leader has written the transaction; sync waits until followers confirm they have it. Async is fast and can lose recent transactions; sync is slower and stops if a follower it waits for is unreachable.
2. Each follower holds a prefix of the log, because entries are shipped in order. The longest prefix holds every entry any follower has, so promoting it loses the least, and with semi-sync it holds every acknowledged entry.
3. Split brain: two nodes both believe they are leader and both accept writes, so the ledgers diverge. Fencing (a term number or token the storage checks) makes the old leader's writes fail once a new one is promoted.

## Apply

4. Deposits in flight: about 80 × 0.15 = 12 at risk under async; at 0.5 seconds, about 80 × 0.5 = 40. The loss is the rate times the delay, so it grows with a slower link. The common wrong answer is that nothing is at risk because the leader wrote every deposit: the leader's write is the only copy until the follower has it.

## Extend the lab

5. Measured with `python -m solutions.ch19_data_replication.extensions`: async loses 4, 11, 19 and 53 acknowledged transactions at 25, 50, 100 and 200 tx/s. Loss grows with the rate, and faster than the rate times the delay once late entries hold up others. One run is one crash: at 50 tx/s, 200 different seeds lose between 1 and 22, with a mean of 7.4.
6. Measured: promoting the most up-to-date follower (head office) loses 11 under async and 0 under semi-sync; promoting the second site instead loses 15 and 1. Semi-sync's guarantee holds only if failover picks the follower with the longest log.
7. Measured: crashing at 10, 30 and 50 s loses 12, 11 and 9. Loss does not grow with how long the branch ran: it depends on the transactions in flight at the moment of the crash.

## Diagnose

8. Semi-synchronous replication guarantees only that one follower has the entry. If failover promotes a different follower, the entry is missing. In the lab, promoting the second site instead of head office loses 1 under semi-sync. The guarantee holds only if failover picks the follower with the longest log.

## Interview question

9. Each branch runs a local leader so tellers keep working when the link to head office is down. Replicate semi-synchronously to the nearest second site so an acknowledged deposit survives the loss of the branch server, and asynchronously to head office for reporting. If the second site is unreachable, fall back to async and tell tellers that receipts are provisional, or cap withdrawal amounts until it returns: that is a business decision, so offer it as an option. Failover promotes the replica with the longest log, behind a fencing token so the old leader cannot write after it returns. Every transaction carries an idempotency key and a branch sequence number, so retries and catch-up after an outage never double-post. Reconcile branch and head-office ledgers daily.

## Write your own

10. A good answer multiplies a rate by a delay in the same unit of time, and says what the clerk does when the second copy cannot be reached.

    Sample: a bursar issues 6 receipts a minute on the first day of term, 0.1 a second, and the office computer copies its records every 5 minutes. A crash loses up to 0.1 × 300 = 30 receipts that parents already hold. If each receipt waited for a copy on a second machine, half a second away, a crash would lose none of the receipts already given, at a cost of half a second each. The school chooses semi-synchronous. When the second machine is down, the bursar writes a numbered paper receipt as well.

    The common mistake is to mix units: 6 a minute times 300 seconds gives 1,800 receipts, more than the bursar writes in a day.
