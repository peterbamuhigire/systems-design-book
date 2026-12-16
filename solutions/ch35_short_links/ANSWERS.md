# Chapter 35 answer key: A short-link and note-sharing service for SMS campaigns

## Lab steps

- **Step 2.** With 200,000 links and 5-character codes (916,132,832 possible), counter codes never collide; random codes without a check collide 20 times (the birthday estimate n²/2N is 21.8), each one a link silently overwritten; checking and retrying loses none, at the cost of 20 retries; the first 5 characters of a hash collide 27 times.
- **Step 3.** Counter codes are consecutive: from 6laZE anyone can guess 6laZF. Campaign links to private notes must not be guessable.
- **Step 4.** With `--length 4` (14,776,336 codes), random codes collide 1,327 times (estimate 1,353.5) and hash prefixes 1,329; with `--length 6`, 0 and 0 (estimate 0.4).
- **Step 5.** With clicks skewed as 1/rank, an LRU cache holding 1% of links serves 47.4% of clicks, 5% serves 64.3%, and 20% serves 79.5%. With `--skew 0.7` the same caches serve 10.3%, 24.3% and 47.4%: caching pays only as much as clicks concentrate.
- **Step 6.** After 90 days with 30-day links, lazy expiry alone keeps 179,651 links, 119,651 of them expired, because old campaign links are rarely opened again; a daily sweep keeps exactly the 60,000 live ones.

## Recall

1. A number written with 62 symbols (0-9, A-Z, a-z): 5 characters give 62⁵ ≈ 916 million codes, enough for a counter that runs for years.
2. When n codes are drawn at random from N possibilities, about n²/2N pairs collide: collisions appear long before the space is full (the birthday problem). Check each new code and retry, or use a counter.
3. Expiry by a time-to-live; lazy expiry deletes on read, so a background sweep (or both) is needed to reclaim storage for links nobody opens.

## Extend the lab

4. Measured with `python -m solutions.ch35_short_links.extensions`: for under one expected collision, random codes need 7 characters for 1 million links, 8 for 10 million and 9 for 100 million. With 1 million 6-character codes, the run needed 6 retries (estimate 8.8): a check-and-retry makes 6 characters workable.
5. Measured: 1,000,000 random guesses at 200,000 live 5-character codes found 212 live links (expected 200,000/916 million × 1 million ≈ 218); walking forward 10,000 codes from one known counter code found 10,000 of 10,000 live. Random codes need guessing at scale and can be rate-limited (Chapter 5); counter codes can be enumerated. Scramble the counter (a keyed permutation) or use random codes.
6. Measured: with a cache of 1% and a new link taking 30% of clicks from halfway, LRU serves 55.3% of clicks and LFU (keep the links opened most often) 65.2%. LFU keeps the steady favourites when one-off links pass through; it adapts more slowly when popularity shifts, which is why caches often combine the two.

## Interview question

7. Writes are rare and reads are many, so design for reads. Create codes from a counter (handed out in blocks to each app server so they do not coordinate per link), scrambled so they cannot be enumerated, or random 7–8 character codes with a uniqueness check. Store code → long link and expiry in a key-value store, replicated across regions. Put a cache in front: a small share of hot links serves most clicks. Redirect with 302 if you count clicks, 301 if not. Expire links lazily on read and with a background sweep; count clicks asynchronously. Rate-limit creation and guessing, and scan new links for abuse.
