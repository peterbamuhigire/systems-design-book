---
title: "A short-link and note-sharing service for SMS campaigns"
description: "A web address can use up most of one SMS. Size a code, predict collisions and clear out old links, then test it in a lab you run yourself."
chapter: 35
part: 5
needs: [5, 14]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-22
---

*Needs: [Chapter 5](ch:5) (a limiter slows anyone who tries many guesses) and [Chapter 14](ch:14) (a cache keeps the hot items and evicts the rest). You will meet: Base62, birthday estimate, lazy expiry, sweep. Time: about 1.5 hours to read, 1 hour for the lab.*

![Outside a village clinic a health worker hands a short orange slip to an older woman seated on a bench. From the health worker's other hand hangs a paper strip so long that it trails away in waves along the ground.](../images/ch35-opening.svg)

**Opening picture.** A long web address could fill the message. A short code leaves room for the words and still leads to the same page.

## 35.1 The problem: A web address can use up most of one SMS

A short message (SMS) carries 160 characters. A health campaign, a savings group or a school that wants to send a link to a form or a note cannot spend 90 of them on a web address. A short-link service turns a long link into a code of a few characters, sends readers on to the long link when they tap the code, and forgets the link when the campaign ends.

Codes must be short, unique and hard to guess. Millions of taps must be answered quickly, although a few links get most of them. Links nobody will open again must be cleared out. The question: how long must a code be to stay unique, cheap to serve and easy to clear out?

## 35.2 Learning goals: Size a code, predict collisions and clear out old links

By the end of this chapter you will be able to:

- write numbers in Base62 and size a code for a number of links;
- predict collisions among random codes with the birthday estimate, and avoid them;
- explain why consecutive codes can be enumerated;
- size a cache from how concentrated reads are;
- choose between lazy expiry and a sweep.

## 35.3 Core ideas: Short codes collide early, bunched reads reward a cache and old links need a sweep

*Requirements first.* Creating links is rare: a campaign makes a few thousand. Opening them is common, and bunched: most taps come in the hours after an SMS goes out. So the service is read-heavy, the read path must be fast and always available, and a write can take a few milliseconds more.

**Base62.** Base62 writes a number with 62 symbols: the digits and both cases of the alphabet. Five characters give 62⁵ ≈ 916 million codes, seven give 3.5 trillion. *Three ways to make a code.* Count (Base62 of a counter, which never collides), draw at random, or take part of a hash of the long link (the same link always gets the same code).

**Birthday estimate.** The birthday estimate says that drawing n codes at random from N possible codes gives about n²/2N pairs that collide: 200,000 codes of five characters already give about 22. A collision without a check silently replaces someone's link. Check each new code and draw again, or use a counter.

*Guessable codes.* Counter codes are consecutive, so anyone holding one can walk to the next thousand. If links lead to private notes, scramble the counter (a keyed permutation of it) or use random codes long enough that guessing is hopeless, and limit how fast anyone can try ([Chapter 5](ch:5)).

*Read path.* Taps follow popularity: a few links take most of them. A cache in front of the store ([Chapter 14](ch:14)) that holds the hot links answers most taps without touching the database. Redirect with Hypertext Transfer Protocol (HTTP) 302 if you want to count every tap; a 301 lets browsers skip the service next time.

*Expiry.* Each link has a time to live (TTL), as in Chapter 14.

**Lazy expiry.** Lazy expiry deletes a link only when someone opens it after it has expired. Old campaign links are rarely opened, so most are never deleted.

**Sweep.** A sweep is a periodic scan that deletes every expired link, whether or not anyone opens it.

This is drawn in Figure 35.1.

![Two paths share one store of codes and long links. On the write path, once per link, a campaign gives a long link to the link service, which makes the code 6laZE and stores both. On the read path, once per tap, a reader's phone asks the link service for 6laZE. The service looks in a small cache of hot links first and asks the store only on a miss, then answers with a 302 redirect to the long link. A daily sweep deletes expired links from the store. Bars below show the share of taps the cache answers: 47.4% when it holds 1% of links, 64.3% when it holds 5% of links, 79.5% when it holds 20% of links.](../images/ch35-figure-35-1.svg)

**Figure 35.1.** The write path makes and stores a code once, and the read path checks a small cache before the store. Follow the two paths separately: a link is written once and may be read many times. Source: section 35.3 and the lab in section 35.7.

The write path runs once per link; the read path runs once per tap, and a cache holding 5% of links keeps most taps away from the store.

*Takeaway.* Size the code for the number of links with the birthday estimate, cache the few hot links that take most taps, and sweep expired links because lazy expiry never reaches the ones nobody opens.

## 35.4 Worked example: Ten million links need a five-character counter or an eight-character random code

A national campaign service expects 10 million links a year, kept for a year. The sizes are worked out in Table 35.1.

**Table 35.1.** Sizing the short-link service: code length, storage and peak taps

| Question | Working | Answer |
| --- | --- | --- |
| Counter code length | 62⁴ = 14.8 million covers a year; 62⁵ = 916 million covers decades | 5 characters |
| Random code length for under 1 expected collision | n²/2N < 1 with n = 10 million: 62⁷ gives 14, 62⁸ gives 0.23 | 8 characters, or 7 with a check |
| Storage | 10 million × about 300 bytes (assumption) | about 3 GB |
| Peak taps | 2 million SMS sent in an hour, 10% tapped in the first 10 minutes (assumption) | about 330 taps a second |

At 330 taps a second, one database could cope, but a cache costs little and protects the store from the next, bigger campaign.

*Steps to check the table.*

1. 62⁴ is 14.8 million, which covers 10 million links in a year, so a counter needs 4 characters (5 leaves room for decades).
2. For random codes, expected collisions are n²/2N with n = 10 million; 62⁷ gives 14 and 62⁸ gives 0.23, so use 8 characters.
3. Storage is 10 million × 300 bytes = 3 GB; the peak is 10% of 2 million = 200,000 taps in 600 seconds, about 330 a second.

*Try it with.* A school expects 500,000 links in a year. How many characters does a counter code need, and how many does a random code need to expect fewer than 1 collision?

## 35.5 Trade-offs: Short and coordinated against long and independent

- *Counter against random codes.* Counters are short and never collide, but need one source of numbers (hand out blocks of numbers to each server) and are guessable unless scrambled. Random codes need no coordination but must be longer or checked. Choose this when you can run one source of numbers and guessing is no harm; choose random codes when many servers must issue codes with no coordination.
- *Hash codes.* The same long link gets the same code, which saves storage when many people shorten the same link, but two campaigns can no longer track their taps separately.
- *301 against 302.* A permanent redirect is cached by browsers and saves load; a temporary one lets you count taps and change the target. Choose 301 when load matters more than counts; choose 302 when the campaign must count taps or change a target.
- *Lazy expiry against a sweep.* Lazy expiry costs nothing extra on reads; a sweep costs a scan but frees the storage.

## 35.6 Common mistakes: Four ways a short-link service loses, leaks or hoards links

- *Random codes with no uniqueness check.* Collisions start long before the space is full. Fix: check each new code and draw again.
- *Taking the leading characters of a big number written in Base62.* Leading digits are uneven, so codes collide more than the estimate says (the lab's first version made exactly this mistake). Fix: take the number modulo 62 to the power of the length.
- *Consecutive codes for private notes.* Anyone can enumerate them. Fix: scramble the counter or use long random codes.
- *Relying only on lazy expiry.* Links nobody opens stay forever. Fix: add a sweep.

## 35.7 The lab: Make codes three ways, cache the taps and expire old links

*Goal.* Make 200,000 codes three ways and count collisions; serve 500,000 skewed taps through a least-recently-used (LRU) cache of three sizes; and run 90 days of campaigns with lazy expiry and with a daily sweep.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch35_short_links/short_link_lab.py` in the companion repository. Every random choice uses a fixed seed.

Base62 and random codes with an optional check:

```python
def base62(n):
    """Write a non-negative integer in Base62: 0-9, A-Z, a-z."""
    if n == 0:
        return ALPHABET[0]
    out = []
    while n:
        n, r = divmod(n, 62)
        out.append(ALPHABET[r])
    return "".join(reversed(out))

def counter_codes(n, start=100_000_000):
    """Codes from a counter: never collide, but the next one is easy to guess."""
    return [base62(start + i) for i in range(n)]

def random_codes(n, length, rng, retry):
    """Random codes of a fixed length. Without a check, two links can get the
    same code and the second overwrites the first."""
    taken, codes, collisions = set(), [], 0
    for _ in range(n):
        code = "".join(rng.choice(ALPHABET) for _ in range(length))
        while code in taken:
            collisions += 1
            if not retry:
                break
            code = "".join(rng.choice(ALPHABET) for _ in range(length))
        taken.add(code)
        codes.append(code)
    return codes, collisions
```

*Steps.*

1. Run `python -m labs.ch35_short_links.short_link_lab`.
2. In Part A, compare the collisions of the four ways to make a code with the birthday estimate.
3. Look at the counter codes printed. What can someone holding one of them do?
4. Try shorter and longer codes: `--length 4`, then `--length 6`.
5. In Part B, record the hit ratio of each cache size; then make taps less concentrated: `--skew 0.7`.
6. In Part C, compare the links stored after 90 days with lazy expiry and with a daily sweep.

*Results to expect.* Table 35.2 gives the results (from the lab, default seeds).

**Table 35.2.** Lab results: collisions, cache hit ratio and expiry

| Run | Result |
| --- | --- |
| Part A (5 characters) | counter 0; random unchecked 20 collisions (estimate 21.8); checked 0 lost, 20 retries; hash prefix 27 |
| `--length 4` | random 1,327 collisions (estimate 1,353.5); hash prefix 1,329 |
| `--length 6` | random 0 (estimate 0.4); hash prefix 0 |
| Part B | cache of 1%, 5%, 20% of links: hit ratio 47.4%, 64.3%, 79.5% |
| `--skew 0.7` | hit ratio 10.3%, 24.3%, 47.4% |
| Part C | lazy only: 179,651 links stored, 119,651 expired; daily sweep: 60,000 stored, 0 expired |

Collisions follow the birthday estimate, a cache's value follows how concentrated taps are, and lazy expiry alone keeps two dead links for every live one.

*When your result differs.* The seeds are fixed, so the counts in Table 35.2 must match exactly. If they differ, check that you left `--length` and `--skew` at their defaults for the main run; the hit ratios change only with `--skew` or the cache sizes.

*Limits of the lab.* The store is a dictionary in one process and the taps are drawn from a made-up skew, not from real campaigns. The lab does not screen links for abuse, serve real redirects or test a store shared by many servers.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can work out a code length for a number of links.
- [ ] I can say why a 1% cache answers nearly half the taps in one run and a tenth in the other.
- [ ] I can explain why lazy expiry leaves old links behind.

## 35.8 Exercises: Recall the pieces, size a code, extend the lab

The answers are under Chapter 35 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What is Base62, and how many codes do five characters give?
2. What is the birthday estimate, and what does it say about random codes?
3. How do links expire, and why is lazy expiry not enough?

*Apply*

4. A campaign expects 50 million links. How many characters do random codes need for under one expected collision, and how many characters does a counter need?

*Extend the lab*

5. How many characters do random codes need for under one expected collision with 1 million, 10 million and 100 million links? How many retries does a check need for 1 million 6-character codes?
6. Guess 1,000,000 random 5-character codes against 200,000 live ones, and walk forward 10,000 codes from one known counter code. How many live links does each find?
7. A new link takes 30% of all taps from halfway through Part B's stream. Compare an LRU cache of 1% with a least-frequently-used (LFU) cache (keep the links opened most often).

*Diagnose*

8. A team uses 6-character counter codes for private notes, saying the codes are short and unique, so they are safe. Find the error.

*Interview question*

9. "Design a link shortener for SMS campaigns that handles a national campaign's taps, keeps private notes private, and cleans up after itself."

*Write your own*

10. Choose notices from a school, church or clinic you know that are sent with a link. Estimate the links made in a year. Work out the code length for a counter and for random codes with fewer than one expected collision, and choose one with a reason.

## 35.9 Design record: A decision record for the short-link service

The artefact here is a decision record (template in Appendix A). Table 35.3 fills one from the lab results and the answer-key extensions.

**Table 35.3.** Decision record for the short-link service

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Code | Random, with a uniqueness check | At 5 characters, 20 collisions unchecked (estimate 21.8), 0 links lost when checked, at the cost of 20 retries (from the lab, default seeds) | Codes may be guessable, or one source of numbers is cheap |
| Length | 8 characters for 10 million links | 62⁸ gives 0.23 expected collisions at 10 million links; 7 characters give 14 (from the worked example) | The link count passes 20 million (9 characters) |
| Private notes | Random codes, rate-limited | 1,000,000 guesses found 212 of 200,000 live links; walking a counter found 10,000 of 10,000 (from `solutions/ch35_short_links/extensions.py`) | Notes need real access control, not only an unguessable code |
| Cache | LRU holding 5% of links | Hit ratio 64.3% at 5% and 79.5% at 20%; only 24.3% at 5% when taps are less concentrated (from the lab) | Taps spread out (`--skew 0.7` gives 24.3%) |
| Eviction | Combine LRU and LFU | With a new link taking 30% of taps, LRU 55.3% against LFU 65.2% (from the extensions) | Popularity shifts faster than a steady favourite list |
| Redirect | 302 | Counts every tap and lets a link change target; the cost is a request for every tap | Counting stops mattering, so 301 saves load |
| Expiry | Daily sweep as well as lazy | 60,000 links stored after 90 days, against 179,651 with lazy expiry alone, 119,651 of them dead (from the lab) | Storage is free and records must be kept |

Now do the same for your own system.

## 35.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* A short link outlives its campaign: people keep old SMS messages, so decide what a dead code shows (a page that says the link has expired, not an error). Keep the mapping from code to link in a store that is backed up, since losing it breaks every link ever sent. Block links to known bad addresses, because attackers use shorteners to hide where a link leads. Count taps in a separate, asynchronous path so that a slow counter never slows a redirect.

*Review checklist.*

- Is every random code checked against the codes already issued?
- Is the code long enough for the link count, using the birthday estimate?
- Can anyone walk from one code to the next?
- Is the cache sized from measured concentration of taps, not guessed?
- Does the redirect status match whether you count taps?
- Does a sweep run, and does it have a time limit and a rate limit?
- Does an expired code show a clear page?
- Is the code-to-link store backed up and restorable?

*Failure stories.* In 2016 Martin Georgiev and Vitaly Shmatikov studied the short links that two large cloud services used for shared files and maps. The codes were short enough to be guessed by scanning, and scans found private documents. Source: Georgiev and Shmatikov, "Gone in Six Characters: Short URLs Considered Harmful for Cloud Services", 2016, abstract read in December 2026; no numbers are taken from it. The Archive Team's URLTeam project exists because shortening services close and every link that used them stops working (the project's own description; details checked in December 2026).

*Further reading.* Georgiev and Shmatikov (2016) above. Alex Xu, *System Design Interview: An Insider's Guide*, 2020, the chapter on a URL shortener.

## 35.11 Summary: Read-heavy, birthday-sized and swept

- Read-heavy: optimise the read path, cache hot links.
- Size codes with the birthday estimate; check random codes; never expose a plain counter.
- Expire with a time to live, and sweep: lazy expiry alone keeps dead links.

Further reading: Alex Xu, *System Design Interview: An Insider's Guide*, 2020, the chapter on designing a URL shortener. RFC 9110, *HTTP Semantics*, 2022, sections 15.4.2 and 15.4.3 (301 and 302 redirects).
