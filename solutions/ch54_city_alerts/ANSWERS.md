# Chapter 54 answer key: City alerts and public-complaints board

## Lab steps

- **Step 2.** Searching 48,000 posts for "burst pipe" by reading every post finds 169; the inverted index finds the same 169 by reading 6,878 postings, the two words' posting lists. An index built without lower-casing and stripping punctuation finds only 76, because "Burst" and "pipe." are different tokens from "burst" and "pipe". Counting 33,621 distinct words exactly needs 33,621 entries; a 4 × 2,000 Count-Min Sketch (8,000 counters) overcounts the 10 most common words by 41.8 on average, 0.98% of their counts, but overcounts words seen 10 times or fewer by 38.5, 2,474% of their counts. In hour 40 the most mentioned words are water, road and power, as in every hour; ranking against the previous 24 hours puts flood first, followed by two rare words that are noise; in quiet hour 30 the same ranking shows only noise (w90, w28, w25).
- **Step 3.** With `--width 500 --depth 4` (2,000 counters), the overcount on the 10 most common words rises to 4.58% and on rare words to 14,718%: a sketch is for heavy hitters, not rare words.

## Recall

1. A map from each word to the list of posts that contain it; a query reads only its words' lists and intersects them, starting with the shortest.
2. Every overcount comes from other words sharing a counter; taking the minimum over several rows removes most of it, and a count can never be too low.
3. Compare a word's count now with its usual count; a word is trending when it is both common enough to matter and much commoner than usual.

## Extend the lab

4. Measured with `python -m solutions.ch54_city_alerts.extensions`: 4 × 500 counters overcount common words by 4.58% and rare ones by 228.9 (14,718%); 4 × 2,000, by 0.98% and 38.5; 4 × 8,000, by 0.11% and 5.0 (319%); 1 × 8,000, by 0.17% and 35.2. Width cuts error for everyone; depth helps most when the width is right.
5. Measured: requiring at least 30 mentions this hour and at least twice the usual rate, hour 40 trends "flood" alone and quiet hour 30 trends nothing. Both a floor and a ratio are needed.
6. Measured: "burst pipe" finds 169 posts reading 6,878 postings; "water road", two common words, finds 4,275 reading 31,807; "flood bridge" finds 5 reading 1,607. The index holds 279,529 postings for 33,621 words. Common words make long lists; real engines skip through sorted lists or drop very common words.

## Interview question

7. Posts arrive through an API and an SMS short code, are stored with location and category, and published to a stream (Chapter 26). An indexer builds an inverted index with normalised tokens in English and local languages, partitioned by time so old partitions are read-only; search intersects posting lists and ranks by recency and distance. A stream job counts words per area per hour in Count-Min Sketches and flags words both frequent and well above their usual rate; trends go to city staff and to an alerts feed (Chapter 36). Duplicates of the same incident are grouped by place and words, and moderation hides abuse and personal data.
