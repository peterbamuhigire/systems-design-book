# Chapter 29 answer key: Serverless architecture

## Lab steps

- **Step 2.** One day brings 667,351 requests and only 57 cold starts (0.009%); the p50 and p99 are both 60 ms, because cold starts are too rare to reach the p99.
- **Step 3.** Between 12:00 and 13:00 there are 43,189 requests and 3 cold starts. Between 00:00 and 05:00 there are 18 requests, and 39% of them are cold: the few people using the menu at night wait 860 ms instead of 60.
- **Step 4.** With `--burst 200` (a promotion asking everyone to dial in at noon), there are 181 cold starts, 127 of them between 12:00 and 13:00: the platform starts a new instance for every request that finds none free.
- **Step 5.** With `--keep-warm-min 1`, there are 563 cold starts, 25 at noon, and every night request is cold.
- **Step 6.** With the lab's prices, a day costs $0.29 serverless against $2.40 for two always-on servers; at 10 times the traffic, $2.93 against $3.60; at 30 times, $8.79 against $7.20; at 100 times, $29.31 against $21.60. Serverless first costs more at 16.5 times today's traffic.
- **Step 7.** With `--cold-ms 3000`, the counts barely change (58 cold starts), but each one now costs a user 3 seconds; at night that is 39% of requests.
- **Step 8.** Keeping every log record, the year costs UGX 1,032,000 and storage is the largest line, 468,000. Keeping three months, it costs UGX 762,000, storage falls to 198,000 and running time, 216,000, becomes the largest.

## Recall

1. A cold start is the time to create and initialise a new instance before it can handle a request: loading the runtime and code, opening connections. It happens when a request finds no idle warm instance.
2. Serverless bills per request and per second of execution, so idle time is free and cost follows traffic; always-on servers cost the same whether busy or idle, so they are cheaper only once traffic keeps them busy.
3. Execution time limits, cold starts, limited local state (instances may vanish), concurrency limits, and harder local testing and debugging.

## Apply

4. The mean is (3 x 860 + 3 x 60) / 6 = 460 ms. A reader who quotes the warm 60 ms, as the day's p50 and p99 do, misses that half of this hour's users waited 860 ms. The common wrong answer is 60 ms, which ignores the cold starts because the day's figures hide them.

## Extend the lab

5. Measured with `python -m solutions.ch29_serverless.extensions`, with a 200/s burst at noon: no provisioned instances gives 181 cold starts in the day; 5 always-warm instances, 125; 20, 12. Provisioned instances cost money while idle, which is the always-on trade-off again.
6. Measured, with the same burst: a 200 ms cold start causes 31 cold starts between 12:00 and 13:00, 800 ms causes 127, 3,000 ms causes 397. Slow start-ups make bursts worse, because requests pile up while instances start, and each waiting request starts another.
7. Measured at today's traffic: serverless costs $0.00044 per 1,000 requests, two always-on servers $0.00360, about eight times more. For a small, spiky service, serverless is cheaper; the price is the night-time cold starts.

## Diagnose

8. Serverless cost grows in proportion to traffic, while servers come in whole machines. At 30 times the traffic the lab gives $8.79 serverless against six servers at $7.20, so the servers are now cheaper by $1.59 a day. A price at one traffic level says nothing about the crossing point: compare the two lines across the expected range, and re-check when traffic changes.

## Interview question

9. Run the USSD menu serverless at first: its traffic is low most of the day and spiky around salary dates and promotions, so paying per request is far cheaper than two idle servers. Keep start-up short (small deployment, lazy connections), keep a few instances provisioned during the morning and evening peaks and before announced promotions, and keep state in a fast external store, because USSD sessions span several requests. Watch cold-start count, p99 by hour and the daily bill, and move to always-on servers when steady traffic passes the break-even point (here about 16 times today's).

## Write your own

10. A good answer has a price per use, the full monthly cost of owning (repayment, fuel, repairs), and a break-even set beside the uses you expect.

   Sample, with invented prices: hiring a maize sheller costs 5,000 shillings a bag, and owning one costs 200,000 shillings a month. The break-even is 200,000 / 5,000 = 40 bags. An ordinary month has 12 bags, 60,000 shillings hired, so hire. If a neighbour's crop brought the total to 50 bags, owning would save 50,000 shillings.

   The common mistake is to compare the two costs in the busiest month only, or to forget that an owned machine costs money while it stands idle.

## Price a year

11. Sending is the same every month: 100 x 350 = UGX 35,000, so 420,000 over the year. Storage in month m holds 40 x m GB and costs 4,000 x m: 4,000 in month 1 and 48,000 in month 12. The months 1 to 12 add up to 78, so the year is 78 x 4,000 = UGX 312,000. Storage first costs more than sending in month 9 (36,000 against 35,000). Over this year sending is the larger line, so cut it first: sending each doctor a smaller copy of the scan at half the size saves UGX 210,000. Look again before the second year, when storage is the larger line in every month. The common mistake is to charge storage for only the 40 GB added each month, which gives 48,000 and hides the growth.
