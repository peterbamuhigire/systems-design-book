# Chapter 35 answer key: A short-link and note-sharing service for SMS campaigns

## Lab steps

- **Step 2.** With 200,000 links and 5-character codes (916,132,832 possible), counter codes never collide; random codes without a check collide 20 times (the birthday estimate n²/2N is 21.8), each one a link silently overwritten; checking and retrying loses none, at the cost of 20 retries; 5-character codes taken from a hash of the link collide 27 times.
- **Step 3.** Counter codes are consecutive: from 6laZE anyone can guess 6laZF. Campaign links to private notes must not be guessable.
- **Step 4.** With `--length 4` (14,776,336 codes), random codes collide 1,327 times (estimate 1,353.5) and hash codes 1,329; with `--length 6`, 0 and 0 (estimate 0.4).
- **Step 5.** With clicks skewed as 1/rank, an LRU cache holding 1% of links serves 47.4% of clicks, 5% serves 64.3%, and 20% serves 79.5%. With `--skew 0.7` the same caches serve 10.3%, 24.3% and 47.4%: caching pays only as much as clicks concentrate.
- **Step 6.** After 90 days with 30-day links, lazy expiry alone keeps 179,651 links, 119,651 of them expired, because old campaign links are rarely opened again; a daily sweep keeps exactly the 60,000 live ones.

## Recall

1. A number written with 62 symbols (0-9, A-Z, a-z): 5 characters give 62⁵ ≈ 916 million codes, enough for a counter that runs for years.
2. When n codes are drawn at random from N possibilities, about n²/2N pairs collide: collisions appear long before the space is full (the birthday problem). Check each new code and retry, or use a counter.
3. Expiry by a time-to-live; lazy expiry deletes on read, so a background sweep (or both) is needed to reclaim storage for links nobody opens.

## Apply

4. Random codes need n²/2N below 1, so N must be above n²/2 = 1.25 × 10¹⁵ for 50 million links. 62⁸ is about 2.18 × 10¹⁴, which gives an estimate of 5.7 collisions; 62⁹ is about 1.35 × 10¹⁶, which gives 0.09. So random codes need 9 characters. A counter only needs 62^k to exceed 50 million: 62⁴ is 14.8 million, too few, and 62⁵ is 916 million, so 5 characters. The common wrong answer is to compare 62^k with 50 million for random codes too, which gives 5 characters and about 1,400 collisions (50,000,000² / (2 × 916,132,832)).

## Extend the lab

5. Measured with `python -m solutions.ch35_short_links.extensions`: for under one expected collision, random codes need 7 characters for 1 million links, 8 for 10 million and 9 for 100 million. With 1 million 6-character codes, the run needed 6 retries (estimate 8.8): a check-and-retry makes 6 characters workable.
6. Measured: 1,000,000 random guesses at 200,000 live 5-character codes found 212 live links (expected 200,000/916 million × 1 million ≈ 218); walking forward 10,000 codes from one known counter code found 10,000 of 10,000 live. Random codes need guessing at scale and can be rate-limited (Chapter 5); counter codes can be enumerated. Scramble the counter (a keyed permutation) or use random codes.
7. Measured: with a cache of 1% and a new link taking 30% of clicks from halfway, LRU serves 55.3% of clicks and LFU (keep the links opened most often) 65.2%. LFU keeps the steady favourites when one-off links pass through; it adapts more slowly when popularity shifts, which is why caches often combine the two.

## Diagnose

8. Unique is not the same as unguessable. A counter code can be enumerated: exercise 6 walked forward 10,000 codes from one known code and found all 10,000 live. Scramble the counter with a keyed permutation or use random codes, and rate-limit guessing (Chapter 5).

## Interview question

9. Writes are rare and reads are many, so design for reads. Create codes from a counter (handed out in blocks to each app server so they do not coordinate per link), scrambled so they cannot be enumerated, or random 7–8 character codes with a uniqueness check. Store code → long link and expiry in a key-value store, replicated across regions. Put a cache in front: a small share of hot links serves most clicks. Redirect with 302 if you count clicks, 301 if not. Expire links lazily on read and with a background sweep; count clicks asynchronously. Rate-limit creation and guessing, and scan new links for abuse.

## Write your own

10. A good answer contains: (a) a yearly count of links and where it comes from; (b) the counter length from 62^k ≥ n and the random length from n² / (2 × 62^k) < 1; (c) a choice that names who may open the links.

    Sample: a school sends 2,000 links a year. A counter needs 2 characters (62² = 3,844). Random codes of 3 characters give 2,000² / (2 × 238,328) = 8.4 expected collisions, and 4 characters give 0.14. Fee letters are private, so the school uses random codes, longer than 4 characters to resist guessing, and a sign-in.

    The common mistake is to compare 62^k with n for random codes. That is the test for a counter; random codes collide long before the space is full.
