---
title: "A photo marketplace for second-hand goods"
description: "Design an id, map shards to databases, choose photo sizes and spread a hot counter. A worked example, plain explanations and a lab to run yourself."
chapter: 51
part: 6
needs: [45, 46, 50]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-22
---

*Needs: [Chapter 45](ch:45) (a ring places keys on nodes), [Chapter 46](ch:46) (an id generator packs time, node and sequence) and [Chapter 50](ch:50) (storage tiers hold what is rarely read). You will meet: shard-aware id, shard map, image variant, hot counter. Time: about 1.5 hours to read, 1 hour for the lab.*

![Two scenes side by side. On the left a man photographs a plain wooden chair in the yard outside a house. On the right a woman, seen from behind in her own room, looks at the same chair on her phone.](../images/ch51-opening.svg)

**Opening picture.** One used chair, one photo. The listing must reach a buyer across the city quickly, at a size that suits a small screen.

## 51.1 The problem: Listings must be spread over many databases, photos must fit a phone and one viral listing must not stall its counter

A marketplace lets people sell second-hand goods (phones, furniture, school uniforms, motorcycle parts) by posting a few photos and a price. Buyers scroll a feed of listings on their phones and like the ones they want. Millions of listings must be spread across several databases, photos taken on 12-megapixel phones must reach buyers on mobile data, and a listing that goes viral can collect thousands of likes a second.

The marketplace must find any listing's database without a lookup, add databases without moving most of the data, send each phone a photo no larger than it needs, and count likes on a hot listing without a queue building behind one row. The question: how can an id carry its shard, a photo fit a phone and a hot listing take thousands of likes a second?

## 51.2 Learning goals: Design an id, map shards to databases, choose photo sizes and spread a hot counter

By the end of this chapter you will be able to:

- design a 64-bit id that carries its creation time and its shard;
- separate logical shards from physical databases with a shard map;
- choose and store image variants, and measure what they save;
- explain why one hot counter row limits throughput;
- spread a counter over several rows, or buffer it, and state what each costs.

## 51.3 Core ideas: An id that carries its shard, a shard map, image variants and a split counter

**Shard-aware id.** A listing id packs three fields into 64 bits: milliseconds since the service's own epoch, a logical shard number and a sequence within that millisecond. Ids sort by time, and the shard can be read from the id itself.

**Shard map.** There are many more logical shards (8,192) than databases. A small shard map says which database holds each logical shard. Adding a database moves whole logical shards and updates the map; no id changes.

This is drawn in Figure 51.1.

![A bar of 64 bits is drawn to scale for the listing id 250,047,937,643,759,623: 1 bit that stays 0, 40 bits of time holding 29,808,037,000 milliseconds, 13 bits of logical shard holding 1234 and 10 bits of sequence holding 7. The shard field leads down to the shard map, which sends each logical shard to a database. When a fifth database, number 4, is added, shard 1234 moves to it from database 2; the other two shards shown stay where they were. Bars give the rows that move when 4 databases become 5: 79.9% with id mod databases, 49.9% with ranges of shards and 20.0% with the shard map.](../images/ch51-figure-51-1.svg)

**Figure 51.1.** A listing id holds a time, a logical shard and a sequence number. The shard map turns the logical shard into a database, so adding a database moves few rows. Source: section 51.3 and the lab in section 51.7.

**Image variant.** Each photo is stored in a few sizes (thumbnail, feed, large). A client asks for the smallest that fills its screen.

**Hot counter.** Every like on one listing updates one row, and each update holds that row's lock. One row can take only as many likes a second as it can finish writes. Splitting the counter into several rows spreads the writes; a read adds the rows up.

*Takeaway.* Put the shard in the id and map shards to databases, so growth moves whole shards and never changes an id; split a hot counter across rows.

## 51.4 Worked example: Time, shard and sequence shift into one id, 250,047,937,643,759,623, and the shard reads back

Build the id of a listing created 345 days and 37 seconds after the epoch, on logical shard 1234, as the 8th listing in that millisecond (sequence 7). Table 51.1 builds it.

**Table 51.1.** An id built from time, shard and sequence

| Field | Value | Shifted into place |
| --- | --- | --- |
| Milliseconds | 345 × 86,400,000 + 37,000 = 29,808,037,000 | × 2^23 = 250,047,937,642,496,000 |
| Logical shard | 1234 | × 2^10 = 1,263,616 |
| Sequence | 7 | 7 |
| Id |  | 250,047,937,643,759,623 |

To read the shard back, shift right by 10 and keep the low 13 bits: 1234.

*Steps to check the table.*

1. Milliseconds: 345 × 86,400,000 + 37,000 = 29,808,037,000, shifted left by 23 bits.
2. The logical shard 1234 is shifted left by 10 bits and adds 1,263,616.
3. The sequence 7 is added as it is, giving 250,047,937,643,759,623; shifting right by 10 and keeping 13 bits gives back 1234.

*Try it with.* A listing is on logical shard 2 and is the 4th in its millisecond (sequence 3). Take the time field as zero. What is the id, and what do you get when you read the shard back?

## 51.5 Trade-offs in practice: Id bits, eager or lazy variants, counter rows and buffered likes

- *Bits for time, shard and sequence.* More shard bits allow more logical shards; fewer time bits run out sooner.
- *Eager or lazy variants.* Making every size at upload costs storage for photos nobody opens; making them on demand slows the first view. Choose eager when storage is cheap and first views must be fast; choose lazy when most photos are never opened.
- *Counter rows.* More rows take more writes a second but make every read add more rows up. Choose more rows when a few listings go viral; one row is enough while no listing gets more than a few likes a second.
- *Buffering likes.* Adding likes up in memory cuts writes to a few a second but loses the buffer in a crash.

## 51.6 Common mistakes: Four ways a marketplace moves too many rows, sends too many bytes or queues likes

- *Sharding by id mod the number of databases.* Adding one database moves most rows.
- *Serving originals to phones.* A feed of 30 photos becomes 90 MB.
- *One counter row for a popular item.* Writes queue behind the row lock and the queue never drains.
- *Exact counts where approximate will do.* A like count can lag by a second; an account balance cannot.

## 51.7 The lab: Ids, photo sizes and a hot listing

*Goal.* Build and decode shard-aware ids and measure how many rows move when a database is added; compare the data a feed downloads at three photo sizes; count 3,000 likes a second on one listing with one counter row and with eight.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch51_photo_marketplace/marketplace_lab.py` in the companion repository. A phone photo is 4,000 × 3,000 pixels at about 0.25 bytes per pixel. Each like's write holds its row's lock for 1 ms. Random choices use a fixed seed.

The counter simulation:

```python
def likes(rate=3000, seconds=10, shards=1, write_ms=1.0, seed=510):
    """A listing receives `rate` likes a second. Each like is a write to one
    counter row that holds a lock for `write_ms`; with shards, a like goes to a
    random one of `shards` rows and a read sums them. Returns (p99 wait ms,
    likes still queued at the end, rows read per view)."""
    rng = random.Random(seed)
    free_at = [0.0] * shards
    waits, t, end = [], 0.0, seconds * 1000
    while True:
        t += rng.expovariate(rate / 1000)
        if t > end:
            break
        s = rng.randrange(shards)
        start = max(t, free_at[s])
        waits.append(start - t)
        free_at[s] = start + write_ms
    waits.sort()
    queued = sum(max(0.0, f - end) / write_ms for f in free_at)
    return waits[int(0.99 * len(waits))], round(queued), shards
```

*Steps.*

1. Run `python -m labs.ch51_photo_marketplace.marketplace_lab`.
2. Decode the sample id; compare the rows moved by the three ways of adding a database; compare feed sizes and storage; compare one counter row with eight.
3. Double the likes and halve the rows: `--shards 4 --likes-per-s 6000`.

*Results to expect.* Table 51.2 gives the results (from the lab, default seeds).

**Table 51.2.** Lab results: ids, photo sizes and a hot listing

| Run | Result |
| --- | --- |
| Part A, decode id 250047937643759623 | day 345 of 2026, logical shard 1234, sequence 7 |
| Part A, 4 to 5 databases | rows moved: id mod databases 79.9%; shard ranges re-split 49.9%; shard map 20.0% |
| Part B, feed of 30 listings | originals 90.0 MB; 640 px 2.3 MB; thumbnails 0.2 MB |
| Part B, 1 million listings × 4 photos | every variant at upload 13,566 GB; large on first open 12,522 GB |
| Part C, 1 counter row | p99 wait 20,010 ms; 20,214 likes still queued |
| Part C, 8 counter rows | p99 wait 2 ms; 4 likes still queued; a view reads 8 rows |
| `--shards 4 --likes-per-s 6000` | 1 row: 50,128 queued; 4 rows: 20,132 queued, p99 wait 5,052 ms |

A shard map moves a fifth of the rows instead of four-fifths; the feed variant is about a fortieth of the originals; and one row can absorb only 1,000 likes a second, so at 3,000 the queue grows by 2,000 every second.

*When your result differs.* The ids, photo sizes and like times are computed from fixed inputs, so Table 51.2 must match exactly. If it differs, check `--shards` and `--likes-per-s`; the last row of the table uses other values on purpose.

*Limits of the lab.* Photo sizes are computed from pixels and an assumed bytes-per-pixel, not from real images. The row lock is modelled as 1 ms, and there is no real database, no resize service and no photo that is edited after upload.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can decode an id by hand.
- [ ] I can explain why lazy large variants save so little here.
- [ ] I can say how many counter rows 6,000 likes a second need, and why.

## 51.8 Exercises and review questions: Recall the mechanisms, build an id, extend the lab

The answers are under Chapter 51 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What does a shard-aware id contain, and what does each part give you?
2. Why store several sizes of each photo?
3. What is a sharded counter, and what does it cost on reads?

*Apply*

4. Using the layout of Table 51.1, build the id of the 4th listing (sequence 3) made on logical shard 5, exactly 1,000 ms after the epoch. Then read the shard back from the id.

*Extend the lab*

5. How many years do 40 bits of milliseconds last, and how many ids a second can one logical shard make?
6. How much storage do the originals take compared with the variants?
7. At 6,000 likes a second, compare 4, 8 and 16 counter rows; then compare buffering likes in memory and writing every 100 ms or 1,000 ms.

*Diagnose*

8. A team splits the like counter over 4 rows for 6,000 likes a second and says the hot counter is fixed. Find the error.

*Interview question*

9. "Design a marketplace where people sell second-hand goods with photos, and buyers browse and like listings on their phones."

*Write your own*

10. Design a number for labelling things made at several places, such as harvest bags, photos or samples. Give bits to time, place and sequence, and state the largest value each field holds. Build one id, then read the place back out of it.

## 51.9 Design record: A decision record for the marketplace

The artefact here is a decision record (template in Appendix A). Table 51.3 fills one from the lab results and the answer-key extensions.

**Table 51.3.** Decision record for the marketplace

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Listing id | Time, logical shard and sequence packed into 64 bits | The shard reads back with no lookup; 40 bits of milliseconds last 34.8 years and a logical shard can make 1,024,000 ids a second (from the lab and `solutions/ch51_photo_marketplace/extensions.py`) | A shard needs more than 1,024,000 ids a second, or the epoch nears its end |
| Placement | 8,192 logical shards and a shard map | Growing from 4 to 5 databases moves 20.0% of rows against 79.9% for id mod databases (from the lab, default seed) | Logical shards run short, or one logical shard grows too big for a database |
| Photos | Thumbnail, feed and large variants; originals moved to a cold tier | A feed of 30 listings costs 2.3 MB at 640 px against 90.0 MB as originals; originals are 88% of storage, 13,566 GB against 1,566 GB for variants only (from the lab and the answer-key extensions) | Buyers ask for zoom beyond the largest variant |
| Likes | A counter spread over 8 rows | At 3,000 likes a second the p99 wait is 2 ms against 20,010 ms for one row, and a view reads 8 rows; at 6,000 a second 4 rows wait 5,052 ms and 8 rows wait 8 ms (from the lab and the answer-key extensions) | The like rate doubles, or a lost like starts to matter |

Now do the same for your own system.

## 51.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Generate ids by the rules of [Chapter 46](ch:46), including refusing to issue when the clock steps back. Let sellers upload straight to object storage and make the variants in a queue ([Chapter 26](ch:26)); move originals to a cold tier ([Chapter 50](ch:50)). Moving a logical shard is a copy, a short pause on writes and a change to the shard map. Show an approximate like count and settle the exact one later; keep exact counts for money. Serve photos through a delivery network ([Chapter 40](ch:40)) at the size the phone needs. Moderation, reports of stolen photos and takedown are part of the product.

*Review checklist.*

- Can the shard be read from the id with no lookup?
- Are there many more logical shards than databases, with a shard map?
- Does the client ask for the smallest variant that fills its screen?
- Are originals in a cold tier, or deleted by policy?
- Is any counter written by many users at once split or buffered?
- Is a lost like acceptable, and is that written down?

*Failure stories.* The lab's own first design kept every like in one counter row: at 3,000 likes a second the p99 wait was 20,010 ms and 20,214 likes were still queued after 10 s (from the lab, default seed). Source: the lab, not an outside incident.

*Further reading.* Instagram Engineering, "Sharding & IDs at Instagram", 2011 (41-bit time, 13-bit logical shard and 10-bit sequence, and thousands of logical shards on few databases). Chapter 46 builds a time-ordered id generator; [Chapter 45](ch:45) compares ways to place keys on nodes.

## 51.11 Summary: An id with its shard, a shard map, a few photo sizes and a split counter each remove one cost

- Put the time and the logical shard in the id; keep a shard map from logical shards to databases.
- Store a few photo sizes and serve the smallest that fills the screen.
- One row takes one write at a time: shard hot counters or buffer them, and choose by what a loss would cost.

Further reading: Instagram Engineering, "Sharding & IDs at Instagram", 2011 (41-bit time, 13-bit logical shard and 10-bit sequence, and thousands of logical shards on few databases). [Chapter 46](ch:46) builds a time-ordered id generator; [Chapter 45](ch:45) compares ways to place keys on nodes.
