# Chapter 54 answer key: City alerts and public-complaints board

## Lab steps

- **Step 2.** Searching 48,000 posts for "burst pipe" by reading every post finds 169; the inverted index finds the same 169 by reading 6,878 postings, the two words' posting lists. An index built without lower-casing and stripping punctuation finds only 76, because "Burst" and "pipe." are different tokens from "burst" and "pipe". Counting 33,621 distinct words exactly needs 33,621 entries; a 4 × 2,000 Count-Min Sketch (8,000 counters) overcounts the 10 most common words by 41.8 on average, 0.98% of their counts, but overcounts words seen 10 times or fewer by 38.5, 2,474% of their counts. In hour 40 the most mentioned words are water, road and power, as in every hour; ranking against the previous 24 hours puts flood first, followed by two rare words that are noise; in quiet hour 30 the same ranking shows only noise (w90, w28, w25).
- **Step 3.** With `--width 500 --depth 4` (2,000 counters), the overcount on the 10 most common words rises to 4.58% and on rare words to 14,718%: a sketch is for heavy hitters, not rare words.

## Recall

1. A map from each word to the list of posts that contain it; a query reads only its words' lists and intersects them, starting with the shortest. Tokens must be normalised (lower case, punctuation stripped) the same way when indexing and searching, or "Burst" and "burst" are different words and the query misses posts (76 found against 169 in the lab).
2. Every overcount comes from other words sharing a counter; taking the minimum over several rows removes most of it, and a count can never be too low.
3. Compare a word's count now with its usual count; a word is trending when it is both common enough to matter and much commoner than usual.

## Apply

4. Road adds 4 to counter 0 of row 1 (7 becomes 11) and to counter 4 of row 2 (3 becomes 7). Water is now min(11, 9) = 9, against a true 7; pipe is min(5, 7) = 5, against a true 3; road is min(11, 7) = 7, against a true 4. All three are too high, because each shares a counter with another word, and none is too low.

## Extend the lab

5. Measured with `python -m solutions.ch54_city_alerts.extensions`: 4 × 500 counters overcount common words by 4.58% and rare ones by 228.9 (14,718%); 4 × 2,000, by 0.98% and 38.5; 4 × 8,000, by 0.11% and 5.0 (319%); 1 × 8,000, by 0.17% and 35.2. Wider rows cut the error for every word. Extra rows are not free: with the same 8,000 counters, one long row did better here than four short ones: far better for common words, slightly for rare ones. Four rows of 8,000 did best, for four times the memory.
6. Measured: requiring at least 30 mentions this hour and at least twice the usual rate, hour 40 trends "flood" alone and quiet hour 30 trends nothing. Both a floor and a ratio are needed.
7. Measured: "burst pipe" finds 169 posts reading 6,878 postings; "water road", two common words, finds 4,275 reading 31,807; "flood bridge" finds 5 reading 1,607. The index holds 279,529 postings for 33,621 words. Common words make long lists; real engines skip through sorted lists or drop very common words.

## Diagnose

8. Overcounts come from other words sharing a counter, and the minimum over several rows removes most of them; with one row there is nothing to take the minimum of. Rare words suffer most, because their true count is small beside what collisions add (Extend 5: 35.2 extra with 1 × 8,000 against 5.0 with 4 × 8,000, which uses four times the memory). Add rows without narrowing them, and treat the sketch as a tool for heavy hitters.

## Interview question

9. Posts arrive through an API and an SMS short code, are stored with location and category, and published to a stream (Chapter 26). An indexer builds an inverted index with normalised tokens in English and local languages, partitioned by time so old partitions are read-only; search intersects posting lists and ranks by recency and distance. A stream job counts words per area per hour in Count-Min Sketches and flags words both frequent and well above their usual rate; trends go to city staff and to an alerts feed (Chapter 36). Duplicates of the same incident are grouped by place and words, and moderation hides abuse and personal data.

## Write your own

10. A good answer contains: (a) the true counts and the counters chosen for each item; (b) both rows after the day, with each estimate the smaller of its two counters; (c) the items whose estimate is too high, explained by the counters they share.

Sample: a stall sells 9 bags of tomatoes, 4 of onions and 6 of beans. In row 1 tomatoes and onions share counter 1 (13) and beans use counter 2 (6). In row 2 tomatoes and beans share counter 3 (15) and onions use counter 0 (4). The estimates are tomatoes 13, onions 4 and beans 6. Only tomatoes are too high, by 4, because both their counters are shared.

The common mistake is to add the two rows or take the larger counter. A counter can only be too high, so the smaller one is always closer to the truth.
