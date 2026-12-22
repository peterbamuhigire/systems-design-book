# Chapter 51 answer key: Photo marketplace for second-hand goods

## Lab steps

- **Step 2.** The id 250047937643759623 decodes to day 345 of 2026, logical shard 1234, sequence 7, with no lookup; an id made 1 ms later on another shard is larger, so ids sort by time. Growing from 4 to 5 databases moves 79.9% of rows if rows are placed by id mod the number of databases, 49.9% if contiguous ranges of logical shards are re-split, and 20.0% with a shard map in which the new database takes every fifth logical shard. A feed of 30 listings downloads 90.0 MB as originals, 2.3 MB at 640 px and 0.2 MB as thumbnails. For 1 million listings of 4 photos, making every variant at upload stores 13,566 GB; making the large variant only on first open stores 12,522 GB. At 3,000 likes a second, one counter row (1 ms per write, so 1,000 writes a second at most) leaves a p99 wait of 20,010 ms and 20,214 likes queued after 10 s; 8 rows give a p99 wait of 2 ms, at the cost of reading 8 rows per view.
- **Step 3.** With `--shards 4 --likes-per-s 6000`: one row leaves 50,128 likes queued; 4 rows (4,000 writes a second at most) still fall behind, with 20,132 queued and a p99 wait of 5,052 ms.

## Recall

1. Its creation time (to the millisecond), its logical shard and a sequence number within that millisecond; the shard tells the app which database holds the row without a lookup.
2. Each photo is stored in a few sizes; a client asks for the smallest that fills its screen, so a feed costs a fraction of the originals.
3. Splitting one hot counter into several rows, each taking a share of the writes; a read adds the rows up.

## Apply

4. Milliseconds: 1,000 x 2^23 = 8,388,608,000. Shard: 5 x 2^10 = 5,120. Sequence: 3. The id is 8,388,608,000 + 5,120 + 3 = 8,388,613,123. To read the shard back, shift right by 10 (8,192,005) and keep the low 13 bits: 8,192,005 mod 8,192 = 5.

## Extend the lab

5. Measured with `python -m solutions.ch51_photo_marketplace.extensions`: 40 bits of milliseconds last 34.8 years, to 2061; 10 bits of sequence allow 1,024,000 ids a second per logical shard. A shard that needs more must wait for the next millisecond.
6. Measured: keeping originals takes 13,566 GB; keeping only the variants (with 1,280 px as the largest) takes 1,566 GB. Originals are 88% of storage; move them to a cold tier (Chapter 50) or drop them after processing.
7. Measured: at 6,000 likes a second, 4, 8 and 16 rows give a p99 wait of 5,052, 8 and 2 ms (20,132, 12 and 3 likes still queued). Adding likes up in memory and writing every 100 ms needs 10 writes a second but loses up to 600 likes in a crash; every 1,000 ms, 1 write a second and up to 6,000 lost. For likes, a small loss is acceptable; for payments it is not.

## Diagnose

8. If one row takes at most 1,000 writes a second, 4 rows take at most 4,000, still below 6,000, so writes queue without end: 20,132 likes wait and the p99 wait is 5,052 ms (Extend 7). Rows must be sized to the peak rate with spare room; 8 or 16 rows cope. Each extra row also adds a read.

## Interview question

9. Listings and photos are stored in sharded databases keyed by shard-aware ids (Chapter 46), with a shard map so databases can be added. Sellers upload photos straight to object storage; a processing job makes thumbnail, feed and large variants and moves originals to cold storage. Buyers' feeds come from a search index by category and area (Chapter 54), served with photo URLs through a CDN (Chapter 40) at the size the phone needs. Likes go through a queue to sharded counters, with an approximate count shown and the exact one settled later. Chat between buyer and seller uses Chapter 48; reports and moderation queues catch stolen photos and scams.

## Write your own

10. A good answer contains: (a) a bit count and a largest value for each field, checked against real needs; (b) one id built by shifting and adding; (c) the place read back by shifting right and keeping the low bits.

Sample: a farm labels harvest bags at up to 16 stores: 24 bits of minutes (almost 32 years), 4 bits of store and 8 bits of sequence (256 bags a minute in each store). Minute 10,000, store 3, sequence 12 gives 10,000 × 4,096 + 3 × 256 + 12 = 40,960,780. Shifting right by 8 gives 160,003, whose low 4 bits are 3, the store.

The common mistake is to give a field only enough bits for today. With 2 bits for the store, the fifth store has no number.
