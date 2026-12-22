# Chapter 21 answer key: Database sharding

## Lab steps

- **Step 2.** Members: hash of member 1.01, by district 3.59. District placement deals two districts to each shard in list order, so shard 0 holds Kampala and Wakiso: 45% of members against an average shard's 12.5%, which is 3.6 times the average.
- **Step 3.** A normal day's claims follow the members: hash 1.04, by district 3.61. During the Gulu outbreak: hash 1.03, by district 3.03. The busiest district shard is still the Kampala-Wakiso shard; the outbreak raises the average, so the ratio even falls.
- **Step 4.** With `--outbreak Kampala`, by district reaches 6.66: the shard that was already the busiest takes the surge too. Hashing stays at 1.01. With `--surge 30` (outbreak still in Gulu), by district reaches 5.06 and hashing 1.04.
- **Step 5.** A report of all one district's claims reads 8 shards under hashing (a scatter-gather) and 1 under district placement. One member's history reads 1 shard either way, but under district placement only after looking up the member's district in a directory.
- **Step 6.** With `--shards 4`: hash 1.00, 1.01 and 1.01; by district 2.32, 2.33 and 1.76. Fewer shards hide the skew somewhat (four districts each), but district placement is still more than twice as uneven.

## Recall

1. Sharding splits the rows, so each shard holds a different part and writes are divided. Replication keeps full copies of the same rows, which helps reads and survives a lost machine but does not divide the writes. Hash sharding spreads keys evenly and keeps one key's data on one shard, but scatters any range or group query across every shard. Range sharding keeps ranges and groups together, so such queries touch one shard, but its balance depends on how the data is distributed across the ranges.
2. A key the application can name for nearly every query (here the member number), with many distinct values and no single value much hotter than the rest.
3. Cross-shard queries (scatter-gather), cross-shard transactions, hot shards, resharding as data grows, and losing database-level joins and unique constraints across shards.

## Apply

4. A district holding 30% on one shard of four, whose fair share is 25%, gives 30 / 25 = 1.2 at best, because the shard cannot hold less than the whole district. Hashing the member gives close to 1.0 (the lab measured 1.01 for 8 shards). The common wrong answer is 1.0 for any placement, because four shards "are equal": equal shard count is not equal load.

## Extend the lab

5. Measured with `python -m solutions.ch21_sharding.extensions`: placing the largest district first on the emptiest shard gives a members spread of 2.01 (from 3.59) and 2.98 during the Gulu outbreak. Kampala alone holds 25% of members, twice an average shard's share, so no whole-district placement can do better than 2.0.
6. Measured: shard by district first, then by a hash of the member within it, giving Kampala and Wakiso two shards each: members 1.21, but 3.20 during the Gulu outbreak, because Gulu still sits on one shard. Any placement that keeps a district whole puts that district's surge on one shard; only hashing within the district spreads it.
7. Measured, with each shard answering in a lognormal time (median 20 ms): a query touching 1 shard has p50 20.1 ms and p99 64.6 ms; 8 shards, 40.2 and 91.4 ms; 16 shards, 47.5 and 101.7 ms. A scatter-gather waits for its slowest shard, so its median moves towards the single-shard tail.

## Diagnose

8. Equal numbers of districts do not give equal load. Districts differ in size (Kampala alone holds 25% of members), and a surge lands on whichever shard holds that district. Even with the load-aware placement of exercise 5, the busiest shard carries 2.98 times the average during the Gulu outbreak. Keep a district whole and its surge stays on one shard; only a key that spreads members (a hash of the member) spreads it.

9. The key grows in order, so range placement sends every new registration to the last shard, which takes all the writes while seven sit idle; testing with a small, spread-out sample hid it. Fix: begin the key with a hash of the phone number (or use hash placement), and keep the date in a second column with its own index for date queries. The cost is that a range scan over dates no longer reads one shard.

## Interview question

10. Shard claims by a hash of the member number: claims are written and read per member, the key is in every request, and hashing keeps both data and outbreaks spread. Use many logical shards (say 256) mapped to fewer machines, so moving a logical shard rebalances without rehashing (Chapter 15). District reports become scatter-gather queries; serve them from a separate reporting store fed by a change stream (Chapter 10), not from the shards. Keep reference data (clinics, tariffs) replicated to every shard. Avoid cross-shard transactions by keeping each claim's writes on its member's shard; where two shards must change together, use an idempotent, resumable workflow (Chapter 6). Watch per-shard load, not just the total.

## Write your own

11. A good answer finds a new average after the surge, compares each placement with it, and says how reports by area will still be made.

    Sample: a health centre has 2,000 patients in four parishes: 900, 500, 400 and 200. The average is 500, so the busiest shard by parish is 900 / 500 = 1.8 times the average. If demand from the largest parish doubles, the loads are 1,800, 500, 400 and 200; the average is 725 and the ratio 2.5. Hashing the patient number gives close to 1.0 both times. The centre chooses the patient number and builds the parish report from a nightly summary.

    The common mistake is to keep the old average after the surge, which gives 1,800 / 500 = 3.6.
