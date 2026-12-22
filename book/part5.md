# Part 5: High-level design, foundations

Chapters 35 to 46 design whole services, one problem at a time.

![A town junction seen from above. A school, a post office with a large envelope shape on its front, a bank with columns and an open market stand round a roundabout with an orange island. Minibuses, cars, a lorry and motorcycles keep left as people walk between the buildings.](../figures/illustrations/out/part5.svg)

**Opening picture.** Every trip across town meets the same junction. Services are like that too: different buildings, the same few hard problems in the middle.

*The problem.* Real services meet the same hard problems again and again: making identifiers, limiting traffic, finding things fast, spreading load, storing data across machines, caching under pressure, signing people in and keeping money correct when machines fail.

*The ordering principle.* The chapters stand alone, so read them in the order that suits you. Each starts from a requirement, chooses a design and runs a lab that shows where the obvious design breaks. Chapters 36 and 37 tie most closely to the earlier parts on queues and limiters, and Chapter 45 explains the hashing that Chapter 37 mentions.

*The map.*

| Chapters | What they cover |
| --- | --- |
| 35, 46 | Identifiers: short codes and receipt numbers |
| 36, 37, 39 | Traffic: alerts, limiting and balancing |
| 38, 40, 42 | Speed: search, delivery and caching |
| 41, 45 | Spreading data: key-value stores and consistent hashing |
| 43, 44 | Trust and money: login and agent-network patterns |

*At the end of this part* you can take a requirement, size the design with arithmetic and show where it breaks.

## Chapter 35: A short-link and note-sharing service for SMS campaigns

*Needs: Chapter 5 (a limiter slows anyone who tries many guesses) and Chapter 14 (a cache keeps the hot items and evicts the rest). You will meet: Base62, birthday estimate, lazy expiry, sweep. Time: about 1.5 hours to read, 1 hour for the lab.*

![Outside a village clinic a health worker hands a short orange slip to an older woman seated on a bench. From the health worker's other hand hangs a paper strip so long that it trails away in waves along the ground.](../figures/illustrations/out/35.svg)

**Opening picture.** A long web address could fill the message. A short code leaves room for the words and still leads to the same page.

### 35.1 The problem: A web address can use up most of one SMS

A short message (SMS) carries 160 characters. A health campaign, a savings group or a school that wants to send a link to a form or a note cannot spend 90 of them on a web address. A short-link service turns a long link into a code of a few characters, sends readers on to the long link when they tap the code, and forgets the link when the campaign ends.

Codes must be short, unique and hard to guess. Millions of taps must be answered quickly, although a few links get most of them. Links nobody will open again must be cleared out. The question: how long must a code be to stay unique, cheap to serve and easy to clear out?

### 35.2 Learning goals: Size a code, predict collisions and clear out old links

By the end of this chapter you will be able to:

- write numbers in Base62 and size a code for a number of links;
- predict collisions among random codes with the birthday estimate, and avoid them;
- explain why consecutive codes can be enumerated;
- size a cache from how concentrated reads are;
- choose between lazy expiry and a sweep.

### 35.3 Core ideas: Short codes collide early, bunched reads reward a cache and old links need a sweep

*Requirements first.* Creating links is rare: a campaign makes a few thousand. Opening them is common, and bunched: most taps come in the hours after an SMS goes out. So the service is read-heavy, the read path must be fast and always available, and a write can take a few milliseconds more.

**Base62.** Base62 writes a number with 62 symbols: the digits and both cases of the alphabet. Five characters give 62⁵ ≈ 916 million codes, seven give 3.5 trillion. *Three ways to make a code.* Count (Base62 of a counter, which never collides), draw at random, or take part of a hash of the long link (the same link always gets the same code).

**Birthday estimate.** The birthday estimate says that drawing n codes at random from N possible codes gives about n²/2N pairs that collide: 200,000 codes of five characters already give about 22. A collision without a check silently replaces someone's link. Check each new code and draw again, or use a counter.

*Guessable codes.* Counter codes are consecutive, so anyone holding one can walk to the next thousand. If links lead to private notes, scramble the counter (a keyed permutation of it) or use random codes long enough that guessing is hopeless, and limit how fast anyone can try (Chapter 5).

*Read path.* Taps follow popularity: a few links take most of them. A cache in front of the store (Chapter 14) that holds the hot links answers most taps without touching the database. Redirect with Hypertext Transfer Protocol (HTTP) 302 if you want to count every tap; a 301 lets browsers skip the service next time.

*Expiry.* Each link has a time to live (TTL), as in Chapter 14.

**Lazy expiry.** Lazy expiry deletes a link only when someone opens it after it has expired. Old campaign links are rarely opened, so most are never deleted.

**Sweep.** A sweep is a periodic scan that deletes every expired link, whether or not anyone opens it.

Figure 35.1 shows why the two paths are designed apart: a link is written once and may be read many times.

![Two paths share one store of codes and long links. On the write path, once per link, a campaign gives a long link to the link service, which makes the code 6laZE and stores both. On the read path, once per tap, a reader's phone asks the link service for 6laZE. The service looks in a small cache of hot links first and asks the store only on a miss, then answers with a 302 redirect to the long link. A daily sweep deletes expired links from the store. Bars below show the share of taps the cache answers: 47.4% when it holds 1% of links, 64.3% when it holds 5% of links, 79.5% when it holds 20% of links.](../figures/part5/figure_35_1.svg)

**Figure 35.1.** The write path makes and stores a code once, and the read path checks a small cache before the store. The bars give the share of taps the cache answers at three sizes. Source: section 35.3 and the lab in section 35.7.


*Takeaway.* Size the code for the number of links with the birthday estimate, cache the few hot links that take most taps, and sweep expired links because lazy expiry never reaches the ones nobody opens.

### 35.4 Worked example: Ten million links fit a four-character counter but need an eight-character random code

A national campaign service expects 10 million links a year, kept for a year. The sizes are worked out in Table 35.1.

**Table 35.1.** Sizing the short-link service: code length, storage and peak taps

| Question | Working | Answer |
| --- | --- | --- |
| Counter code length | 62⁴ = 14.8 million covers a year; 62⁵ = 916 million covers decades | 4 characters; 5 for decades |
| Random code length for under 1 expected collision | n²/2N < 1 with n = 10 million: 62⁷ gives 14, 62⁸ gives 0.23 | 8 characters, or 7 with a check |
| Storage | 10 million × about 300 bytes (assumption) | about 3 GB |
| Peak taps | 2 million SMS sent in an hour, 10% tapped in the first 10 minutes (assumption) | about 330 taps a second |

At 330 taps a second, one database could cope, but a cache costs little and protects the store from the next, bigger campaign.

*Steps to check the table.*

1. 62⁴ is 14.8 million, which covers 10 million links in a year, so a counter needs 4 characters (5 leaves room for decades).
2. For random codes, expected collisions are n²/2N with n = 10 million; 62⁷ gives 14 and 62⁸ gives 0.23, so use 8 characters.
3. Storage is 10 million × 300 bytes = 3 GB; the peak is 10% of 2 million = 200,000 taps in 600 seconds, about 330 a second.

*Try it with.* A school expects 500,000 links in a year. How many characters does a counter code need, and how many does a random code need to expect fewer than 1 collision?

### 35.5 Trade-offs: Short and coordinated against long and independent

- *Counter against random codes.* Counters are short and never collide, but need one source of numbers (hand out blocks of numbers to each server) and are guessable unless scrambled. Random codes need no coordination but must be longer or checked. Choose a counter when guessing does no harm; choose random codes when many servers must issue codes alone.
- *Hash codes.* The same long link gets the same code, which saves storage when many people shorten the same link, but two campaigns can no longer track their taps separately.
- *301 against 302.* A permanent redirect is cached by browsers and saves load; a temporary one lets you count taps and change the target. Choose 301 when load matters more than counts; choose 302 when the campaign must count taps or change a target.
- *Lazy expiry against a sweep.* Lazy expiry costs nothing extra on reads; a sweep costs a scan but frees the storage.


### 35.6 Common mistakes: Four ways a short-link service loses, leaks or hoards links

- *Random codes with no uniqueness check.* Collisions start long before the space is full. Fix: check each new code and draw again.
- *Taking the leading characters of a big number written in Base62.* Leading digits are uneven, so codes collide more than the estimate says (the lab's first version made exactly this mistake). Fix: take the number modulo 62 to the power of the length.
- *Consecutive codes for private notes.* Anyone can enumerate them. Fix: scramble the counter or use long random codes.
- *Relying only on lazy expiry.* Links nobody opens stay forever. Fix: add a sweep.

### 35.7 The lab: Make codes three ways, cache the taps and expire old links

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
| Part A (5 characters) | counter 0; random unchecked 20 collisions (estimate 21.8); checked 0 lost, 20 retries; hash of the link 27 |
| `--length 4` | random 1,327 collisions (estimate 1,353.5); hash 1,329 |
| `--length 6` | random 0 (estimate 0.4); hash 0 |
| Part B | cache of 1%, 5%, 20% of links: hit ratio 47.4%, 64.3%, 79.5% |
| `--skew 0.7` | hit ratio 10.3%, 24.3%, 47.4% |
| Part C | lazy only: 179,651 links stored, 119,651 expired; daily sweep: 60,000 stored, 0 expired |

Lazy expiry alone keeps two dead links for every live one.

*When your result differs.* The seeds are fixed, so the counts in Table 35.2 must match exactly. If they differ, check that you left `--length` and `--skew` at their defaults for the main run; the hit ratios change only with `--skew` or the cache sizes.

*Limits of the lab.* The store is a dictionary in one process and the taps are drawn from a made-up skew, not from real campaigns. The lab does not screen links for abuse, serve real redirects or test a store shared by many servers.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can work out a code length for a number of links.
- [ ] I can say why a 1% cache answers nearly half the taps in one run and a tenth in the other.
- [ ] I can explain why lazy expiry leaves old links behind.

### 35.8 Exercises: Recall the pieces, size a code, extend the lab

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

### 35.9 Design record: A decision record for the short-link service

Table 35.3 records how the campaign service makes its codes and when it forgets them. The 20 links lost without a check settle the first row. It uses the decision record template in Appendix A.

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

For your own service, change the number of links first, because the code length follows from it. Then measure how your taps are spread before you copy the 5% cache.

### 35.10 Notes for practitioners: What production adds to this chapter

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


### 35.11 Summary: Read-heavy, birthday-sized and swept

- Links are opened far more often than they are made: cache the hot ones.
- Size codes with the birthday estimate; check random codes; never expose a plain counter.
- Expire with a time to live, and sweep: lazy expiry alone keeps dead links.

Further reading: Alex Xu, *System Design Interview: An Insider's Guide*, 2020, the chapter on designing a URL shortener. RFC 9110, *HTTP Semantics*, 2022, sections 15.4.2 and 15.4.3 (301 and 302 redirects).

## Chapter 36: A weather and market-price alert system for farmers

*Needs: Chapter 9 (a queue lets a fast sender and a slow receiver work at their own speeds), Chapter 11 (a failure can be retried or routed around) and Chapter 26 (a queue holds messages until a worker takes them). You will meet: fan-out, priority queue, circuit breaker, starvation. Time: about 1.5 hours to read, 1 hour for the lab.*

![A farmer with a hoe looks up at a dark storm cloud coming from the left. On the path behind, four runners jog in a line, each with a white slip. A fifth runner in an orange shirt sprints past them.](../figures/illustrations/out/36.svg)

**Opening picture.** The runners in line carry the day's prices. The storm warning cannot wait its turn, so it needs a way past them.

### 36.1 The problem: A storm warning must overtake 100,000 prices, survive an outage and respect STOP

Farmers subscribe by short message (SMS) to the alerts they want: rain and storm warnings for their district, and the day's prices for their crops at nearby markets. Every morning the system sends prices to 100,000 farmers. Some mornings the weather service issues a storm warning that must reach a district within minutes, while the prices are still going out. SMS providers accept a limited number of messages a second, fail some of them, and sometimes go down altogether.

The design has to decide what is sent first, what happens when sending fails, and how a farmer's "STOP" is honoured. The question: how do we get a storm warning out in minutes while 100,000 prices are still queued?

### 36.2 Learning goals: Order, retry, fail over and check at send time

By the end of this chapter you will be able to:

- explain why subscriptions, fan-out and sending are separate parts;
- use a priority queue so urgent messages do not wait behind bulk ones;
- retry with exponential backoff, and say why immediate retries fail during an outage;
- fail over between providers with a circuit breaker, and price the trade-off;
- check preferences at send time, not only at queue time.

### 36.3 Core ideas: Separate the parts, put warnings first and check preferences late

*Three parts.* Subscriptions record who wants what (district, crops, language, opt-outs). Fan-out (below) turns an event into messages. Senders drain a queue at the rate the providers accept. Keeping them apart lets each scale and fail on its own (Chapters 9 and 26).

**Fan-out.** Fan-out turns one event, "storm warning for Kasese", into one message per matching farmer.

**Priority queue.** A priority queue serves the most urgent waiting message first. A queue in arrival order serves 100,000 prices before a warning that arrived a minute later; a priority queue serves warnings first and prices when no warning waits. Bulk messages are delayed a little; urgent ones are not delayed by bulk.

*Retries and backoff.* Some sends fail for a moment and succeed if tried again. Retrying immediately during an outage uses up every attempt in seconds; waiting longer each time (30, 60, 120 seconds, with a cap on attempts) spreads attempts across the outage (Chapter 11).

*Failover.* A second provider costs more per message but keeps messages moving when the first is down.

**Circuit breaker.** A circuit breaker decides when to switch: after a run of failures it sends traffic to the backup for a while, then tries the main provider again.

*Late checks.* A message can wait minutes in the queue. A farmer who replies STOP in that time must not receive it, so opt-outs are checked when the message is sent, as well as when it is queued.

*More than one channel.* The same alert may go by app push, SMS or email. Store each farmer's order of preference, and ask again for each kind of alert: a farmer may want prices by push and storms by SMS. A push goes to a *device token*, an address the phone's push service gives to one installed app. The token stops working when the app is removed and can change at other times, so delete a token the push service rejects and save the new one when the app opens. The push service's "accepted" does not prove that the phone showed the alert, so have the app send a receipt when it does. If no receipt comes back within, say, two minutes, send the SMS and mark the push as replaced under the same alert number. Give the push an expiry of two minutes as well, or a phone that comes back into signal shows a second copy. A receipt can still be lost, so the farmer may get both. The app hides an alert number it has already shown, and the SMS carries the same number, so that the farmer can see it is one alert. A menu over unstructured supplementary service data (USSD) is started by the farmer: use it as a menu for reading today's alerts, not as the fallback for a warning.

In Figure 36.1 the breaker has just moved sending to the backup provider, and the two warnings are next to leave.

![A storm warning and market prices enter fan-out, which asks subscriptions who wants what and makes one message per farmer. The messages wait in a priority queue. Two warnings stand at the front, next to the sender, and four prices wait behind them. The sender checks for STOP, sends and retries with backoff. Below it a circuit breaker has switched away from the main provider, which is failing and crossed out, to the backup provider, which sends the SMS to the farmer's phone.](../figures/part5/figure_36_1.svg)

**Figure 36.1.** Warnings jump the queue, and a breaker moves sending to the backup provider. No message goes to the crossed-out provider while the breaker is open. Source: section 36.3.


*Takeaway.* Keep subscriptions, fan-out and senders apart, serve warnings before bulk, back off between retries, and check opt-outs at send time because a message can wait in the queue.

### 36.4 Worked example: One queue sends the last warning after 19 minutes, a priority queue after 3

The main provider takes 100 messages a second (assumption). At 09:00 the prices for 100,000 farmers are queued; at 09:01 a storm warning for 20,000 farmers arrives. The waits are in Table 36.1.

**Table 36.1.** Time to send the last warning: one queue against a priority queue

| Queue | Messages ahead of the last warning | Time to send them |
| --- | --- | --- |
| One queue, arrival order | about 94,000 prices still waiting + 20,000 warnings | about 1,140 s, 19 minutes |
| Priority queue | 20,000 warnings | about 200 s |

The lab measures 1,134 s and 193 s for the 95th percentile, close to this arithmetic.

*Steps to check the table.*

1. At 100 messages a second, 94,000 waiting prices plus 20,000 warnings is 114,000 messages, which takes 1,140 seconds.
2. With a priority queue the warnings go first: 20,000 ÷ 100 = 200 seconds.
3. The prices wait about three minutes longer, which is the cost of the priority.

*Try it with.* Providers take 50 messages a second. 24,000 prices are still waiting when 6,000 warnings arrive. How long does the last warning wait with one queue, and with a priority queue?

### 36.5 Trade-offs: Faster warnings cost more and can starve bulk messages

- *Speed against cost.* The backup provider is dearer; failing over sooner and to a bigger backup delivers warnings faster and costs more. Choose a big backup when a late warning does more harm than the extra bill; choose a small one when a few minutes' delay is acceptable.
- *Breaker threshold.* A low threshold reacts quickly to an outage and also trips on an ordinary bad day, moving traffic to the dearer provider when retries would have done. Set a low threshold when outages are long and the backup is cheap; raise it when ordinary bad days are common.
- **Starvation.** Starvation is bulk messages that never go because urgent traffic never stops; reserve a share of capacity for them, or raise their priority as they age.
- *At least once.* A retry after a lost acknowledgement can send a message twice; an idempotency key per message lets providers and the sender drop duplicates.

### 36.6 Common mistakes: Four ways an alert system delays, loses or oversends

- *One queue for everything.* Urgent messages wait behind bulk ones. Fix: a priority queue.
- *Retries without backoff or a cap.* Five one-second retries are used up in five seconds; retries with no cap pile up for as long as the outage lasts. Fix: back off and cap the attempts.
- *Measuring only delivered messages.* During an outage, the median delay of messages that arrived looks excellent because the rest were lost. Fix: count losses too.
- *Checking opt-outs only when queueing.* A farmer who replies STOP while a message waits still receives it. Fix: check again when the message is sent.

### 36.7 The lab: Send a storm warning through price morning and a provider outage

*Goal.* Send 100,000 price messages and 20,000 storm warnings through a main provider that takes 100 messages a second, with a backup that takes 50; compare one queue with a priority queue; take the main provider down for 15 minutes and compare no retry, retry with backoff, and retry with failover; then check opt-outs at queue time and at send time.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch36_farm_alerts/alert_lab.py` in the companion repository. The simulation steps one second at a time with a fixed seed. Providers charge for delivered messages: 20 UGX on the main provider, 35 on the backup (assumptions).

The sender's loop, with the opt-out check at send time and the breaker:

```python
                if kind == PRICE and opt_out_check == "send" and t >= 20 and farmer in opted_out:
                    out["suppressed"] += 1
                    continue
                if prov.send(t, rng):                     # providers charge for delivered messages
                    out["cost"] += prov.cost
                    a_fails_in_row = 0 if prov is a else a_fails_in_row
                    if kind == WARNING:
                        out["warning_delay"].append(t - made)
                    else:
                        out["price_delay"].append(t - made)
                        out["after_stop"] += farmer in opted_out and t >= 20
                    continue
                if prov is a:
                    a_fails_in_row += 1
                    if failover and a_fails_in_row >= breaker_after:
                        out["breaker_trips"] += t >= breaker_open_until    # one switch counts once
                        breaker_open_until, a_fails_in_row = t + 60, 0     # try main again in a minute
                if retry and attempt < 5:
                    wait = 30 * 2 ** attempt if backoff else 1          # 30, 60, 120, 240, 480 s
                    push(delayed, kind, farmer, made, attempt + 1, at=t + wait)
                else:
                    out["warning_lost" if kind == WARNING else "price_lost"] += 1
```

*Steps.*

1. Run `python -m labs.ch36_farm_alerts.alert_lab`.
2. In Part A, compare the warning delays with one queue and with a priority queue. What do the prices lose?
3. In Part B, look at the run with no retry and no failover. Why does its warning p50 look so good?
4. Compare retry with backoff, and retry with failover: losses, delays and cost.
5. Try a shorter outage, `--outage-min 5`, and a bigger backup, `--backup-per-s 100`.
6. In Part C, count the farmers who receive a price message after replying STOP.

*Results to expect.* Table 36.2 gives the results (from the lab, default seeds).

**Table 36.2.** Lab results: priority, retry and failover

| Run | Result |
| --- | --- |
| Part A, one queue | warnings p50 1,042 s, p95 1,134 s; prices p95 969 s; 2.39M UGX |
| Part A, priority queue | warnings p50 102 s, p95 193 s; prices p95 1,173 s; 2.39M UGX |
| Part B, no retry, no failover | 14,129 warnings and 76,113 prices lost; 0.59M UGX |
| Part B, retry with backoff | 271 warnings lost; warnings p50 1,243 s; prices p95 2,069 s; 2.38M UGX |
| Part B, retry and failover | 0 lost; warnings p50 146 s, p95 332 s; prices p95 1,630 s; 3.04M UGX |
| `--outage-min 5` | retry: warnings p50 402 s, 0 lost; failover: p50 146 s, 2.61M UGX |
| `--backup-per-s 100` | failover: warnings p95 196 s; 3.69M UGX |
| Part C | checked at queue time: 488 sent after STOP; at send time: 0 |

Priority cuts the median warning delay tenfold. On an outage morning, failover cuts it from about 21 minutes to about 2.5, for about 0.66 million Uganda shillings (0.66M UGX) more.

*When your result differs.* The simulation uses a fixed seed and steps one second at a time, so the numbers in Table 36.2 must match exactly. If they differ, check the provider rate, `--outage-min` and `--backup-per-s`; the costs also change with the prices of the two providers.

*Limits of the lab.* One main provider and one backup are simulated, with a single outage and assumed prices. There are no real delivery receipts, no per-network differences and no regulator rules on sending hours.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can work out the queue delay from the message counts and the sending rate.
- [ ] I can explain why the cheapest run in Part B is the worst one.
- [ ] I can say where the opt-out check must go and why.

### 36.8 Exercises: Recall the pieces, work a queue delay, extend the lab

The answers are under Chapter 36 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. Why does a priority queue help, and what can it do to bulk messages?
2. What are retries with backoff and failover for, and how do they differ?
3. When must preferences such as opt-outs be checked? Why are subscriptions, fan-out and sending kept as separate parts?

*Apply*

4. The providers take 100 messages a second. 30,000 prices are queued and none has been sent when a storm warning for 6,000 farmers arrives. When is the last warning sent with one queue, and with a priority queue? When is the last price sent in each case?

*Extend the lab*

5. On a day with no outage, open the breaker after 3, 5 and 20 failures in a row, with the main provider failing 2% or 30% of messages. How often does it trip, and what does the day cost?
6. Retry after 1 second instead of backing off, during the 15-minute outage without failover. How many warnings are lost?
7. How big must the backup be (25, 50, 75 or 100 messages a second) to keep warnings p95 under 5 minutes during the outage, and at what cost?

*Diagnose*

8. A team retries each SMS after 1 second, five times, and says a provider outage will cost nothing because every message is retried. During a 15-minute outage, warnings are lost. Find the error.

*Interview question*

9. "Design an SMS alert system for farmers that sends daily prices and urgent weather warnings, survives a provider outage, and respects opt-outs."

*Write your own*

10. List the urgent and the bulk messages that one organisation near you sends, with a count of each and a sending rate. Work out when the last urgent message leaves with one queue and with priority. Name one message that needs a STOP check just before sending.

### 36.9 Design record: A failure-mode record for the alert system

Table 36.3 lists what can delay, lose or misdirect an alert, and what the service does about each. It follows the failure-mode table in Appendix A. The biggest choice is the backup provider: 0 warnings lost with it, 271 without.

**Table 36.3.** Failure-mode record for the alert system

| Failure | Handling | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Prices delay a storm warning | Priority queue | Warnings p95 falls from 1,134 s to 193 s; prices p95 rises from 969 s to 1,173 s (from the lab, default seeds) | Prices carry a deadline of their own |
| Main provider down for 15 minutes | Retry with backoff and failover | 0 lost; warnings p50 146 s, p95 332 s; 3.04M UGX against 2.38M with backoff alone, which loses 271 warnings (from the lab) | A second outage in a month |
| Retries used up too soon | Back off from 30 s, double each time, five retries | Retrying after 1 s loses 14,129 warnings in the outage; backoff loses 271 (from `solutions/ch36_farm_alerts/extensions.py`) | Providers publish a retry policy |
| Backup too slow | Backup of 75 messages a second | Warnings p95 242 s against 604 s at 25 a second; 3.36M UGX against 2.72M (from the extensions) | The cost of a late warning changes |
| Breaker trips on a bad day | Open after 20 failures in a row | Never trips at a 2% failure rate; after 3 failures it trips 41 times at 30% and raises the day's bill to 4.13M UGX (from the extensions) | The main provider's failure rate changes |
| Message sent after STOP | Check opt-outs at send time | 488 messages sent after STOP when checked only at queue time, 0 when checked at send time (from the lab) | STOP replies are blocked by the provider itself |

In your own table, replace the 15-minute outage with the longest one you have had, and the two prices with your providers' prices. Those three figures decide how big a backup is worth paying for.

### 36.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Providers send delivery receipts: store the receipt, because "accepted" does not mean "delivered". Send an idempotency key with every message, and ask the provider whether it drops repeats of the same key. Record each message's state (queued, sent, delivered, failed) and alert on the warning delay end to end, not on queue length. Ask each provider for its rate limit and retry advice in writing, and check the rules on opt-out and sending hours in every country you send to (assumption: the rules differ by country and change).

*Review checklist.*

- Do warnings and bulk messages use separate priorities?
- Is a share of capacity kept for bulk messages, so they cannot starve?
- Do retries back off, and is the number of attempts capped?
- Is there a second provider, and does a breaker switch to it?
- Is the breaker threshold tested against an ordinary bad day?
- Are opt-outs checked at send time?
- Does every message have an idempotency key?
- Do the measures count lost messages, not only delays?

*Failure stories.* Retries that every client sends at the same moment can turn a short fault into a long one. The Google site reliability engineering (SRE) book has a chapter on cascading failures. It describes retries multiplying the load on a service that is already struggling, and advises capped, randomised retries. Source: Beyer and others, *Site Reliability Engineering*, O'Reilly, 2016, chapter 22; the chapter's title and subject were checked in December 2026; no numbers are taken from it.


### 36.11 Summary: Warnings first, backoff and failover, late checks

- Separate subscriptions, fan-out and sending.
- Put urgent messages in front with a priority queue.
- Retry with backoff and a cap; fail over with a circuit breaker; count losses, not only delays.
- Check opt-outs at send time.

Further reading: Michael T. Nygard, *Release It!*, second edition, Pragmatic Bookshelf, 2018, on circuit breakers and timeouts. Marc Brooker, "Exponential Backoff And Jitter", AWS Architecture Blog, 2015.

## Chapter 37: A per-subscriber rate limiter for a USSD gateway

*Needs: Chapter 4 (a lock or a transaction makes a read and a write one step) and Chapter 5 (a limiter counts requests per key in a window). You will meet: quota, spike arrest, lost update, atomic increment, home node, fail open. Time: about 1.5 hours to read, 1 hour for the lab.*

![A hall with four open doors, one doorkeeper beside each. All four look at a single tally board with an orange frame that stands in the middle of the floor. It carries eight chalk strokes. A visitor waits in each of the two far doorways.](../figures/illustrations/out/37.svg)

**Opening picture.** Four doorkeepers, one count. If each must walk to the board before letting anyone in, every visitor waits.

### 37.1 The problem: Four gateway nodes must agree on one count without slowing every session

An Unstructured Supplementary Service Data (USSD) gateway connects phones dialling a short code (balance checks, mobile-money menus, voting) to the services behind it. Scripts on a few phones can open sessions in a tight loop and starve everyone else, so the gateway allows each phone number 10 sessions a minute. The gateway runs on four nodes, and a request can land on any of them.

Chapter 5 built rate limiters on one machine. Here the count must hold across machines: how do four nodes agree on a number that each of them changes, without a network round trip slowing every session?

### 37.2 Learning goals: Count safely, count the round trips and remove the coordination

By the end of this chapter you will be able to:

- show how read-then-write loses updates on a shared counter, and fix it with an atomic increment;
- count the round trips a shared limiter costs;
- weigh local token batches against stranded tokens;
- route each number to one home node, and say what a node failure then costs;
- choose between a fixed and a sliding window.

### 37.3 Core ideas: A shared count needs one indivisible step, and a home node needs none

**Lost update.** A lost update happens when two nodes read the same count and both write back, so one change disappears. If a node reads the count (9), compares it with the limit, and writes 10, another node can read 9 in between and also write 10: two sessions, one count. The read and the write must be one indivisible step (Chapter 4).

**Atomic increment.** An atomic increment adds one to a count and returns the new value as one indivisible step (INCR in an in-memory store). A compare-and-set or a lock does the same job.

*The price of sharing.* A shared store means one round trip per session. At a few thousand sessions a second that is manageable, but it adds latency to every session and makes the store a dependency: if it is down, the gateway must decide whether to admit everyone or no one.

**Fail open.** A gateway that fails open admits every session while its limiter's store is down; one that fails closed refuses every session.

*Local batches.* A node can take several tokens at once from the store and spend them locally. That saves round trips when one key is busy (a partner application), but for a person with a limit of 10 whose sessions land on different nodes, tokens sit unused on one node while another refuses.

**Home node.** A home node is the one node that counts for a given phone number. If the gateway sends every request from a number to the same node (number modulo the node count, or consistent hashing, Chapter 45), that node can count alone: no round trips, no sharing, exact. The cost appears when a node fails and its numbers move to a node that knows nothing of their counts.

*Quota and spike arrest.* The same shared count serves a monthly quota (a counter that resets on the calendar) and a spike cap (a counter over a very short window). The overshoot is the same: when each of N nodes counts alone, a limit of L can admit up to N times L.

*Windows.* A counter that resets each minute admits a burst just before the minute and another just after. A sliding window (the last 60 seconds) or a token bucket smooths the edge.

Figure 37.1 follows one phone number through the shared store and through a home node.

![Two ways for four gateway nodes to count one phone number's sessions. Left: the sessions reach all four nodes, and every node calls one store that adds one and reads the count in one step. The lab's 39,332 sessions, from all numbers, cost 39,332 round trips and 36,329 are admitted. Right: a router uses the phone number to choose node 2, the home node, which keeps the count inside itself; the other three are idle for this number. The same sessions cost 0 round trips and 36,329 are admitted.](../figures/part5/figure_37_1.svg)

**Figure 37.1.** A shared count needs an atomic step per request, while a home node per number needs none. Both designs admit the same 36,329 sessions; only the number of round trips differs. Source: section 37.3 and the lab in section 37.7.


*Takeaway.* Make read-and-increment one indivisible step, or route each subscriber to a home node that counts alone, and decide in advance whether the gateway fails open or closed.

### 37.4 Worked example: 1,200 sessions a second cost 1,200 store calls, or none with a home node

The gateway handles 1,200 sessions a second at peak. A round trip to the shared store takes 1 ms inside the data centre (both are assumptions). The three designs are compared in Table 37.1.

**Table 37.1.** Three ways to count per subscriber: store, batches and home node

| Design | Store calls a second | Added delay per session | When the store is down |
| --- | --- | --- | --- |
| Shared store, every request | 1,200 | 1 ms | fail open or closed |
| Batches of 5 | fewer, but few people make 5 sessions on one node | 1 ms on most sessions | tokens already held keep working |
| Home node | 0 | 0 | no store to fail; a failed node loses its counts |

The delay is small either way; the real differences are what breaks and what is wrongly refused.

*Steps to check the table.*

1. With every request sent to the store, 1,200 sessions a second make 1,200 store calls a second, each adding 1 ms.
2. With batches of 5, a node takes 5 tokens at once, but a number that makes fewer than 5 sessions on that node wastes the rest, so few calls are saved.
3. With a home node, the phone number picks one node by hash, so there are no store calls and no added delay.

*Try it with.* The limit is 12 sessions a minute across 3 gateway nodes, and each node alone enforces 4. A subscriber makes 9 sessions in a minute, and all 9 land on one node. How many are refused, and how many would a shared count refuse?

### 37.5 Trade-offs: Exactness, round trips and what breaks when something fails

- *Exactness against dependence.* A shared store is exact while it is up; a home node is exact while nodes stay up. Choose the shared store when you can keep one store running and want exact counts; choose a home node when store calls would slow every session.
- *Batches.* Choose batches for a busy key, such as a partner application; for a person with a limit of 10 they leave tokens stranded.
- *Fail open or closed.* For a gateway, failing open for a short time usually hurts less than refusing every session. Fail closed when the limit protects money.
- *Window shape.* Fixed windows are cheapest to store; sliding windows and buckets treat edges fairly.

### 37.6 Common mistakes: Four ways a shared limiter lets bursts through or refuses honest people

- *Read, compare, write.* Lost updates let bursts through. Fix: one atomic increment.
- *Dividing the limit by the number of nodes.* Uneven routing refuses people under their limit. Fix: count centrally or route each number to one node.
- *Forgetting expiry.* Counters for numbers that went quiet fill the store. Fix: give every counter a time to live.
- *Testing with one node.* The race needs several nodes and real concurrency. Fix: test with several threads, as the lab does.

### 37.7 The lab: Race one subscriber, then count a minute of traffic five ways

*Goal.* Send 80 requests from one number at once through 8 nodes and count the sessions admitted with read-then-write and with an atomic increment; then run a minute of traffic from 10,000 subscribers over 4 nodes through five designs.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch37_ussd_rate_limiter/limiter_lab.py` in the companion repository. Part A uses real threads; Part B is a simulation with a fixed seed that counts round trips instead of timing them.

The tempting version and the atomic one:

```python
def allow_read_then_write(store, key, gap):
    """The tempting version: read, compare, write back. Two requests can both
    read 9 and both write 10."""
    n = store.get(key)
    if n >= LIMIT:
        return False
    time.sleep(gap)                          # the network round trip between read and write
    store.set(key, n + 1)
    return True


def allow_atomic(store, key):
    return store.incr_by(key) <= LIMIT
```

*Steps.*

1. Run `python -m labs.ch37_ussd_rate_limiter.limiter_lab`.
2. In Part A, compare the sessions admitted by the two versions.
3. Try two nodes: `--threads 2`.
4. In Part B, compare round trips and wrong refusals for the store on every request, batches of 2 and 5, and per-node limits.
5. Compare the home-node design with the shared store.
6. Try two gateway nodes: `--nodes 2`.

*Results to expect.* Table 37.2 gives the results (from the lab, default seeds).

**Table 37.2.** Lab results: the race for one number, and five ways to count a minute of traffic

| Run | Result |
| --- | --- |
| Part A | read-then-write: 80 admitted; atomic: 10 |
| `--threads 2` | read-then-write: 20 admitted; atomic: 10 |
| Part B, store on every request | 39,332 round trips; 36,329 admitted; 0 refused under the limit |
| Part B, batches of 2 / 5 | 28,425 / 27,252 round trips; 1,445 / 10,287 refused under the limit |
| Part B, each node alone (2 each) | 0 round trips; 7,504 refused under the limit |
| Part B, home node per number | 0 round trips; 36,329 admitted; 0 refused under the limit |
| `--nodes 2` | batches of 2 / 5 refuse 501 / 1,195; per-node limits 1,251; home node 0 |

No design admits anyone over the limit in Part B; they differ in round trips and in how many honest sessions they refuse.

*When your result differs.* Part A depends on thread timing, so the read-then-write count may vary from run to run; what must hold is that it is above 10 and that the atomic count is exactly 10. Part B uses a fixed seed, so its round trips and refusals must match Table 37.2.

*Limits of the lab.* The store is an object in one process, and a round trip is counted, not timed. There are no real network delays, node crashes, clock differences or rejoining nodes, which is where a home-node design is tested in practice.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can explain the 80 sessions in Part A step by step.
- [ ] I can say why batches save so few round trips here.
- [ ] I can describe what happens to home-node counts when a node fails.

### 37.8 Exercises: Recall the pieces, split a limit, extend the lab

The answers are under Chapter 37 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. Why does read-then-write fail, and what fixes it?
2. What does a shared counter cost per request, and what do batches trade for it?
3. How does routing each number to one node remove the need for a shared store?

*Apply*

4. A gateway has 4 nodes and gives each node 2 sessions a minute per subscriber (so the limit of 10 becomes 2 a node). One subscriber makes 8 sessions in a minute, which land on nodes 1, 1, 1, 2, 2, 3, 4 and 4. How many sessions are refused? How many would a home node refuse?

*Extend the lab*

5. With home nodes, node 0 fails halfway through the minute and its numbers move to node 1. How many sessions are admitted over the limit, for how many subscribers?
6. A script sends 10 requests at 0:59 and 10 at 1:01. How many does a fixed one-minute window admit, and a sliding 60-second window?
7. A partner application sends 5,000 requests a minute with a limit of 6,000 over 4 nodes. Count round trips with batches of 1, 10 and 100.

*Diagnose*

8. A team splits a limit of 10 sessions a minute over 4 nodes, giving each node 2, and says no subscriber under 10 sessions can be refused. Find the error.

*Interview question*

9. "Design a per-number rate limit for a USSD gateway running on several nodes. What happens when the counter store is down, and when a node dies?"

*Write your own*

10. Think of a daily limit that several desks or entrances enforce together, such as meal tickets or library loans. Give each desk a number of arrivals. Count who is wrongly refused if the limit is split, and how far it can be passed if each desk applies it alone.

### 37.9 Design record: A decision record for the gateway limiter

Where should the count live? Table 37.3 answers with a home node, because it admitted the same 36,329 sessions as the shared store with no round trips. The rows after it say what that choice costs when a node fails. The template is in Appendix A.

**Table 37.3.** Decision record for the gateway limiter

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Shared count | One atomic increment | Eight racing nodes admit 80 sessions with read-then-write and 10 with an atomic increment; with two nodes, 20 against 10 (from the lab) | One thread does all the counting for a number |
| Where to count | A home node per phone number | 0 round trips, 36,329 admitted, 0 refused under the limit, against 39,332 round trips for a store on every request (from the lab) | Nodes fail often enough to matter |
| Node failure | Accept the risk, and alarm | When one node fails halfway through the minute, 104 subscribers get 377 sessions over the limit (from `solutions/ch37_ussd_rate_limiter/extensions.py`) | Extra sessions cost money, so copy the counts |
| Token batches | Only for busy partner keys | A partner at 5,000 requests a minute needs 5,000 round trips one by one, 502 with batches of 10 and 53 with 100; for subscribers, batches of 5 refuse 10,287 under the limit (from the extensions and the lab) | A subscriber's limit rises far above one node's share |
| Per-node limits | Rejected | 7,504 sessions refused under the limit (from the lab) | The limit is many times the number of nodes |
| Window | Sliding, not fixed | A fixed minute admits 20 sessions in two seconds across a boundary; a sliding window admits 10 (from the extensions) | A token bucket is easier to run |
| Store down | Fail open for a short time, with an alarm | Judgement, not measured: refusing every session costs more than admitting a few extra | The gateway guards something costly per session |

If your limiter guards money, start your record from the last row, and write down who may switch the limiter to fail closed. Then rework the node-failure row with your own limit and number of nodes.

### 37.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Set the expiry in the same atomic step as the increment, so a counter can never outlive its window. Turn phone numbers into store keys with a hash that also takes a secret key; a plain hash can be reversed by trying every number. Return a clear USSD message when a session is refused, and measure refusals per subscriber, because a rising count of refusals under the limit means the design is wrong, not that users are abusing it. Keep node clocks synchronised, since windows depend on them.

*Review checklist.*

- Is every shared count changed by one atomic step?
- Does every counter expire?
- Is it decided what happens when the store is down, and is there an alarm?
- Is each key routed to one node, or counted centrally?
- Is it known what a node failure does to the counts?
- Is the window sliding, or is the boundary burst accepted on purpose?
- Are batches used only for busy keys?
- Is there a test that races several nodes at once?

*Failure stories.* The Redis documentation for INCR describes a simple limiter that increments a counter and then sets its expiry. It warns that if the client fails between the two calls, the counter never expires and the key stays blocked. It also gives a way to make the two steps one. Source: Redis documentation, INCR, pattern "rate limiter", details checked in December 2026; no numbers are taken from it.


### 37.11 Summary: Count atomically, route by key and prefer sliding windows

- A shared count needs an atomic update.
- Every shared check is a round trip; batches help busy keys and strand tokens for quiet ones.
- Routing each key to one node removes coordination, until a node fails.
- Prefer sliding windows or buckets to fixed windows.

Further reading: the Redis documentation for INCR, including its rate-limiter patterns (redis.io). Stripe, "Scaling your API with rate limiters", Stripe engineering blog, 2017.

## Chapter 38: Medicine-name autocomplete for pharmacies

*Needs: Chapter 14 (a cache keeps answers close to where they are asked) and Chapter F8 (big-O: how work grows with the size of a list). You will meet: trie, decay, half-life, debouncing. Time: about 1.5 hours to read, 1 hour for the lab.*

![A pharmacist in a white coat holds one finger over a laptop keyboard. Five medicine boxes with labels but no words stand in a row on the counter, and the first is orange. A customer on the near side looks at them.](../figures/illustrations/out/38.svg)

**Opening picture.** A few letters are typed and five likely medicines are offered. The one that most people want this season comes first.

### 38.1 The problem: Suggest the five likeliest medicines after a few letters, even on a slow connection

A pharmacy app looks up medicines from the national list as the pharmacist types: after three or four letters it should offer the five names most likely wanted, quickly, on a slow connection. Popularity changes with the seasons: in a malaria season, artemether combinations are looked up far more often than in the dry months.

The design must answer a prefix in a few steps however long the list, keep suggestions up to date, and not flood the server with a request per keystroke. The question: how do we offer the five likeliest names after a few letters, with fresh counts and few requests?

### 38.2 Learning goals: Index by prefix, keep the answer ready and ask the server less often

By the end of this chapter you will be able to:

- build a trie and find all names under a prefix;
- precompute the top k completions at every node, and say what it costs;
- decay popularity counts with a half-life so suggestions follow the season;
- choose a debounce delay for requests from the client;
- check that a fast index gives the same answers as a slow one.

### 38.3 Core ideas: A trie finds a prefix in one step per letter, and a stored list answers at once

**Trie.** A trie is a tree with one letter per edge: every name that starts with "art" sits under the node reached by a, r, t. Finding that node takes one step per letter, however many names there are. Collecting every name under it still means walking the whole subtree.

*Top k at every node.* When the trie is built, each node stores the k most popular names below it, computed bottom-up from its children's lists. A lookup then finds the node and reads its list: one step per letter. The price is memory (k references per node) and rebuilding when counts change.

**Decay.** Decay lowers old counts so that recent lookups count more. Counting lookups for ever lets last year's favourites outrank this month's. Multiply every count by a factor each day so that a count halves over a chosen half-life (the time a count takes to fall to half); recent lookups then dominate. Rebuild the top-k lists every few minutes from the decayed counts, and swap the new trie in whole.

**Debouncing.** Debouncing waits for a pause in typing before sending a request. A phone that asks after every keystroke sends a request per letter, most of them for prefixes the pharmacist has already typed past. Waiting until typing pauses for a short time sends far fewer requests, at the cost of that wait.

In Figure 38.1 a pharmacist types a, r, t, and the lookup ends at a list that is already waiting.

![A trie drawn from the top down: the root, then the nodes a, ar and art, joined by the letters a, r and t that a pharmacist types, numbered 1 to 3. Other branches lead to c and p from the root and to am and at from a. Each node on the path has a stored list of five names beside it. The list at art is opened: artmimimether, artzosartan, artcelone, artlostatin, artfefemol; the lab makes these names up. Bars compare the average work for one lookup of three letters: scanning the whole list reads 3,000 names, walking the trie below the prefix visits 497 nodes and reading the stored top five visits 3.](../figures/part5/figure_38_1.svg)

**Figure 38.1.** Each node keeps its top five, so a lookup costs one step per letter typed. The bars compare that with a scan and a walk. Source: section 38.3 and the lab in section 38.7.


*Takeaway.* Store the top few names at every trie node so a lookup costs one step per letter, decay old counts so recent lookups win, and debounce so the phone asks less often.

### 38.4 Worked example: 12 million names a second by scanning, 12,000 node steps with stored lists

Take 3,000 names and lookups of three-letter prefixes. The three methods are compared in Table 38.1.

**Table 38.1.** Work per lookup: scan, trie walk and stored top five

| Method | Work per lookup | Grows with |
| --- | --- | --- |
| Scan the list | 3,000 names | the whole list |
| Walk the trie below the prefix | about 500 nodes | the names under the prefix |
| Read the stored top 5 | 3 nodes | the letters typed |

At 2 lookups a second for each pharmacy (an assumption: about one person typing) and 2,000 pharmacies, the scan would examine 12 million names a second. The stored lists would take 12,000 node steps.

*Steps to check the table.*

1. A scan examines all 3,000 names for every lookup.
2. With a stored top 5 at each node, a three-letter prefix needs only 3 node steps.
3. At 2 lookups a second for 2,000 pharmacies, that is 4,000 lookups a second: × 3,000 is 12 million names, × 3 is 12,000 node steps.

*Try it with.* The list doubles to 6,000 names and 1,000 pharmacies make 3 lookups a second each. How many names does the scan examine a second, and how many node steps do stored lists need?

### 38.5 Trade-offs: Freshness, half-life, debounce delay and where the index lives

- *Freshness against cost.* Rebuilding the lists often keeps them current and costs CPU; a few minutes is fresh enough for medicines. Choose a slower rebuild when the list is large and changes little.
- *Half-life.* A short half-life follows a season fast and forgets steady favourites; a long one is stable and slow.
- *Debounce delay.* Too short saves little; too long makes the pharmacist wait. Choose a longer delay when the connection is slow and the server is shared; choose a shorter one when pharmacists type fast on a good line.
- *Server or phone.* A few thousand names fit on the phone; sending the index once avoids requests altogether on poor connections.

### 38.6 Common mistakes: Four ways autocomplete is slow, stale or misleading

- *Walking the subtree on every keystroke.* Fine for a hundred names, slow for a national list with brand names. Fix: store the top answers at each node.
- *Counting for ever.* Suggestions lag the season. Fix: decay the counts.
- *Testing with different popularity in different data sets.* Good counts then look useless, because they predict a different set of lookups. Fix: draw the history and the test lookups from the same popularity order.
- *Hiding an exact match.* If the pharmacist typed a full name, show it, whatever its popularity.

### 38.7 The lab: Answer a prefix three ways, run a season and count a typist's requests

*Goal.* Answer 2,000 prefix lookups three ways and count the work; run 60 days of lookups with a malaria season from day 50, with and without decay; and count the requests a typist sends with and without debouncing.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch38_medicine_autocomplete/autocomplete_lab.py` in the companion repository. The 3,000 names are made up from common drug-name syllables; popularity follows a Zipf curve with a fixed seed.

The top 5 are computed bottom-up once, then read in one step per letter:

```python
    def build_top_k(self):
        """Store the k most popular completions at every node, computed bottom-up."""
        def fill(node, word):
            cands = [(node.count, word)] if node.count else []
            for ch, child in node.children.items():
                cands += fill(child, word + ch)
            node.top = heapq.nlargest(self.k, cands)
            return node.top
        fill(self.root, "")

    def complete_from_cache(self, prefix):
        node = self._find(prefix)
        return [w for _, w in node.top] if node else []
```

*Steps.*

1. Run `python -m labs.ch38_medicine_autocomplete.autocomplete_lab`.
2. In Part A, compare the work per lookup, and check that all three methods agree.
3. Double the list: `--names 6000`. Which costs change?
4. In Part B, compare the season's medicines found in the top 5 with counts kept for ever and with a 7-day half-life; then try `--half-life 2`.
5. In Part C, count the requests sent while typing one name.

*Results to expect.* Table 38.2 gives the results (from the lab, default seeds).

**Table 38.2.** Lab results: lookups, decayed counts and debouncing

| Run | Result |
| --- | --- |
| Part A | scan 3,000 names; walk 497 nodes; stored top 5: 3 nodes; same answer for 2,000 of 2,000 |
| `--names 6000` | scan 6,000; walk 959; stored top 5: 3 |
| Part B, counts kept for ever | season's medicines in the top 5: 46.4%; all lookups 57.1% |
| Part B, 7-day half-life | season's medicines 62.1%; all lookups 61.8% |
| `--half-life 2` | season's medicines 64.3%; all lookups 62.1% |
| Part C | 14 requests without debouncing, 13 at 100 ms, 2 at 300 ms |

A list twice as long doubles the scan and the walk, and leaves the stored lookup at 3 nodes.

*When your result differs.* The seed is fixed, so every count in Table 38.2 must match exactly. If they differ, check `--names` and `--half-life` against their defaults; the work per lookup changes only with `--names`.

*Limits of the lab.* The 3,000 names are made up and their popularity follows a smooth curve, not the national list. The typist is a model with fixed pauses; real typists, misspellings and brand names are not tested.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can explain why the stored top 5 costs 3 node visits.
- [ ] I can say what a shorter half-life gains and loses.
- [ ] I can say why 100 ms debouncing barely helps here.

### 38.8 Exercises: Recall the pieces, rank by decayed count, extend the lab

The answers are under Chapter 38 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What is a trie, and what does finding a prefix cost?
2. How are the top completions kept at each node?
3. What does a half-life do to popularity counts?

*Apply*

4. With a 7-day half-life, medicine A had 800 lookups 14 days ago and none since, and medicine B had 150 lookups today. What is each count worth now, and which is suggested first? Which half-life would put B first?

*Extend the lab*

5. How often is the medicine wanted in the top 5 after 1, 2, 3, 4 and 5 letters?
6. How many nodes does the trie have, and how many entries do the stored top-5 lists hold?
7. Over 1,000 typed names, how many requests per name do debounce delays of 0, 100, 200, 300 and 500 ms send?

*Diagnose*

8. A team ranks medicines by lookup counts kept for ever and says last season's favourites will always be right. During a malaria season the new medicines rarely reach the top 5. Find the error.

*Interview question*

9. "Design autocomplete for a national medicine list used by thousands of pharmacies on slow connections, with suggestions that follow the season."

*Write your own*

10. Write down 20 product names from a shop or pharmacy, with rough weekly sales. Pick a two-letter prefix and list the three names to store there. Then choose a half-life, and show which of two products ranks first after an old favourite has gone two weeks without a sale.

### 38.9 Design record: A decision record for the autocomplete index

The pharmacy app spends memory to save time on every lookup: 3 node visits instead of 497. Table 38.3 records that decision, then the two waiting times it depends on, the half-life and the debounce. Appendix A has the empty record.

**Table 38.3.** Decision record for the medicine autocomplete index

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Lookup method | Top 5 stored at every node | 3 node visits a lookup, against 497 for a trie walk and 3,000 for a scan; the same answer on 2,000 of 2,000 lookups (from the lab) | The list is rebuilt too slowly to follow the season |
| Memory | Accept it | 15,485 nodes plus 17,361 stored entries for 3,000 names (from `solutions/ch38_medicine_autocomplete/extensions.py`) | The list grows to hundreds of thousands of names |
| Popularity | Decay with a 7-day half-life | Season's medicines in the top 5: 46.4% with counts kept for ever, 62.1% with a 7-day half-life, 64.3% with 2 days (from the lab) | A steady favourite drops out of view too often |
| Debounce | 300 ms on the phone | 14 requests for one name become 2; 100 ms sends 13 (from the lab) | Pharmacists report that suggestions feel slow |
| Index location | Serve from memory, and consider shipping it to the phone | A few thousand names are small (judgement, not measured) | Connections stay poor and the list outgrows the phone |
| Exact match | Always show it | Popularity must not hide a name typed in full (a rule, not a measurement) | Two medicines share one name |

For your own search box, begin with the half-life. Ask how fast your users' favourites change: airtime bundles may change in days, textbook titles once a year. Then time a few people typing before you accept 300 ms.

### 38.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Normalise what people type (case, accents, spaces) before it reaches the trie, and map brand names and common misspellings to the generic name. Show the strength and form beside each suggestion, because names that look alike are easy to confuse. Log lookups without the patient's identity, since a lookup log can reveal what someone buys. Build the new trie off to one side and swap it in whole, so a lookup never sees half a rebuild.

*Review checklist.*

- Is each prefix answered from a stored list, not a walk of the subtree?
- Do counts decay, and is the half-life chosen with a reason?
- Is the index rebuilt often enough for the season, and swapped in whole?
- Is the debounce delay chosen against the pharmacist's wait?
- Is an exact match always shown?
- Do suggestions show strength and form?
- Is the lookup log free of patient identities?
- Does a test compare the fast index with the slow one?

*Failure stories.* The lab's own first version gave the popular medicines a different order in each data stream, so counts and lookups disagreed and the top five covered 6% of lookups instead of 65%. The fast and slow methods still agreed with each other, because both read the same wrong counts. No outside incident is quoted here.

*Last checked.* December 2026. The details of the cited books (author, title, edition) were checked, but the books were not opened; check the specific edition and section before relying on a page number.

### 38.11 Summary: Store the answer at each node, decay the counts and debounce the phone

- A trie finds a prefix in one step per letter; stored top-k lists make the whole lookup that cheap.
- Decay counts so suggestions follow what people look up now.
- Debounce on the client; consider shipping the index to the phone.

Further reading: Donald E. Knuth, *The Art of Computer Programming, Volume 3: Sorting and Searching*, second edition, Addison-Wesley, 1998, section 6.3 (digital searching and tries). Alex Xu, *System Design Interview: An Insider's Guide*, 2020, the chapter on search autocomplete.

## Chapter 39: A load balancer for a tax-filing portal on deadline day

*Needs: Chapter 6 (an idempotency key makes a request safe to resend), Chapter 11 (retries can multiply load) and Chapter 16 (ways to choose a back end). You will meet: health check, keep-alive, Nagle's algorithm. Time: about 1.5 hours to read, 1 hour for the lab.*

![A busy hall with four service counters. The third, in orange, is empty and an upturned stool stands on it. Clerks serve people at the other three. In front, a guide points two arrivals with envelopes towards the open counters, and another man is already on his way there.](../figures/illustrations/out/39.svg)

**Opening picture.** The counters stand for the portal's servers. When one closes, the guide must notice and send people on, with every return filed once.

### 39.1 The problem: Keep filings flowing, and neither lost nor doubled, while back ends fail

On the last day for filing returns, a revenue authority's portal gets more traffic in a few hours than in the rest of the month. Back-end servers will fail during that day: one crashes and restarts, another slows down as its disk fills. The load balancer in front decides whether taxpayers notice, and, for the request that files a return, whether a return is lost or filed twice.

Chapter 16 compared ways to choose a back end. This chapter builds a working balancer and asks what it must do when back ends fail: notice, avoid, retry, and not do harm by retrying. The question: how does a balancer keep filings flowing, and neither lost nor doubled, when back ends fail?

### 39.2 Learning goals: Notice failure, retry what is safe and file each return once

By the end of this chapter you will be able to:

- build a balancer with health checks and retries over real Hypertext Transfer Protocol (HTTP);
- tell a refused connection from a timeout, and say which requests each lets you retry;
- use an idempotency key so a resent filing is saved once;
- explain why keeping connections alive matters, and the Nagle trap that can make it slower;
- choose a health-check interval.

### 39.3 Core ideas: Skip dead back ends, retry only what is safe and recognise a repeat

**Health check.** A health check is a cheap question the balancer asks each back end on a schedule. The balancer sends GET /health every few seconds and stops sending traffic to a back end that fails, until it answers again. Between checks, it can still send requests to a back end that has just died. A good check also counts a slow answer as a failure.

*Retries, and which are safe.* If the connection is refused, the back end never saw the request, so any request can go to another back end. If the request times out, the back end may have finished it: retrying a read is harmless, but retrying a filing can file it twice. Reads are idempotent; writes need an idempotency key, a unique id (here the return's id) that the store uses to recognise a repeat (Chapter 6).

*Telling the truth after a timeout.* Not retrying is not safe either: the balancer tells the taxpayer "failed" while the return was saved, and the taxpayer files again. With an idempotency key, the second attempt finds the first and answers "already received".

**Keep-alive.** Keep-alive means reusing one connection for many requests. Opening a Transmission Control Protocol (TCP) connection per request costs a handshake and leaves sockets waiting to close, so balancers keep connections to back ends open.

**Nagle's algorithm.** Nagle's algorithm holds back small pieces of data until the other side acknowledges the last one. On a kept-open connection, a reply sent in two small pieces can wait for the other side's delayed acknowledgement; servers that reuse connections turn the algorithm off with TCP\_NODELAY.

Figure 39.1 follows one return through the worst case: the first back end saves it, but the answer comes too late.

![A filer sends a tax return, return-2, to a balancer in front of three back ends that share one ledger. Back end B refuses connections; it fails its health check and is skipped, shown by a cross. Step 1, the balancer sends the return to C. Step 2, C saves it in the ledger, but its answer comes too late. Step 3, the balancer sends the return again, to A. Step 4, A offers the ledger the same id, return-2, and the ledger keeps its one row.](../figures/part5/figure_39_1.svg)

**Figure 39.1.** The balancer skips the dead back end, retries safe requests and files each return once. The return is sent twice, and the ledger still holds one row. Source: section 39.3.


*Takeaway.* Skip back ends that fail their check, retry only what the back end cannot have finished, and give every filing an idempotency key so a resend is recognised.

### 39.4 Worked example: 66 failed requests with no defences, none with checks and retries

Take three back ends with round robin and 600 requests; back end B dies at request 200 and returns at request 400. Table 39.1 compares three balancers.

**Table 39.1.** Failed requests with and without health checks and retries

| Balancer | Failed requests | Why |
| --- | --- | --- |
| No checks, no retries | about 200 ÷ 3 = 66 | every third request goes to B while it is dead |
| Checks every 25 requests | up to 25 ÷ 3 ≈ 8 | B is used until the next check |
| Retry refused connections | 0 | the request moves to the next back end |

Retries hide the failure from users; health checks stop the balancer wasting attempts on it.

*Steps to check the table.*

1. Back end B is dead for 200 of the 600 requests, and round robin sends every third request to it, so about 200 ÷ 3 = 66 fail with no checks and no retries.
2. If the balancer checks every 25 requests, B can be used for up to 25 requests after it dies, and a third of them reach it: about 8.
3. If the balancer retries a refused connection on the next back end, no request fails.

*Try it with.* There are four back ends with round robin and 400 requests; back end C is dead for 100 of them. How many requests fail with no checks and no retries, and how many with a check every 20 requests?

### 39.5 Trade-offs: Check interval, timeout length, retry budget and balancer layer

- *Check interval.* Frequent checks find failures sooner and add load; retries cover the gap. Choose a longer interval when failures are rare; check often when a failed attempt is costly.
- *Timeout length.* A short timeout gives up on a slow back end quickly, and turns more filings into "did it work?".
- *Retry budget.* Retrying everything during an overload multiplies the load (Chapter 11). Cap retries as a share of traffic, and send none when the back ends are already overloaded.
- *Layer 4 or layer 7.* A TCP balancer is faster and sees less; an HTTP balancer can read paths, retry per request and add headers.

### 39.6 Common mistakes: Four ways a balancer loses or doubles a filing

- *Retrying writes after a timeout without an idempotency key.* Returns are filed twice. Fix: send the same key with every retry.
- *Health checks that only test that the port is open.* A slow or broken back end still passes. Fix: ask for a real answer, with a time limit.
- *"Stopping" a test server without closing open connections.* The lab's first version did this: kept-alive connections went on being served, so a "dead" back end failed no requests.
- *Keep-alive with Nagle's algorithm on.* The lab measured 14.6 ms per request instead of 0.19 ms on the machine that produced these figures. Later runs showed almost no difference, so measure it on your own machine.

### 39.7 The lab: Kill a back end, slow another and count the connections

*Goal.* Send 600 requests through a balancer to three real HTTP back ends while one dies and returns; file 60 returns while one back end answers too late; and count the TCP connections with and without keep-alive.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch39_tax_portal_lb/lb_lab.py` in the companion repository. The back ends and the balancer run on this machine. Health checks run every 25 requests instead of every few seconds, so that the counts do not depend on the machine's speed; only Part C's times do.

The balancer's retry decision:

```python
        for i in range(tries):
            port = candidates[(start + i) % len(candidates)]
            try:
                self._send(port, method, path, body, headers or {})
                return "ok"
            except ConnectionRefusedError:
                continue                       # nothing was sent: always safe to try another
            except (TimeoutError, OSError):
                self.timeouts += 1
                if method == "POST" and not self.retry_posts:
                    return "timeout"           # the filing may have been saved: do not resend blindly
                continue
        return "error"
```

*Steps.*

1. Run `python -m labs.ch39_tax_portal_lb.lb_lab`.
2. In Part A, compare the failed requests with and without health checks and retries.
3. Run a shorter day in which B never returns: `--requests 300`.
4. In Part B, compare what filers are told and what is saved, for the three ways of handling a timed-out filing.
5. In Part C, count the TCP connections opened with and without keep-alive.

*Results to expect.* Table 39.2 gives the results (from the lab, default seeds).

**Table 39.2.** Lab results: failed requests, filings and connections

| Run | Result |
| --- | --- |
| Part A | failed: no checks or retries 66; checks only 8; retries only 0; both 0 |
| `--requests 300` | failed: 33; 8; 0; 0 |
| Part B, do not resend | 20 filers told it failed; 60 returns saved; 0 twice |
| Part B, resend | 0 told it failed; 60 saved; 20 saved twice |
| Part B, resend with idempotency key | 0 told it failed; 60 saved; 0 twice |
| Part C | 600 connections without keep-alive, 3 with; times vary by machine |


*When your result differs.* Parts A and B use fixed counts, so the failures and filings in Table 39.2 must match exactly. If they differ, check `--requests` against its default of 600 for the main run. Only the times in Part C vary by machine.

*Limits of the lab.* The three back ends are real HTTP servers, but all run on one machine, and the failure is a scripted dead period. The lab has no network between machines, no half-open connections and no Transport Layer Security (TLS); the 20 filers in Part B are a count chosen to show the effect, not a measured share.

*Check your work.*

- [ ] My counts match the table.
- [ ] I can work out the 66 and the 8.
- [ ] I can say which exception means "safe to retry anything".
- [ ] I can explain why not resending still leads to duplicate returns in real life.

### 39.8 Exercises: Recall the pieces, size the gap between checks, extend the lab

The answers are under Chapter 39 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What does a health check do, and what can happen between two checks?
2. Which failures allow any request to be retried, and which only some?
3. Why do balancers keep connections to back ends open?

*Apply*

4. Three back ends, round robin, no retries, health checks every 60 requests. Back end B dies just after a check. At most how many requests fail before the next check removes it? How many fail if the balancer also retries refused connections?

*Extend the lab*

5. Without retries, run health checks every 5, 25 and 100 requests. How many requests fail, and how many checks are sent?
6. Make back end C slow for reads too. With retries, how many of 120 reads wait for a timeout with and without health checks?
7. Turn Nagle's algorithm back on at the back ends and time requests over kept-alive connections.

*Diagnose*

8. A team checks each back end every 100 requests and says a dead back end is found within a few requests. Find the error.

*Interview question*

9. "Design the load balancing for a tax-filing portal on deadline day. How do you keep filings from being lost or doubled when back ends fail?"

*Write your own*

10. Pick a place where two or more people or machines share the same work, and suppose one stops without warning. State how often anyone checks, and work out the most jobs sent to it before that. Say which jobs are safe to repeat, and what key protects the others.

### 39.9 Design record: A decision record for the deadline-day balancer

Table 39.3 settles, for each way a request can fail, whether the balancer may send it again. Resending timed-out filings blindly saved 20 of 60 returns twice, so filings carry the return's id. The layout follows the decision record in Appendix A.

**Table 39.3.** Decision record for the deadline-day balancer

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Health checks | Every few seconds, counting slow answers as failures | Checks every 5, 25 and 100 requests fail 1, 8 and 33 requests and send 360, 72 and 18 checks (from `solutions/ch39_tax_portal_lb/extensions.py`) | Check traffic itself becomes a load |
| Refused connections | Retry on another back end, for any request | 66 failures without defences fall to 0 with retries (from the lab) | Something between the balancer and the back end can refuse after the request is sent |
| Timed-out reads | Retry | With C slow, no read fails, but 40 of 120 wait for a timeout without health checks and 8 with them (from the extensions) | Reads stop being idempotent |
| Timed-out filings | Retry with the return's id as idempotency key | 60 saved, 0 twice, 0 told it failed; not resending tells 20 filers it failed, blind resending saves 20 twice (from the lab) | The store cannot check a key atomically |
| Connections | Keep alive, with TCP_NODELAY | 3 connections instead of 600; with Nagle's algorithm left on, 14.6 ms a request against 0.19 ms on the machine that produced these figures; another run showed 0.5 ms against 0.35 ms, so measure it on yours (from the lab and the extensions; times vary by machine) | A back end cannot hold many connections open |
| Overload | Cap retries and queue or limit by taxpayer | Judgement, not measured here: retrying everything during overload multiplies load (Chapter 11) | Retries exceed a set share of traffic |

List the requests your own balancer carries and mark each one as safe or unsafe to repeat. For every unsafe one, name the id that lets the store recognise it. Set your check interval last, from the number of failures you can accept between two checks.

### 39.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Use at least two balancers with a shared address, so the balancer is not the single point of failure. Take a back end out after a few failed checks and bring it back after a few good ones, to stop it flapping. Cap retries as a share of traffic, and add a random delay between them. Keep idempotency keys long enough to cover a taxpayer who retries an hour later, and show a clear "your return was received" page once the filing is stored. Scale out before the deadline, not during it.

*Review checklist.*

- Does the health check test a real answer and a time limit, not only an open port?
- Are refused connections retried and timed-out writes protected by an idempotency key?
- Are retries capped?
- Do connections stay open, with TCP_NODELAY set?
- Is there more than one balancer?
- Is a back end taken out and returned only after several checks?
- Does the taxpayer see a clear result after a timeout?
- Is capacity added before the deadline?

*Failure stories.* Stripe's engineering account of idempotency keys explains that a client which retries a payment after a network error could charge the customer twice unless the server recognises the repeat. It gives this as a hazard, not as a recorded incident. Source: Brandur Leach, post on idempotency keys, Stripe engineering blog, 2017, stripe.com/blog/idempotency; read in December 2026; no numbers are taken from it.


### 39.11 Summary: Check health, retry only what is safe and keep connections open

- Health checks avoid dead and slow back ends; retries cover the time between checks.
- Refused connections are always safe to retry; timeouts are safe only for idempotent requests or with an idempotency key.
- Keep connections alive, with TCP\_NODELAY.

Further reading: RFC 9110, *HTTP Semantics*, 2022, section 9.2.2 (idempotent methods). John Nagle, "Congestion Control in IP/TCP Internetworks", RFC 896, 1984.

## Chapter 40: A video-lesson delivery network for rural schools

*Needs: Chapter 14 (a cache keeps popular answers close, and each copy has a time to live) and Chapter 23 (a proxy caches replies and joins identical requests). You will meet: edge cache, origin shield, stale-while-revalidate, conditional request. Time: about 1.5 hours to read, 1 hour for the lab.*

![Seen from the back of a rural classroom, seven pupils at benches and their teacher watch a lesson on a wall screen. Through a wide opening on the right a road leads to a district office, where an orange server box stands on the veranda. A cable runs from it to the classroom.](../figures/illustrations/out/40.svg)

**Opening picture.** The lesson was made far away in the capital. A copy kept in the box at the district office reaches this class quickly.

### 40.1 The problem: Stream lessons to 200 schools over one slow, costly link, and keep them correct

A ministry records lessons by its best teachers and streams them to 200 rural schools in 20 districts. The link from each district to the capital is slow and expensive; inside a district, a server at the district office can reach the schools quickly. Lessons are watched unevenly: this week's mathematics lesson by everyone, last term's history by a few. Teachers fix mistakes in lessons, so copies must be re-checked, and a new lesson released on Monday morning is opened by every school at 08:00.

The design is a small content delivery network: copies kept in one or more layers of cache between the capital and the schools. The question: where should copies of a lesson sit, and how do we keep them fresh without making a teacher wait?

### 40.2 Learning goals: Tier the caches, serve stale safely and make a release cost one fetch

By the end of this chapter you will be able to:

- arrange caches in tiers, and say what each tier saves;
- explain an origin shield and measure its effect on origin traffic;
- use stale-while-revalidate so re-checking does not make users wait;
- prevent a thundering herd on a new release with request coalescing;
- use conditional requests (ETags and 304 replies) to make re-checks cheap.

### 40.3 Core ideas: Tiers share fetches, stale copies hide re-checks and coalescing tames a release

**Edge cache.** An edge cache sits near the users and answers the popular lessons; its misses go up a tier.

**Origin shield.** An origin shield is a regional cache in front of the origin. Without it, every edge goes straight to the origin, and twenty districts fetch the same lesson twenty times over the expensive link. The shield answers the misses the districts share, so the origin sees each popular lesson about once.

*Freshness.* A cached copy is fresh for a set time (Cache-Control max-age), then must be re-checked. Re-checking while the teacher waits puts the origin's latency in front of the class.

**Stale-while-revalidate.** With stale-while-revalidate, the edge serves the stale copy at once and re-checks in the background; the next viewer gets the fresh one.

**Conditional request.** A conditional request asks whether the copy has changed. A re-check can ask "has this changed since the version I have?" (If-None-Match with the copy's ETag). If not, the origin answers 304 Not Modified in a few hundred bytes instead of sending the whole video.

*Thundering herd.* When a new lesson is released and every school opens it at once, every edge misses together. If each miss becomes an origin fetch, the origin gets as many requests as there are schools at the worst moment. Coalescing makes later requests wait for the fetch already in flight.

Read Figure 40.1 from the schools upwards: each tier passes on only what it could not answer.

![Four tiers, read from the bottom up. Schools ask the edge cache in their district; three of the 20 edges are drawn. The edges send their misses to one origin shield, and the shield sends its misses over the capital's link to the origin. Bars beside the tiers are drawn to one scale: 200,000 views in a week reach the edges, 99,209 go up to the shield and 42,388 go up to the origin. The edges answer 50.4% of views.](../figures/part5/figure_40_1.svg)

**Figure 40.1.** Edges answer half the views and the shield more than halves what is left for the origin. The bars shrink on the way up, and only the shortest one crosses the capital's link. Source: section 40.3 and the lab in section 40.7.


*Takeaway.* Let a regional shield answer the misses the districts share, serve stale copies while re-checking in the background, and coalesce misses so a release sends one fetch, not one per school.

### 40.4 Worked example: 900 GB over the link without a shield, 45 GB or less with one

A lesson is 300 MB. Suppose 20 districts each need this week's 30 popular lessons once a day for five days (assumptions). Table 40.1 compares three designs.

**Table 40.1.** Data over the link to the capital: no shield, shield and night pre-load

| Design | Lessons fetched from the origin | Data over the link to the capital |
| --- | --- | --- |
| Each edge fetches each lesson each day | 20 × 30 × 5 = 3,000 | 900 GB |
| Shield keeps each lesson and re-checks it daily | 30 × 5 = 150 requests: 30 first downloads and 120 re-checks | 45 GB if every re-check downloads the lesson again; about 9 GB with 304 replies |
| Lessons pre-loaded to the shield at night | 30 | 9 GB, at night |

A 304 reply saves the re-checks, never the first download: 9 GB is the least this link can carry.

*Steps to check the table.*

1. Without a shield, each of 20 edges fetches each of 30 lessons on each of 5 days: 20 × 30 × 5 = 3,000 fetches, which is 900 GB at 300 MB each.
2. With a shield, only the shield asks the origin: 30 lessons × 5 days = 150 requests, or 45 GB if every one is a full copy. With 304 replies, only the 30 first downloads are full copies: 9 GB.
3. With a night pre-load, each lesson crosses the link once: 30 × 300 MB = 9 GB.

*Try it with.* There are 10 districts, 20 popular lessons of 200 MB, and 5 days. How much data crosses the link to the capital with no shield, and with a shield that downloads each lesson once and afterwards gets only 304 replies?

### 40.5 Trade-offs: Freshness against load, stale serving, cache size and push or pull

- *Freshness against load.* Short freshness times spread corrections quickly and cause more re-checks. Choose short freshness times when corrections must reach schools within hours; choose long ones when lessons rarely change.
- *Stale serving.* Stale-while-revalidate hides latency and may show a version one re-check old; set a limit on how stale.
- *Cache size.* Bigger edges answer more views; the origin only notices once edges hold more than the shield already covers.
- *Push or pull.* Pre-loading popular lessons at night uses idle links; pulling on demand needs no forecast. Choose push when the popular lessons are known in advance and the link is idle at night; choose pull when demand is hard to forecast.

### 40.6 Common mistakes: Four ways a lesson network wastes its slow link

- *No shield.* Every district fetches the same popular lesson over the expensive link. Fix: put one shared cache in front of the origin.
- *Re-checks that download the whole file.* An unchanged lesson of 300 MB crosses the link again. Fix: use ETags and 304 replies.
- *No coalescing.* A release turns into a burst of identical origin fetches. Fix: let one request fetch and the rest wait.
- *One freshness time for everything.* Video segments never change; playlists and lesson lists do. Fix: long times for segments, short ones for lists.

### 40.7 The lab: Serve a week of views, re-check hourly and release a lesson to every school

*Goal.* Serve a week of lesson views through district edges with and without a shield; re-check lessons hourly with and without stale-while-revalidate; and release a new lesson to every school at once.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch40_lesson_cdn/cdn_lab.py` in the companion repository. The simulation uses 2,000 lessons with Zipf popularity and a fixed seed; edges and the shield are least-recently-used (LRU) caches.

What an edge does with a fresh, stale or missing lesson:

```python
    for now, school, lesson in requests:
        edge = edges[school % DISTRICTS]
        state = edge.look(lesson, now)
        if state == "fresh":
            out["edge_hit"] += 1
            continue
        if state == "stale" and swr:
            out["served_stale"] += 1             # the teacher gets the stale copy at once
            fetch_from_above(lesson, now)        # refreshed in the background
            edge.put(lesson, now)
            continue
        out["waited"] += 1                       # the teacher waits for the fetch
        fetch_from_above(lesson, now)
        edge.put(lesson, now)
```

*Steps.*

1. Run `python -m labs.ch40_lesson_cdn.cdn_lab`.
2. In Part A, compare origin fetches with and without the shield.
3. Give the edges more room: `--edge-size 400`.
4. In Part B, compare the views on which teachers wait, with and without stale-while-revalidate; then re-check every six hours: `--ttl-hours 6`.
5. In Part C, count origin fetches for the Monday release with and without coalescing.

*Results to expect.* Table 40.2 gives the results (from the lab, default seeds).

**Table 40.2.** Lab results: shield, stale-while-revalidate and coalescing

| Run | Result |
| --- | --- |
| Part A | edges answer 50.4%; origin fetches 99,209 without the shield, 42,388 with it |
| `--edge-size 400` | edges answer 71.1%; origin 57,791 without, 35,275 with |
| Part B, hourly re-checks | teachers wait on 135,881 views; with stale-while-revalidate 99,209 (36,672 served stale); origin 65,358 either way |
| `--ttl-hours 6` | waits 104,233 against 99,209 (5,024 served stale); origin 44,261 |
| Part C | 77 origin fetches without coalescing, 1 with |

With stale-while-revalidate the 99,209 waits that remain are lessons the edge did not hold at all.

*When your result differs.* The seed is fixed, so every count in Table 40.2 must match exactly. If they differ, check `--edge-size` and `--ttl-hours` against their defaults for the main run.

*Limits of the lab.* The lab counts fetches, not bytes or seconds, and a view is a single request. There is no link failure, no partial download of a video, and no schools going offline, which a rural network has often.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can say why the edges' hit ratio does not change when the shield is added.
- [ ] I can say which waits stale-while-revalidate removes and which it cannot.
- [ ] I can explain the 77 fetches in Part C.

### 40.8 Exercises: Recall the pieces, count the link, extend the lab

The answers are under Chapter 40 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What does a shield do that edges cannot, and what does each of the two cache tiers save?
2. What is stale-while-revalidate, and what does a viewer see?
3. What is request coalescing, and when does it matter?

*Apply*

4. A new 300 MB lesson is fetched once by each of 12 district edges. How much data crosses the link to the capital with no shield, and with a shield that fetches it once? The next day each edge re-checks the lesson through the shield, the shield re-checks it once, and it has not changed (a 1 KB 304 reply). How much crosses the link then?

*Extend the lab*

5. Of the week's origin requests with hourly re-checks, how many re-check a stale copy? How much data crosses the link if each downloads the 300 MB lesson, and if each gets a 1 KB 304 reply?
6. With the shield, measure the edge hit ratio and origin fetches for edges of 50, 100, 200, 400 and 800 lessons.
7. Without coalescing, how many origin fetches does the release cause when a fetch takes 0.5, 2 and 5 seconds?

*Diagnose*

8. A team turns on stale-while-revalidate and says that once a correction is published, the next viewer sees the corrected lesson. Find the error.

*Interview question*

9. "Design video delivery for rural schools over slow, expensive links to the capital, so that new lessons arrive on time and corrections spread."

*Write your own*

10. Find a file that many people in one building download, such as a past paper or a price list. Compute the data that crosses the internet link with no local copy, and with one local copy that is re-checked daily. State how old a copy may be.

### 40.9 Design record: A decision record for the lesson network

The first row of Table 40.3 is the one that costs money: a shield between the districts and the capital cuts origin fetches from 99,209 to 42,388. The other rows of this decision record (template in Appendix A) settle freshness and the Monday release.

**Table 40.3.** Decision record for the lesson network

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Tiers | District edges plus a regional shield | The origin sees 42,388 fetches with the shield against 99,209 without it; edges answer 50.4% either way (from the lab) | The shield itself becomes the bottleneck |
| Edge size | Start with 100 lessons; more than 200 to cut the origin's load | Edges of 50 to 800 lessons answer 40.3% to 80.6% of views, but the origin falls from 42,454 to 24,910 fetches only as edges grow past 200 (from `solutions/ch40_lesson_cdn/extensions.py`) | Disk at the district offices costs more than the link |
| Freshness | Stale-while-revalidate with a stated window | 135,881 waiting views fall to 99,209, with 36,672 served stale; the origin sees 65,358 either way (from the lab) | A correction must reach classes at once |
| Re-checks | Conditional, with ETags | 19,607 GB if each re-check downloads the lesson, 12,721 GB with 304 replies (from the extensions) | Lessons change more than they stay |
| Release | Coalesce at the shield and edges | 77 origin fetches without coalescing, 1 with; 20 to 200 as a fetch slows from 0.5 s to 5 s (from the lab and the extensions) | Many viewers wait on one fetch that fails |
| Pre-loading | Next week's lessons to the shield at night | Judgement, not measured: it uses an idle link and needs a forecast of popularity | The forecast is often wrong |

For your own network, put in the size of one file, the number of sites and the price of a gigabyte on your dearest link. If the sites rarely want the same file, a shield saves little, and the first row changes.

### 40.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Give video segments long freshness times, since they never change, and playlists short ones. Put a limit on how stale a served copy may be. Let a school keep watching from its edge when the link to the capital is down, and pre-load next week's lessons while the link is idle. Name each file by a hash of its content, so a corrected lesson is a new file and no old copy can be mistaken for it. Watch the shield's hit ratio and the bytes over the link: the bytes are what the ministry pays for.

*Review checklist.*

- Is there a shield between the edges and the origin?
- Do re-checks use ETags and 304 replies?
- Does stale-while-revalidate have a limit?
- Do misses on the same lesson coalesce?
- Do segments and playlists have different freshness times?
- Can a school watch while the link is down?
- Is the next week's popular content pre-loaded at night?
- Is the shield's hit ratio measured?

*Failure stories.* A cache that waits for the origin each time a copy expires makes its users wait too. RFC 5861, for the Hypertext Transfer Protocol (HTTP), defines the stale-while-revalidate directive so that a cache can answer with the expired copy while it re-checks in the background. Source: RFC 5861, *HTTP Cache-Control Extensions for Stale Content*, 2010, introduction read in December 2026; no numbers are taken from it.


### 40.11 Summary: Tier the caches, serve stale while re-checking and coalesce a release

- Edges answer the popular content; a shield answers what the edges share.
- Serve stale while re-checking; make re-checks conditional.
- Coalesce misses so a release costs one fetch.

Further reading: RFC 9111, *HTTP Caching*, 2022. RFC 5861, *HTTP Cache-Control Extensions for Stale Content*, 2010 (stale-while-revalidate).

## Chapter 41: A key-value store for SIM-card registrations

*Needs: Chapter 3 (the consistency, availability, partition tolerance (CAP) theorem), Chapter 7 (replicas and quorums), Chapter 17 (key-value databases) and Chapter 19 (replication). You will meet: quorum, hinted handoff, read repair, anti-entropy, Merkle tree. Time: about 2 hours to read, 1 hour for the lab.*

![At a market table under an umbrella a registration agent holds up an identity card with no words in one hand and a small orange SIM card in the other. The customer stands at the end of the table and watches. A phone lies between them.](../figures/illustrations/out/41.svg)

**Opening picture.** The agent ties one tiny subscriber identity module (SIM) card to one identity card. That small record must survive even when a machine fails.

### 41.1 The problem: Keep every SIM registration readable and never lose one while machines fail

Every SIM card must be registered to a national ID before it works. Agents in shops and markets register cards all day; fraud checks and the regulator read registrations back, by phone number. Each record is small, and the only question ever asked is "what is the registration for this number?": a key-value store. It must keep working when a machine fails, and never lose a registration.

The design puts each record on three of six machines. The question: how many of the three must a write reach and a read ask, and how do the ones that missed a write catch up?

### 41.2 Learning goals: Place replicas, choose W and R, and repair what a failure missed

By the end of this chapter you will be able to:

- place keys and replicas with a hash ring;
- choose W and R for N replicas, and say why R + W > N gives up-to-date reads;
- measure what each choice costs in failed operations when nodes fail;
- repair missed writes with hinted handoff and read repair;
- find differences between replicas with a Merkle tree.

### 41.3 Core ideas: Overlapping quorums give fresh reads, and three repairs close the gaps

*A ring.* Hash each node (several times, as virtual nodes) and each key onto a circle. A key's replicas are the first N distinct nodes clockwise from it. Adding a node moves only the keys next to it (Chapter 45).

**Quorum.** A quorum is the number of replicas an operation must reach. Each write goes to all N replicas and succeeds once W acknowledge; each read asks R replicas and takes the newest version. If R + W > N, any read set and any write set share at least one replica, so a read sees the latest successful write. Bigger W makes writes fail when nodes are down; bigger R does the same to reads (Chapters 3 and 7).

*No single coordinator.* A store that asks one coordination service which node owns each key has made that service a single point of failure: when it is down, no request can find its key. Let every node hold the ring (Chapter 45), and keep the coordination service on the control path only (adding nodes, changing the ring), never on the path of each read or write.

*Missed writes.* A replica that was down misses writes. Three repairs cover that, each at a different scale.

**Hinted handoff.** Another node accepts the write for the missing replica, with a note, and hands it over when the replica returns.

**Read repair.** A read that finds an old version writes the newest one back to the replicas it asked.

**Anti-entropy.** Replicas compare their data in the background and copy what differs.

**Merkle tree.** Comparing every record between two replicas sends everything. A Merkle tree hashes records into leaves and each pair of hashes into a parent; two replicas compare roots, and open only the branches whose hashes differ, down to the few leaves where records differ.

Figure 41.1 places one record on the ring, then shows why a write to two nodes and a read from two must meet.

![Left: six nodes, n1 to n6, stand clockwise on a ring. A record falls between n1 and n2, and an arc runs clockwise from it through n2, n3 and n4, the three nodes that store it. Right: the same three nodes in a row. A write reaches n2 and n3, which hold the new version, and misses n4, which holds the old one; two acknowledgements are enough. A read asks n3 and n4 and takes the newest answer, so it gets the new version from n3. In the lab, W=2 with R=2 gives 0 stale reads and W=1 with R=1 gives 422.](../figures/part5/figure_41_1.svg)

**Figure 41.1.** A record lives on the next three nodes clockwise, and quorums of two overlap. Node n3 belongs to both the write and the read, and it holds the new version. Source: section 41.3 and the lab in section 41.7.


*Takeaway.* Pick read and write quorums that overlap so a read meets the latest write, and close the gaps with hinted handoff, read repair and anti-entropy.

### 41.4 Worked example: Writing to two of three replicas fails in under 1% of operations

With N = 3 and each node down 5% of the time, independently, Table 41.1 gives the chance that an operation fails for each write quorum.

**Table 41.1.** Chance an operation fails for each write quorum

| Setting | Fails when | Chance per operation |
| --- | --- | --- |
| W = 1 | all 3 replicas are down | 0.05³ = 0.0125% |
| W = 2 | 2 or more are down | 3 × 0.05² × 0.95 + 0.05³ ≈ 0.73% |
| W = 3 | any one is down | 1 − 0.95³ ≈ 14.3% |

Of the lab's 10,000 or so writes, that predicts about 1, 73 and 1,430 failures; the lab measures 3, 80 and 1,443. W = 2, R = 2 costs under 1% of operations and gives up-to-date reads.

*Steps to check the table.*

1. With W = 1, a write fails only if all 3 replicas are down: 0.05³ = 0.000125, or 0.0125%.
2. With W = 2, it fails if 2 or 3 are down: 3 × 0.05² × 0.95 + 0.05³ ≈ 0.73%.
3. With W = 3, it fails if any one is down: 1 − 0.95³ ≈ 14.3%. For about 10,000 writes, that is about 1, 73 and 1,430 failures.

*Try it with.* Each of 3 replicas is down 10% of the time, independently. What is the chance that a write fails with W = 1, and with W = 2?

### 41.5 Trade-offs: W and R against failed operations, and availability against overlap

- *W and R.* Choose a low W when registrations must not fail and fraud checks may read a slightly old record; choose R + W > N when every read must see the latest one.
- *Sloppy quorums.* Counting a hint-holding stand-in towards W keeps writes available during outages, and weakens the overlap guarantee until hints are delivered. Choose strict quorums when a stale read is worse than a refused write.
- *Conflicts.* Two agents updating one number at once need versions and a rule (last writer wins, or keep both and decide later).
- *Tree size.* More Merkle leaves mean more hashes to keep and fewer records to send when they differ.

### 41.6 Common mistakes: Four ways a replicated store serves old data or loses a write

- *R + W ≤ N, expecting fresh reads.* Reads can miss the latest write. Fix: choose R + W > N, such as 2 and 2 of 3.
- *Replicas on the same rack.* One power failure takes all three. Fix: spread them over racks or sites.
- *No anti-entropy.* Hints are lost if the stand-in fails, and nobody notices. Fix: compare replicas in the background with Merkle trees.
- *Last writer wins with unsynchronised clocks.* A machine with a fast clock wins every conflict. Fix: give each record a version number, or measure and bound the clock error.

### 41.7 The lab: Run quorums, take a node down for a third of a day and compare two replicas

*Goal.* Run 20,000 registrations and lookups while nodes fail at random, with five W and R settings; take one node down for a third of the day with and without hinted handoff; and find the 37 records on which two replicas of 50,000 disagree.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch41_sim_kv_store/kv_lab.py` in the companion repository. The store is simulated in one process with a fixed seed; the ring uses 32 virtual nodes per machine.

A read asks R replicas that are up and keeps the newest version:

```python
            asked = rng.sample(up, r)
            seen = max((stores[node].get(key, -1) for node in asked), default=-1)
            if seen < latest.get(key, -1):
                out["stale_reads"] += 1
            if read_repair and seen >= 0:
                for node in asked:
                    stores[node][key] = seen
```

*Steps.*

1. Run `python -m labs.ch41_sim_kv_store.kv_lab`.
2. In Part A, compare failed writes, failed reads and stale reads for each W and R.
3. Make nodes fail more often: `--p-down 0.2`.
4. In Part B, count the records n3 has out of date when it returns, with and without hinted handoff.
5. In Part C, compare the work of finding the differing records; then try a smaller tree: `--leaves 64`.

*Results to expect.* Table 41.2 gives the results (from the lab, default seeds).

**Table 41.2.** Lab results: quorums, hinted handoff and Merkle trees

| Run | Result |
| --- | --- |
| Part A, W=1 R=1 | 3 writes failed; 422 stale reads |
| Part A, W=2 R=1 | 80 writes failed; 390 stale reads |
| Part A, W=2 R=2 | 81 writes and 67 reads failed; 0 stale |
| Part A, W=3 R=1 / W=1 R=3 | 1,443 writes failed / 1,421 reads failed; 0 stale |
| `--p-down 0.2` | W=1 R=1: 1,618 stale; W=2 R=2: 988 writes and 1,102 reads failed, 0 stale |
| Part B | n3 holds 12,285 records; 4,018 out of date without hinted handoff, 0 with it |
| Part C | 100,000 records read (50,000 on each replica); or 379 hashes and 3,574 records with 1,024 leaves, finding all 37 |
| `--leaves 64` | 113 hashes, 45,304 records |

Record counts in Part C include both replicas' copies.

*When your result differs.* The store is simulated with a fixed seed, so every count in Table 41.2 must match exactly. Failure counts in Part A are random draws, so a changed `--p-down` or a different seed moves them; compare them with the estimates in Table 41.1 and expect the same order of size.

*Limits of the lab.* All nodes are objects in one process, and a node is either up or down. There is no network partition, slow node, disk fault or clock error, and the records are small and fixed in number. A write that fails leaves nothing behind here; in a real store it may already have reached one replica, and a later read can return it.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can say which settings give fresh reads, and why.
- [ ] I can predict W=3's failures from the chance a node is down.
- [ ] I can explain how a Merkle tree narrows 100,000 records to a few thousand.

### 41.8 Exercises: Recall the pieces, choose a quorum, extend the lab

The answers are under Chapter 41 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. How does a hash ring choose a key's replicas?
2. Why does R + W > N give up-to-date reads?
3. What do hinted handoff, read repair and anti-entropy each fix?

*Apply*

4. A store keeps N = 5 replicas, and each node is down 10% of the time. Which of W/R = 3/3, 2/2, 4/2 and 1/5 give up-to-date reads? What is the chance that a write fails with W = 3, and with W = 5?

*Extend the lab*

5. With N = 5 and nodes down 20% of the time, compare W/R of 3/3, 4/2, 2/4, 5/1 and 2/2.
6. With W = 1 and R = 2, count stale reads with and without read repair.
7. Compare Merkle trees of 64, 256, 1,024, 4,096 and 16,384 leaves: hashes compared and records exchanged.

*Diagnose*

8. A team says read repair keeps every replica up to date, so it has dropped anti-entropy. Find the error.

*Interview question*

9. "Design a store for SIM-card registrations keyed by phone number that keeps working when machines fail and never shows a fraud check an old registration."

*Write your own*

10. Suppose a savings-group ledger, or another record you care about, is kept in three places. Estimate the chance that a place is out of reach. Compute how often a write fails for W = 1, 2 and 3, then choose W and R with a reason.

### 41.9 Design record: A decision record for the registration store

Table 41.3 fixes how many replicas a registration must reach before the agent is told "done". Two of three is the answer: 81 failed writes in about 10,000, and 0 stale reads against 422 with one replica. Use the decision record in Appendix A for your own version.

**Table 41.3.** Decision record for the registration store

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Placement | Three replicas on a ring with virtual nodes, in different racks | Replicas in one rack fail together; the lab spreads each machine over 32 points on the ring | A whole site must survive, which needs replicas in another site |
| Quorum | W = 2, R = 2 | 81 writes and 67 reads failed of about 20,000, with 0 stale reads; W = 1, R = 1 failed 3 writes but returned 422 stale reads (from the lab) | Nodes fail more often: at 20% down, W = 2, R = 2 failed 988 writes and 1,102 reads |
| Short outage | Hinted handoff | A node down a third of the day came back with 4,018 of 12,285 records out of date, and 0 with hints (from the lab) | Outages outlast the time a stand-in keeps its hints |
| Reads | Read repair | With W = 1, R = 2, stale reads fell from 26 to 17 (from `solutions/ch41_sim_kv_store/extensions.py`) | Most keys are read rarely, so reads repair little |
| Background repair | Merkle trees of about 1,024 leaves | 379 hashes and 3,574 records found all 37 differences between two replicas of 50,000; 64 leaves needed 45,304 records (from the lab) | Leaves hold many records each, so the tree is too shallow |
| Conflicts | A version on each record and a stated rule | Judgement, not measured: last writer wins is simple and depends on trusted clocks | Two agents often update one number at once |

Before you copy W = 2 and R = 2, find out how often your own machines are down and put that figure into Table 41.1. Then name one read in your system that may be old and one that may not, because they need not share the same R.

### 41.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Spread the three replicas across racks or sites, and test the loss of a whole rack before it happens. Version every record, and decide what a conflict does before the first one arrives. Run anti-entropy at a low priority so that repair does not slow registrations, and watch how many hints are waiting, since a growing pile means a replica has been gone too long. Replace a failed machine by streaming its ranges from the other replicas, and throttle the stream. Keep the registration and the national-ID index separate, because one is read by number and the other by person.

*Review checklist.*

- Are the replicas in different racks or sites?
- Is R + W > N for the reads that must be fresh?
- What do writes do when W replicas are not up?
- Do hints expire, and does anti-entropy catch what they miss?
- Is there a stated rule for two writes to one key?
- Do clocks, if used for versions, have a known error?
- Is the repair traffic limited?
- Is a rack failure tested?

*Failure stories.* The Dynamo paper describes a store built for shopping carts, where refusing a write cost more than showing an old cart. Its designers accepted writes during failures with hinted handoff and repaired differences later with Merkle trees. Source: DeCandia and others, "Dynamo: Amazon's Highly Available Key-value Store", SOSP, 2007, details checked in December 2026; no numbers are taken from it.


*Last checked.* December 2026. The Dynamo paper's details were checked, but the paper was not read again; check any product that claims the same features against its current documentation.

### 41.11 Summary: Overlap the quorums, hand off short outages and compare trees for the rest

- Hash rings place keys and replicas; virtual nodes even out the load.
- R + W > N gives fresh reads; W and R decide what fails during outages.
- Hinted handoff, read repair and Merkle-tree anti-entropy bring replicas back together.

Further reading: Giuseppe DeCandia et al., "Dynamo: Amazon's Highly Available Key-value Store", SOSP, 2007. Ralph C. Merkle, "A Digital Signature Based on a Conventional Encryption Function", CRYPTO, 1987.

## Chapter 42: A cache for national exam results on results day

*Needs: Chapter 14 (a cache keeps popular answers close, and each copy has a time to live) and Chapter 23 (identical requests can share one fetch). You will meet: cache stampede, early refresh, cache penetration, Bloom filter, cache avalanche. Time: about 1.5 hours to read, 1 hour for the lab.*

![A teacher pins the first sheet to a noticeboard on a school wall. The clock above the board shows ten. A large crowd of candidates in school shirts presses in from both sides, and all of them look at the sheet.](../figures/illustrations/out/42.svg)

**Opening picture.** Ten o’clock, one sheet and everyone at once. A results database meets the same crowd when its cache fails.

### 42.1 The problem: Keep the database alive at 10:00 when three cache failures each send a flood

At 10:00 the examinations board publishes results for 600,000 candidates. Within minutes, candidates, parents, schools and newspapers ask for individual results, school lists and the national summary. A cache in front of the results database takes most of the load; but on results day caches fail in three particular ways, each of which sends a flood to the database at the worst moment. The question: how do we protect the results database when a cache fails in the first minutes of results day?

### 42.2 Learning goals: Stop a stampede, a penetration and an avalanche, and size the filter

By the end of this chapter you will be able to:

- recognise a cache stampede and stop it with single-flight rebuilds and early refresh;
- recognise cache penetration and stop it with negative caching and a Bloom filter;
- recognise a cache avalanche and stop it with jittered lifetimes;
- size a Bloom filter for a false-positive rate;
- say when each fix helps and when it does not.

### 42.3 Core ideas: One rebuild at a time, a filter of real keys and lifetimes with jitter

**Cache stampede.** A hot page (the national summary) expires. In the two seconds it takes to rebuild, a thousand requests miss, and each starts its own rebuild. One rebuild at a time (a lock, or single flight) keeps the database to one query; the others wait.

**Early refresh.** Better than waiting is refreshing before expiry. XFetch lets each request, while the page is still fresh, start a background rebuild with a chance that rises as expiry nears, so the page is replaced before anyone misses.

**Cache penetration.** Lookups for candidate numbers that do not exist (typing mistakes, scrapers trying numbers) never find anything in the cache, so every one reaches the database. Caching "not found" for a short time (negative caching) helps when the same wrong numbers repeat.

**Bloom filter.** A Bloom filter of every real number answers "certainly not" for almost all wrong ones without touching the database; it can say "maybe" for a few wrong numbers, never "no" for a real one.

**Cache avalanche.** Pages cached in the same minute with the same lifetime all expire in the same minute an hour later. Adding a random extra lifetime (jitter) spreads the expiries; so does warming the cache gradually.

Three different floods reach the same database in Figure 42.1, and no single fix stops them all.

![Three rows, each with a failure on the left and its fix on the right. Stampede: a hot page expires, so every request passes the cache and goes to the database to rebuild it; with one rebuild at a time, a lock lets one request through and the rest wait. Rebuilds fall from 4,000 to 4. Penetration: lookups of wrong numbers pass the cache and reach the database; a Bloom filter turns nearly all of them away. Queries fall from 40,719 to 805. Avalanche: pages cached together all expire together; with jitter each lives a little longer by a random amount, so the expiries spread out. The busiest second falls from 1,074 rebuilds to 138.](../figures/part5/figure_42_1.svg)

**Figure 42.1.** Stampede, penetration and avalanche each have a separate fix: one rebuild at a time, a Bloom filter and jitter. The counts are from the lab. Source: section 42.3 and the lab in section 42.7.


*Takeaway.* Allow one rebuild at a time, put a Bloom filter of real keys in front of the database, and add jitter to lifetimes so results do not all expire together.

### 42.4 Worked example: A Bloom filter of 702 KB holds back nearly every wrong lookup

Table 42.1 sizes a Bloom filter for 600,000 real candidate numbers with a 1% false-positive rate. The number of bits is m = −n ln p / (ln 2)², where n is how many numbers are stored, p is the false-positive rate and ln is the natural logarithm. The number of hash functions is k = (m / n) ln 2.

**Table 42.1.** Sizing a Bloom filter for 600,000 candidate numbers

| Quantity | Formula | Value |
| --- | --- | --- |
| Bits | m = −n ln p / (ln 2)² | 600,000 × 4.61 / 0.48 ≈ 5.75 million bits, about 702 KB |
| Hash functions | k = (m / n) ln 2 | 9.6 × 0.69 ≈ 7 |
| Wrong lookups still reaching the database | p of them | 1 in 100 |

Under a megabyte of memory turns 40,000 wasted database queries into a few hundred.

*Steps to check the table.*

1. With p = 0.01, ln p is about −4.61, so m = 600,000 × 4.61 / 0.48 ≈ 5.75 million bits, about 702 KB.
2. The bits per number are 5.75 million ÷ 600,000 ≈ 9.6, so k = 9.6 × 0.69 ≈ 7 hash functions.
3. A 1% false-positive rate lets 1 wrong lookup in 100 reach the database.

*Try it with.* A filter must hold 200,000 candidate numbers at a 1% false-positive rate. About how many bits does it need, and how many hash functions?

### 42.5 Trade-offs: Waiting against rebuilds, and memory against false alarms

- *Waiting or stale.* One rebuild at a time protects the database but makes requests wait; early refresh avoids the wait at the cost of a few extra rebuilds. Allow one rebuild at a time when the database is the weak point; choose early refresh when a wait of several seconds is not acceptable.
- *Negative caching.* Helps with repeated wrong keys; must expire quickly, in case the key is created.
- *Bloom filters.* Cannot delete entries (a counting filter can) and must be rebuilt when the set of real keys changes. Choose a filter when many lookups are for numbers that do not exist and the real keys are fixed for the day; skip it when keys change all the time.
- *Jitter.* Spreads expiries; some pages live up to ten minutes longer, so a correction can take that much longer to show.

### 42.6 Common mistakes: Four ways a results-day cache lets a flood through

- *The same lifetime for everything cached at once.* Everything expires together. Fix: add jitter to each lifetime.
- *Letting every miss rebuild a hot page.* One expiry becomes hundreds of identical queries. Fix: one rebuild at a time.
- *Trusting negative caching against scrapers.* Random wrong numbers rarely repeat; the lab's negative cache saved 90 queries out of 40,719.
- *Warming nothing before a known peak.* Results day is in the calendar, yet the first requests find an empty cache. Fix: build the summary and the busiest pages before the results are announced.

### 42.7 The lab: Rebuild a hot page, look up missing numbers and expire 60,000 pages together

*Goal.* Serve the summary page at 500 requests a second with no protection, one rebuild at a time, and early refresh; serve 200,000 lookups of which 20% are for numbers that do not exist; and expire 60,000 pages cached in the same minute, with and without jitter.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch42_results_cache/results_cache_lab.py` in the companion repository. Each part is a simulation with a fixed seed.

What a request does to the summary page, for each mode:

```python
    for i in range(rps * seconds):
        now = i / rps
        if done_at is not None and now >= done_at:
            expires, done_at = done_at + ttl, None        # the rebuilt copy goes into the cache
        if now < expires:
            if (mode == "early" and done_at is None
                    and now + beta * rebuild_s * -math.log(1 - rng.random()) >= expires):
                rebuilds += 1                             # refresh in the background; nobody waits
                done_at = now + rebuild_s
            continue
        waited += 1
        if mode == "none":
            rebuilds += 1                                 # every miss goes to the database
            if done_at is None:
                done_at = now + rebuild_s
        elif done_at is None:
            rebuilds += 1                                 # the first miss rebuilds; later ones wait for it
            done_at = now + rebuild_s
```

*Steps.*

1. Run `python -m labs.ch42_results_cache.results_cache_lab`.
2. In Part A, compare database rebuilds and waiting requests for the three modes.
3. Quadruple the traffic: `--rps 2000`.
4. In Part B, compare database queries for the three ways of handling missing numbers; then make half the lookups wrong: `--invalid 0.5`.
5. In Part C, compare the busiest second with and without jitter; then try less jitter: `--jitter-min 2`.

*Results to expect.* Table 42.2 gives the results (from the lab, default seeds).

**Table 42.2.** Lab results: stampede, penetration and avalanche

| Run | Result |
| --- | --- |
| Part A | no protection 4,000 rebuilds, 4,000 waited; one at a time 4 rebuilds, 4,000 waited; early refresh 7 rebuilds, 1,000 waited |
| `--rps 2000` | 16,000; 4 (16,000 waited); 9 (4,000 waited) |
| Part B | 40,719 database queries; with "not found" cached 40,629; with a Bloom filter 805 |
| `--invalid 0.5` | 100,598; 100,064; 1,280 |
| Part C | busiest second 1,074 rebuilds without jitter; 138 with up to 10 minutes |
| `--jitter-min 2` | busiest second 548 |

The 1,000 waits left under early refresh are the very first build, before anything was cached; pre-warming removes them too.

*When your result differs.* Each part uses a fixed seed, so the counts in Table 42.2 must match exactly. If they differ, check `--rps`, `--invalid` and `--jitter-min` against their defaults for the main run. The Bloom filter's false positives depend on the number of bits and hash functions chosen.

*Limits of the lab.* The database is a counter: in Part A a rebuild takes a fixed two seconds, however many run at once, and in the other parts it takes no time. The lab does not model a slow database under load, a cache server that restarts, or the page content, only how many rebuilds and queries happen.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can explain why one rebuild at a time still leaves 4,000 waits.
- [ ] I can say why negative caching barely helps here.
- [ ] I can size a Bloom filter by hand.

### 42.8 Exercises: Recall the pieces, size a filter, extend the lab

The answers are under Chapter 42 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What is a cache stampede, and what are two ways to stop it?
2. What is cache penetration, and how does a Bloom filter stop it?
3. What is a cache avalanche, and how does jitter help? For each of the three fixes, say when it helps and when it does not.

*Apply*

4. A board holds 100,000 real candidate numbers. Size a Bloom filter for a 1% false-positive rate: how many bits, how many kilobytes and how many hash functions?

*Extend the lab*

5. Draw wrong numbers from 5,000 common mistakes, so that they repeat. Compare the three ways of handling missing numbers.
6. Build Bloom filters at 10%, 1% and 0.1% false-positive rates. How much memory does each take, and how many queries still reach the database?
7. Run early refresh with beta 0.5, 1, 2 and 4. How many rebuilds, and how many waits?

*Diagnose*

8. A team stores a 'no such candidate' answer for an hour for every wrong number and says this stops cache penetration. Find the error.

*Interview question*

9. "Design the caching for national exam results so that the database survives 10:00 on results day."

*Write your own*

10. Name a results list or notice that everyone in your school or town wants at once. Estimate requests a minute and the time to produce it. Count how often it is produced with no protection and with one producer, and size a Bloom filter for its valid numbers.

### 42.9 Design record: A decision record for the results cache

Table 42.3 keeps one decision for each flood and one for each setting that goes with it. The settings deserve as much care as the choice: with beta at 4 instead of 1, early refresh makes 58 rebuilds instead of 7. Appendix A explains the columns of a decision record.

**Table 42.3.** Decision record for the results cache

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Hot page | Early refresh, with one rebuild at a time as a backstop | 4,000 rebuilds without protection, 4 with one at a time (4,000 requests waited), 7 with early refresh (1,000 waited, all at the cold start) (from the lab) | The first build cannot be done before the peak |
| Refresh timing | Beta about 1 | Beta 0.5, 1, 2 and 4 gave 5, 7, 25 and 58 rebuilds, with only the cold-start waits (from `solutions/ch42_results_cache/extensions.py`) | Rebuilds are cheap, or a miss is costly enough to refresh earlier |
| Wrong numbers | Bloom filter of real numbers | 40,719 queries without protection, 40,629 with negative caching, 805 with the filter (from the lab) | The set of real numbers changes often, so the filter needs rebuilding |
| Filter size | 1% false-positive rate | 351 KB and 4,439 queries at 10%; 702 KB and 805 at 1%; 1,053 KB and 441 at 0.1% (from the extensions) | Memory is short, or each wasted query is costly |
| Negative caching | Short, as a second layer | Saved 90 of 40,719 queries for random wrong numbers, but cut 40,465 to 5,404 when wrong numbers repeated (from the lab and the extensions) | Scrapers try each number once |
| Lifetimes | Add jitter of up to 10 minutes | The busiest second fell from 1,074 rebuilds to 138; 2 minutes of jitter gave 548 (from the lab) | Pages must all change at the same moment |

In your own system, first find out which of the three floods you have. Count how many cache misses are for keys that exist, how many are for keys that do not, and how many pages were cached in the same minute. Fill in only the rows that your counts support.

### 42.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Warm the cache before the peak, in stages, with jittered lifetimes. Keep published results unchanged, so that lifetimes can be long, and put a content delivery network in front of static pages. Limit requests for each client, because a scraper is also a penetration. Alarm on the database's query rate and on the hit ratio of the hot pages, since a sudden fall in the hit ratio can be the first sign of a stampede. Keep a plain, static fallback page for the national summary if the rebuild fails.

*Review checklist.*

- Does one rebuild at a time protect each hot page?
- Is early refresh used for pages everyone reads?
- Is there a filter or other guard against lookups for keys that do not exist?
- Do cached lifetimes carry jitter?
- Is the cache warmed before a known peak?
- Is there a request limit for each client?
- Is the hit ratio of the hot pages watched?
- Is there a static fallback?

*Failure stories.* The XFetch paper describes the stampede, which others call the dogpile effect: when a popular entry expires, many requests miss together and rebuild it at once, and the database behind the cache can fall over. Its early-refresh rule is written to remove that moment. Source: Vattani, Chierichetti and Lowenstein, "Optimal Probabilistic Cache Stampede Prevention", PVLDB, 2015, details checked in December 2026; no numbers are taken from it.


### 42.11 Summary: Refresh early, filter the wrong keys and spread the expiries

- Stampede: one rebuild at a time, and refresh before expiry.
- Penetration: a Bloom filter of real keys, and short-lived negative caching.
- Avalanche: jittered lifetimes and gradual warming.

Further reading: Andrea Vattani, Flavio Chierichetti and Keegan Lowenstein, "Optimal Probabilistic Cache Stampede Prevention", PVLDB 8(8), 2015 (XFetch). Burton H. Bloom, "Space/Time Trade-offs in Hash Coding with Allowable Errors", Communications of the ACM 13(7), 1970.

## Chapter 43: Login for a mobile-banking app

*Needs: Chapter 5 (a limiter caps how often one caller may try) and Chapter 25 (a gateway checks a signed token). You will meet: salt, access token, refresh token, token rotation, one-time code. Time: about 1.5 hours to read, 1 hour for the lab.*

![Inside a bus a passenger who is about to get off stops and pulls out an empty pocket, looking worried. On the seat behind lies the lost phone, its screen dark. Another passenger looks the other way and has not noticed.](../figures/illustrations/out/43.svg)

**Opening picture.** The pocket is empty and the phone is on the seat. The owner’s bank must make sure that a thief gains little by finding it.

### 43.1 The problem: Make a stolen database, phone, token or guessed PIN worth as little as possible

A bank's app lets customers check balances, pay school fees and send money. They sign in with their phone number and a 4-digit personal identification number (PIN), on phones that are shared, lost and sometimes infected. The bank must make a stolen database, a stolen phone, a stolen token and a guessed PIN each worth as little as possible to a thief, without making the app tiresome to use.

The question: how should the bank store PINs, renew and end sessions, and decide when to ask for more proof?

### 43.2 Learning goals: Store PINs well, check tokens, rotate refresh tokens and test one-time codes

By the end of this chapter you will be able to:

- store PINs and passwords with a salted, slow hash, and say what that does and does not protect;
- explain why attempt limits matter more than hashing for short PINs;
- issue and check signed tokens, and reject forged ones;
- rotate refresh tokens with reuse detection, and say what it does not cover;
- implement time-based one-time codes and check them against the published test values.

### 43.3 Core ideas: Each layer limits what a thief gains from defeating another

*Storing PINs.* Never store the PIN. Store a hash made with a salt and a deliberately slow function (scrypt, bcrypt or Argon2). The slowness makes each guess expensive. But a 4-digit PIN has only 10,000 values: whoever holds the hashes can try them all. Short PINs are protected by the server: a small number of attempts before the account locks, refusing the most common PINs, and binding the account to the device.

**Salt.** A salt is random bytes, different for each customer, stored beside the hash and mixed into it. It stops one guess from testing every customer at once.

**Access token.** After sign-in the server issues an access token: a small document of claims (who, until when) with a signature made with a key only the server holds. Any server can check it without a database lookup. The server must choose the algorithm itself (never trust the token's "alg" field) and check expiry. Access tokens live minutes, so a stolen one is soon useless.

**Refresh token.** A longer-lived refresh token gets new access tokens.

**Token rotation.** With rotation, each refresh returns a new refresh token and retires the old one; if a retired token is ever presented again, two parties hold copies, and the bank revokes every token descended from it.

**One-time code.** For large transfers and new payees, ask for a code from an authenticator app: hash-based message authentication code (HMAC) of a shared secret and the current 30-second step, cut to 6 digits (time-based one-time password (TOTP), RFC 6238). Accept a step either side for clock drift, accept each code only once, and limit attempts.

**OAuth 2.** A standard for letting one app act for a customer at another service without holding the customer's password; it grants authority (what the app may do), not identity (RFC 6749).

**OpenID Connect.** A layer on top of OAuth 2 that adds an identity token proving who signed in (OpenID Connect Core 1.0). A school-fees app that lets a parent pay from a bank account uses OAuth 2 for the permission and OpenID Connect to learn who the parent is.

**PKCE.** On a mobile app the code that comes back from the sign-in page can be stolen by another app on the same phone, so the app uses Proof Key for Code Exchange (RFC 7636): it makes a random secret, sends only its hash when sign-in starts, and sends the secret itself when it swaps the code for a token, so a stolen code alone is useless.

*One sign-in, step by step.* A parent opens the school-fees app and chooses to pay from a bank account.

1. The app makes three random values and keeps them for this one sign-in: the PKCE secret; a *state*, which must come back unchanged; and a *nonce*, a value used once, which must appear inside the identity token. It opens the bank's sign-in page in the phone's browser and sends its own name, its return address, the state, the nonce and the hash of the secret. Someone who copies this message has a hash, not the secret.
2. The bank checks that the return address is exactly the one the app registered. The parent types the PIN on the bank's page, so the school-fees app never sees it. The bank stores the hash beside a new code that works once and lives a few minutes.
3. The browser returns to the app with the code and the state. If the state is not the one it kept, the app stops, because it did not start this sign-in. Someone who copies the code cannot use it without the secret.
4. The app sends the code and the secret straight to the bank. The bank hashes the secret, compares it with the stored hash, checks that the code was issued to this app for this return address and is fresh and unused, and marks it used. A copy of this message now holds a spent code.
5. The bank returns an access token, a refresh token and an identity token. The app checks that the identity token is signed by the bank, was made for this app, has not expired and carries the nonce. It keeps the refresh token in the phone's secure store. Someone who copies the access token can use it until it expires, in minutes; a copied refresh token works until its reuse is detected.

Every one of these exchanges runs over TLS (RFC 8446); the old name Secure Sockets Layer (SSL) is obsolete and its versions are retired.

Figure 43.1 sets four ways in beside the layer that limits each.

![A thief at the top has four separate ways in, and one layer limits each. A guessed PIN: PINs are stored as slow, salted hashes and lock after 3 tries, so three random tries succeed 0.03% of the time and the three commonest PINs 8.1%. A stolen access token: it is signed and lives 15 minutes, so it is soon useless. A stolen refresh token: it is replaced at every use, so if the customer keeps using the app the stolen copy works for 15 minutes, against 42,600 without rotation. A signed-in phone: a one-time code of 6 digits, new every 30 seconds, is asked for before a large transfer or a new payee.](../figures/part5/figure_43_1.svg)

**Figure 43.1.** Each layer limits what a thief gains from a guessed PIN, a stolen token or a signed-in phone. No layer stops everything, so each one is there to limit the harm when another fails. Source: section 43.3 and the lab in section 43.7.


*Takeaway.* Never store the PIN itself, slow-hash it and limit attempts, keep access tokens short, rotate refresh tokens so a replayed one reveals a thief, and add a one-time code for big transfers.

### 43.4 Worked example: Slow hashing turns seconds into weeks, but the attempt limit does the real work

What a stolen PIN database is worth for each way of storing it is set out in Table 43.1.

**Table 43.1.** Work to recover PINs from a stolen database by storage method

| Storage | Work to recover one customer's PIN | For 10,000 customers |
| --- | --- | --- |
| Plain SHA-256, no salt | one table of 10,000 hashes covers everyone | under a second |
| SHA-256 with salt | 10,000 hashes of about 1 µs | about 100 seconds |
| scrypt, N = 16,384, with salt | 10,000 hashes of about 35 ms | about 6 minutes each, 40 days in all |

Slow hashing turns seconds into weeks, which matters for passwords; for 4-digit PINs it only buys time, which is why the attempt limit, enforced by the server, is the real protection.

*Steps to check the table.*

1. With plain SHA-256 and no salt, one table of the 10,000 possible PINs matches every customer at once, so under a second.
2. With salt, each customer needs their own 10,000 guesses at about 1 µs: 10 ms each, about 100 seconds for 10,000 customers.
3. With scrypt, 10,000 guesses at 35 ms is about 350 seconds (6 minutes) per customer, and about 40 days for all 10,000.

*Try it with.* A setting of scrypt takes 70 ms a guess. How long does it take to try all 10,000 PINs against one customer, and why does the attempt limit still matter more?

### 43.5 Trade-offs: Hash cost, lock-outs, token lifetimes and stateless checks

- *Hash cost.* Slower hashes protect stolen data and cost the bank CPU at every sign-in. Choose a slower hash when a stolen database is the main risk; choose a cheaper one when sign-in volume is high and the attempt limit already blocks guessing. The lab's setting (N = 16,384, one pass) is below the minimum of the Open Worldwide Application Security Project (OWASP), which asks for five passes at that N; that costs about five times the 35 ms.
- *Lock-outs.* Few attempts stop guessing and let an attacker lock customers out on purpose; restore access through a second channel. Allow few attempts when guessing is the main risk; choose more attempts, with a second channel to restore access, when attackers could lock real customers out on purpose.
- *Token lifetimes.* Short access tokens limit a theft and cost refreshes; long refresh tokens are convenient and widen the window when rotation cannot help.
- *Stateless tokens.* Signed tokens need no lookup but cannot be revoked before they expire; keep them short, or keep a revocation list.

### 43.6 Common mistakes: Four ways a sign-in lets a thief keep access

- *Unsalted or fast hashes.* One table cracks everyone. Fix: a salt for each customer and a slow hash.
- *Trusting the token header's algorithm.* "alg: none" tokens have been accepted by real libraries. Fix: name the one allowed algorithm in the server's own code.
- *Refresh tokens that never rotate.* A copy works for a month. Fix: rotate at every refresh.
- *Thinking rotation ends every theft.* If the customer stops using the app, nobody reuses the token, and nothing is detected. Fix: give customers "sign out everywhere", and revoke tokens when a phone is reported lost.

### 43.7 The lab: Hash PINs, check tokens, follow a stolen refresh token and test one-time codes

*Goal.* Compare unsalted, salted fast and slow PIN hashes and attempt limits for 10,000 customers; sign and check access tokens, including forged ones; follow a stolen refresh token with and without rotation; and check one-time codes against RFC 6238.

*Setup.* Python 3.11 or later, standard library only (hashlib.scrypt, hmac). The full file is `labs/ch43_bank_login/login_lab.py` in the companion repository. The PINs are an assumed mix, not real ones: one customer in four picks from ten favourites. Hash timings in Part A vary by machine; everything else is deterministic.

Checking a token: the server fixes the algorithm, compares signatures in constant time, and checks expiry:

```python
def verify(token, key, now):
    """Returns the claims, or raises ValueError with the reason."""
    try:
        head, body, mac = token.split(".")
    except ValueError:
        raise ValueError("malformed")
    if json.loads(unb64(head)).get("alg") != "HS256":
        raise ValueError("algorithm not allowed")      # never trust the token to choose
    good = hmac.new(key, f"{head}.{body}".encode(), hashlib.sha256).digest()
    if not hmac.compare_digest(good, unb64(mac)):
        raise ValueError("bad signature")
    claims = json.loads(unb64(body))
    if now >= claims["exp"]:
        raise ValueError("expired")
    return claims
```

A one-time code is an HMAC of the time step, cut to digits:

```python
def hotp(secret, counter, digits=6):
    mac = hmac.new(secret, struct.pack(">Q", counter), hashlib.sha1).digest()
    offset = mac[-1] & 0x0F
    code = (int.from_bytes(mac[offset:offset + 4], "big") & 0x7FFFFFFF) % 10 ** digits
    return f"{code:0{digits}d}"


def totp(secret, unix_time, step=30, digits=6):
    return hotp(secret, int(unix_time // step), digits)
```

*Steps.*

1. Run `python -m labs.ch43_bank_login.login_lab`.
2. In Part A, compare the shared hashes and the guessing times; try a cheaper scrypt: `--scrypt-n 1024`.
3. Compare the online attack with 3 attempts.
4. In Part B, see which tokens are accepted and why the others are rejected.
5. In Part C, compare how long the thief keeps access with and without rotation.
6. In Part D, check the test values; then accept no clock drift: `--window 0`.

*Results to expect.* Table 43.2 gives the results (from the lab, default seeds).

**Table 43.2.** Lab results: hashing, tokens, rotation and one-time codes

| Run | Result |
| --- | --- |
| Part A, unsalted | 280 customers share the most common hash ('0000') |
| Part A, guessing (times vary) | SHA-256 about 1 µs a guess; scrypt N = 16,384 about 35 ms, about 6 min per customer, about 40 days for all |
| Part A, online, 3 attempts | 0.03% by random guessing; 8.1% trying the three most common PINs |
| Part B | issued token accepted; changed payload, "alg: none" and expired tokens rejected |
| Part C | no rotation: 42,600 minutes; rotation with reuse detection: 15 minutes |
| Part D | 6 of 6 RFC 6238 values; drift 20 s and 45 s accepted, 100 s rejected |
| `--window 0` | only the 20 s drift accepted |


*When your result differs.* Guess times in Part A depend on the machine, so only their order of size must match Table 43.2; the counts of shared hashes, rejected tokens and token minutes are fixed and must match exactly. If Part D differs, check `--window` against its default.

*Limits of the lab.* The 8.1% depends on the assumed mix of PINs. Part C counts only how long the stolen refresh token works; an access token obtained just before the family is revoked still works until it expires, up to 15 minutes more. Tokens and codes are built from the standard library and checked in one process. The lab has no secure phone storage, no SIM-swap check, no real short message (SMS) or authenticator app, and the attacker is a script, not a person.

*Check your work.*

- [ ] My counts match the table, and my times are of the same order.
- [ ] I can say why a salt helps even though it is stored next to the hash.
- [ ] I can explain each rejected token.
- [ ] I can say when rotation does not detect a stolen token.

### 43.8 Exercises: Recall the pieces, cost a theft, extend the lab

The answers are under Chapter 43 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. How should PINs be stored, and what protects a 4-digit PIN when the hashes are stolen?
2. What does a signed access token contain, and what must the server check?
3. How does refresh-token rotation detect theft?

*Apply*

4. A thief holds the stored PIN hashes of 5,000 customers. How long does it take to recover every PIN on one machine if the hashes are plain SHA-256 with no salt (about 1 µs a guess), salted SHA-256 (the same speed), and salted scrypt (about 35 ms a guess)?

*Extend the lab*

5. With 3, 5 and 10 attempts before lock-out, what share of accounts do the most common PINs open? And if the 20 most common PINs are refused at sign-up?
6. How long does the thief keep access if the customer refreshes every 5, 15 or 60 minutes, or stops using the app?
7. What is the chance of guessing a 6-digit code in a day with 5 or 100 guesses per 30 seconds, if three codes are accepted?

*Diagnose*

8. A team hashes 4-digit PINs with slow salted scrypt and drops the attempt limit, saying a thief can no longer get in. Find the error.

*Interview question*

9. "Design sign-in for a mobile-banking app used on shared and often-lost phones. How do you limit what a thief gains from a stolen database, phone, token or guessed PIN?"

*Write your own*

10. Take a PIN or code that protects something you use, such as a phone, a door or a school portal. Count the possible codes, the chance that a thief guesses one within the attempt limit, and the time to try them all at 35 ms each. Recommend one change.

### 43.9 Design record: A decision record for the banking sign-in

Table 43.3 records how much a thief gains at each layer, so that a later change to one layer can be judged against the rest. The attempts row matters most: ten tries instead of three would open 25.3% of accounts instead of 8.1%. The columns follow the decision record in Appendix A.

**Table 43.3.** Decision record for the banking sign-in

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| PIN storage | Salted scrypt (N = 16,384 in the lab; at least the OWASP minimum in service) | About 35 ms a guess, so about 40 days to recover 10,000 PINs; unsalted, 280 customers shared one hash (from the lab; times vary by machine) | Guess hardware gets much faster, or sign-in CPU cost becomes a limit |
| Attempts | Three, then a cooling-off lock | Random guessing opens 0.03% of accounts; the three most common PINs open 8.1% with 3 attempts, 13.3% with 5 and 25.3% with 10 (from the lab and `solutions/ch43_bank_login/extensions.py`) | Lock-outs are used against customers on purpose |
| Weak PINs | Refuse the 20 most common | The same attacks open 0.2%, 0.3% and 0.5% (from the extensions) | Customers cannot remember a PIN that is not common |
| Access token | Signed, minutes of life, algorithm fixed by the server | A changed payload, "alg: none" and an expired token were all rejected (from the lab) | A token must be revoked before it expires |
| Refresh token | Rotating, with reuse detection | A stolen copy worked for 42,600 minutes without rotation and 15 with it, when the customer kept using the app (from the lab) | Customers use the app rarely, so reuse is rarely seen |
| Large transfers | One-time code, one step either side | All 6 RFC 6238 test values matched; with three codes accepted, 5 guesses every 30 seconds for a day hit 4.2% and 100 hit 57.9% (from the lab and the extensions) | Attempts for each account cannot be limited |

For your own sign-in, put in your own attempt limit, token lifetimes and usual time between refreshes. Then add the row this table lacks: what happens in the first hour after a customer reports a lost phone, and who does it.

### 43.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Bind the app to the phone with a key kept in the phone's secure store, and tie both tokens to it. Check the registered number against SIM-swap records before trusting an SMS. Log every sign-in, alert on new devices, and let customers sign out other devices. Keep the signing keys in a hardware module or a managed key store, and rotate them on a schedule. Rate-limit sign-in by account and by address, since an attacker spreads guesses across both.

*Review checklist.*

- Are PINs and passwords stored as salted, slow hashes?
- Is there a server-side attempt limit, with a way back in through a second channel?
- Are the most common PINs refused?
- Does the server fix the token algorithm and check expiry?
- Do refresh tokens rotate, with reuse detection?
- Can a customer sign out everywhere?
- Are one-time codes limited in attempts and in window?
- Is the app bound to the device?

*Failure stories.* In 2015 Tim McLean reported that several widely used libraries for signed tokens accepted a token whose header said "alg: none", so a forger could write any claims without a key. Source: Tim McLean, "Critical vulnerabilities in JSON Web Token libraries", 2015, details checked in December 2026; no numbers are taken from it.


### 43.11 Summary: Slow-hash the PIN, limit attempts, keep tokens short and rotate refresh tokens

- Salt and slow-hash every PIN and password; protect short PINs with attempt limits and device binding.
- Short, signed access tokens; the server fixes the algorithm and checks expiry.
- Rotate refresh tokens with reuse detection, and let customers revoke every session.
- One-time codes for risky actions, with a narrow window and attempt limits.

Further reading: RFC 6238, *TOTP: Time-Based One-Time Password Algorithm*, 2011. RFC 7519, *JSON Web Token (JWT)*, 2015. RFC 9700, *Best Current Practice for OAuth 2.0 Security*, 2025. OWASP, *Password Storage Cheat Sheet* (cheatsheetseries.owasp.org).

## Chapter 44: Tricky patterns in a mobile-money agent network

*Needs: Chapter 11 (a failure can be retried or routed around), Chapter 26 (a queue holds messages until a worker takes them) and Chapter 27 (events tell other services that something happened). You will meet: outbox, fencing token, back-pressure, hedged request. Time: about 2 hours to read, 1 hour for the lab.*

![A mobile-money agent stands in a small wooden kiosk and counts banknotes while a customer waits at the counter. Two identical printed slips hang over the counter edge. One is torn off and the other is still coming out of the printer.](../figures/illustrations/out/44.svg)

**Opening picture.** One payment, two identical slips. The agent is busy counting, so nobody has yet seen that the message went out twice.

### 44.1 The problem: Four quiet failures can lose, repeat, stall or slow a money transaction

Thousands of agents in shops take cash in and pay cash out for customers' mobile wallets. Each transaction is recorded in the ledger and announced to other systems: short message (SMS) receipts, agents' commissions, fraud checks. A settlement worker squares agents' accounts every half-minute. Notifications queue for an SMS gateway; balance lookups go to replicas.

Four things can go wrong in such a network without an error message: a crash between two writes, a worker that does not know it has lost its job, a queue that grows without limit, and the rare request that is tens of times slower than the rest. The question: how do we survive a crash between two writes, a lost lease, a growing queue and a slow request?

### 44.2 Learning goals: Fix a lost message, a stale worker, a growing queue and a slow tail

By the end of this chapter you will be able to:

- explain the dual-write problem and solve it with a transactional outbox;
- explain why leases are not enough and add fencing tokens;
- bound a queue and push back on producers;
- cut tail latency with hedged requests, and choose when to hedge;
- say which patterns need idempotent consumers.

### 44.3 Core ideas: Each pattern turns a silent failure into a bounded, visible one

**Outbox.** Saving a transaction and then publishing a message are two writes to two systems; a crash between them loses the message. Write the message into an outbox table in the same database transaction as the ledger row. A relay reads the outbox and publishes, marking rows as sent. The relay can crash after publishing and before marking, so messages arrive at least once: consumers must ignore repeats.

**Fencing token.** A lease says "you may settle until 10:02:00". A worker can check its lease, pause (a long garbage collection, a slow disk), and resume after the lease has passed to someone else, still believing it holds it. Each lease grant carries a number that only goes up; the store remembers the highest number it has seen and refuses writes with a lower one.

**Back-pressure.** If work arrives faster than it is done, an unbounded queue grows without limit, and so does the wait. A bounded queue refuses work when full, telling the producer to slow down or retry later. Waits stay bounded, and the overload becomes visible where it can be handled.

**Hedged request.** Most balance lookups take 10 ms; a few stall for hundreds of milliseconds. Sending the same read to a second replica if the first has not answered after about the 95th-percentile time, and taking the first reply, cuts the slow tail for a few percent more load. Only for reads, or requests that are safe to do twice.

Figure 44.1 puts each failure beside its pattern, with the lab's count before and after.

![Four rows, each with a failure on the left and its pattern on the right. Lost message: a service saves in the ledger and crashes before it publishes to the message bus, so the message is lost; 109 were never announced. An outbox row saved with the ledger row, and a relay that sends it, lose 0 and announce 107 twice. Stale worker: worker A wakes after its lease has passed to B and both write, so 1 period is settled twice. With fencing tokens the ledger has seen 2 and refuses A's 1, so 0 are. Overload: an unbounded queue fills and the longest wait is 13 seconds. A bounded queue refuses 12,000 for a later retry and the longest wait is 1 second. Slow reply: one lookup waits for a stalled replica and p99 is 509.2 ms. A hedged request asks a second replica after 30 ms and p99 is 39.2 ms, for 2.1% extra requests.](../figures/part5/figure_44_1.svg)

**Figure 44.1.** Each of four failures (lost message, stale worker, overload, slow reply) has its own pattern. The counts are from the lab. Source: section 44.3 and the lab in section 44.7.


*Takeaway.* Write the message with the data, let the store refuse stale lease holders, bound every queue, and hedge only reads that are safe to do twice.

### 44.4 Worked example: Hedging cuts the chance of a stall from 2% to 0.04%

If 2% of lookups stall and the rest take about 10 ms, the chance that a hedged request is slow is the chance that both copies stall, as Table 44.1 shows.

**Table 44.1.** Hedged requests against a stalled lookup

| Requests | Chance of a stall | p99 | Extra requests |
| --- | --- | --- | --- |
| One | 2% | a stalled request: hundreds of ms | none |
| Hedged after 30 ms | 2% × 2% = 0.04% | about 30 ms + a normal reply ≈ 40 ms | about 2%: those that pass 30 ms |

The lab measures p99 falling from 509 ms to 39 ms for 2.1% more requests.

*Steps to check the table.*

1. If 2% of lookups stall, one request has a 2% chance of being slow.
2. A hedged request is slow only if both copies stall: 2% × 2% = 0.04%.
3. Only the 2% that pass 30 ms send a second request, so the extra load is about 2%.

*Try it with.* 3% of lookups stall and the hedge is sent after 30 ms. What is the chance that both copies stall, and about how much extra load does hedging add?

### 44.5 Trade-offs: Each pattern trades a rare loss for a duplicate, a wait, a refusal or extra load

- *At least once.* The outbox never loses a message and sometimes sends one twice; consumers must deduplicate. Choose the outbox when losing an announcement costs more than sending one twice and consumers can deduplicate; choose at most once only when a repeat is harmful and a loss is not.
- *Lease length.* Longer leases survive longer pauses and delay takeover after a real crash; fencing makes the length a question of speed, not safety.
- *Refusing work.* Back-pressure moves the problem to the producer, which must be able to wait or retry. Choose a bound when a long queue is worse than a refused request; choose an unbounded queue only for work that can wait.
- *Hedging.* Too early adds load (38.1% more requests at 10 ms in the lab's extension); never hedge writes that are not idempotent.

### 44.6 Common mistakes: Four ways the patterns are applied wrongly

- *Publishing from inside the database transaction.* The message goes out, then the transaction rolls back, and customers hear of a cash-in that does not exist. Fix: write an outbox row in the transaction and let the relay publish it.
- *Trusting a lease check made before a pause.* The lease may have passed on by the time the write lands. Fix: a fencing token, checked by the store at the write.
- *Unbounded queues as a buffer for overload.* They turn overload into delay and, in the end, exhausted memory. Fix: set a bound from the longest wait you accept; at 1,000 messages a second, a bound of 1,000 means a wait of 1 second.
- *Hedging everything at the median.* Half of all requests are sent twice, and the extra load can make the stalls worse. Fix: hedge after the 95th percentile.

### 44.7 The lab: Crash a ledger, pause a worker, flood a queue and hedge a lookup

*Goal.* Record 10,000 cash-ins with and without an outbox while the process crashes; let a paused settlement worker lose its lease, with and without fencing; queue notifications faster than they are sent, with and without a bound; and hedge balance lookups.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch44_agent_patterns/patterns_lab.py` in the companion repository. Each part is a small simulation with a fixed seed.

The outbox and its relay:

```python
        if outbox:
            # one database transaction: the ledger row and the outbox row together
            if rng.random() < crash:
                continue                          # crashed before commit: neither exists; the agent retries
            ledger.add(tx)
            outbox_rows.append(tx)
```

```python
    if outbox:
        # a relay reads the outbox and publishes; it may crash after publishing
        # and before marking the row sent, so it publishes that row again
        sent = 0
        while sent < len(outbox_rows):
            published.append(outbox_rows[sent])
            if rng.random() < crash:
                continue                          # crashed before marking: the row is sent again
            sent += 1
```

*Steps.*

1. Run `python -m labs.ch44_agent_patterns.patterns_lab`.
2. In Part A, compare the cash-ins never announced and announced twice; then crash more often: `--crash 0.05`.
3. In Part B, compare the periods settled by both workers, with and without fencing.
4. In Part C, compare the queue and the longest wait with and without a bound; try `--bound 5000`.
5. In Part D, compare the latency percentiles and the extra load; try hedging earlier: `--hedge-ms 15`.

*Results to expect.* Table 44.2 gives the results (from the lab, default seeds).

**Table 44.2.** Lab results: outbox, fencing, bounded queues and hedging

| Run | Result |
| --- | --- |
| Part A | write then publish: 109 never announced; outbox: 0 never announced, 107 twice |
| `--crash 0.05` | 448 never announced; outbox 0, 471 twice |
| Part B | lease only: 8 batches, 1 period settled twice; fencing: 7 batches, 0 |
| Part C | unbounded: 12,000 queued, longest wait 13 s; bounded at 1,000: 12,000 refused, wait at most 1 s |
| `--bound 5000` | 4,000 queued, 8,000 refused, wait at most 5 s |
| Part D | one request: p99 509.2 ms, p99.9 770.4 ms; hedge after 30 ms: 39.2 and 46.0 ms, 2.1% extra |
| `--hedge-ms 15` | p99 24.1 ms, 6.6% extra |


*When your result differs.* The seed is fixed, so the counts in Table 44.2 must match exactly. If they differ, check `--crash`, `--bound` and `--hedge-ms` against their defaults for the main run; the latencies in Part D are generated, not measured on your machine.

*Limits of the lab.* Crashes, pauses and stalls are drawn at random in one process, and latencies are made up from a stated model. There is no real ledger, queue broker or clock skew, so the lab shows the pattern, not production numbers.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can say where the 107 duplicates come from.
- [ ] I can trace worker A's late write and why the store refuses it.
- [ ] I can predict the hedged p99 from the stall rate.

### 44.8 Exercises: Recall the patterns, count lost receipts, extend the lab

The answers are under Chapter 44 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What is the dual-write problem, and how does an outbox solve it?
2. Why is a lease not enough, and what does a fencing token add?
3. What do back-pressure and hedging each do to latency?

*Apply*

4. An agent's till posts 20,000 cash-ins a day, and the process crashes between the ledger write and the publish once in every 500. How many receipts are never sent with write-then-publish? With an outbox whose relay crashes after publishing once in every 500 messages, how many are never sent, and about how many are sent twice?

*Extend the lab*

5. Add a consumer that keeps the ids it has handled. How many receipts are sent twice at crash rates of 1% and 5%, with and without it?
6. Make worker A's pause 10, 25, 40 and 60 seconds. When is a period settled twice?
7. Hedge after 10, 20, 30, 50 and 100 ms. Compare p99 and extra load.
8. Bound the notification queue at 1,000 and at 5,000. How many messages push back on the producers, and what is the longest wait?

*Diagnose*

9. A team gives each settlement run a 30-second lease and says two workers can now never settle the same period. Find the error.

*Interview question*

10. "Design the transaction pipeline for a mobile-money agent network so that no transaction is lost or applied twice, settlement never runs twice, and overload is handled gracefully."

*Write your own*

11. Describe a two-step job at work that can be interrupted between the steps, such as recording a sale and sending the receipt. With your own volume and interruption rate, count the receipts lost without an outbox and repeated with one. Say how a repeat is recognised.

### 44.9 Design record: A failure-mode table for the agent network

Table 44.3 is a failure-mode table: one row for each thing that breaks, not one for each choice. Read the third column for what the pattern still leaves behind, such as the 107 announcements the outbox sends twice; someone has to handle those. Appendix A has a blank one.

**Table 44.3.** Failure-mode table for the agent network

| Failure | Pattern | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Crash between the ledger write and the publish | Transactional outbox | Write-then-publish left 109 cash-ins never announced; the outbox left 0 and sent 107 twice, so consumers must deduplicate (from the lab, default seed) | A consumer cannot ignore a repeated transaction id |
| A paused settlement worker still believes it holds its lease | Lease with a fencing token | The lease alone settled one period twice; fencing settled none twice and wrote 7 batches instead of 8; pauses of 10 s and 25 s were harmless (from the lab and `solutions/ch44_agent_patterns/extensions.py`) | The store cannot compare tokens at the write |
| Notifications arrive faster than the gateway sends | Bounded queue with back-pressure | Unbounded: 12,000 queued and a 13 s wait; bounded at 1,000: 12,000 refused and a wait of at most 1 s (from the lab) | Producers cannot wait or retry |
| A few lookups stall for hundreds of milliseconds | Hedge reads after about the 95th percentile | p99 fell from 509.2 ms to 39.2 ms for 2.1% extra requests; hedging at 10 ms cost 38.1% extra (from the lab and the extensions) | The stall rate changes, or a request is not safe to repeat |

To write one for your own system, follow one transaction from start to finish and stop it after each write in turn. Each stop that leaves two systems disagreeing is a row. Put your own crash rate and daily volume into the third column.

### 44.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Run the relay as its own small service: poll the outbox in order, publish, mark rows sent, and archive old rows so the table stays small. Alert on the age of the oldest unsent row. Consumers keep a table of handled transaction ids and expire it after longer than any message can be delayed. Use a store whose writes can check a version number, such as a lock service's counter, to make fencing real. Give each queue a depth limit and show producers a clear "busy, retry later" reply. Cap hedged requests as a share of traffic per client, and hedge only reads.

*Review checklist.*

- Is every message about a change written in the same transaction as the change?
- Does every consumer ignore a transaction id it has already handled?
- Does the store, not the worker, refuse a write with an old fencing token?
- Is every queue bounded, with a reply that tells producers to wait?
- Do producers retry with delay and a limit?
- Are hedged requests limited to reads that are safe to repeat?
- Is the oldest outbox row's age on a dashboard with an alert?

*Failure stories.* In 2016 Martin Kleppmann analysed a lease-based lock. In his example a client pauses for a long garbage collection, then writes to storage after its lease has passed to another client; his fix is the fencing token. His account is an analysis of a design, not an incident report. Source: Martin Kleppmann, "How to do distributed locking", 2016, details checked in December 2026; no numbers are taken from it. Jeffrey Dean and Luiz André Barroso described hedged requests as a way to cut tail latency in large services. Source: "The Tail at Scale", Communications of the ACM 56(2), 2013, details checked in December 2026; no numbers are taken from it.


*Last checked.* December 2026. The details of the cited articles were checked, but they were not read again in full; check them before quoting a figure or a date.

### 44.11 Summary: Write the message with the data, let the store judge leases, bound queues and hedge reads

- Outbox: one transaction for the data and the message; consumers deduplicate.
- Fencing tokens: the store, not the worker, decides whose lease is current.
- Back-pressure: bound queues and push back.
- Hedging: a second read after the 95th percentile; reads only.

Further reading: Chris Richardson, *Microservices Patterns*, Manning, 2018, on the transactional outbox. Martin Kleppmann, "How to do distributed locking", 2016 (fencing tokens). Jeffrey Dean and Luiz André Barroso, "The Tail at Scale", Communications of the ACM 56(2), 2013 (hedged requests).

## Chapter 45: Consistent hashing for prepaid-electricity token servers

*Needs: Chapter 15 (a hash ring places keys on servers), Chapter 21 (sharding splits data across machines by a key) and Chapter 41 (replicas sit on a hash ring). You will meet: consistent-hash ring, bounded loads. Time: about 1.5 hours to read, 1 hour for the lab.*

![At night a man types into the keypad of an electricity meter on the wall of a house. The token is on the phone in his other hand. A girl beside him holds a torch, and its beam lights the meter.](../figures/illustrations/out/45.svg)

**Opening picture.** The token on the phone works in this meter only. The purchase had to reach the one server that knows it.

### 45.1 The problem: Adding or losing a token server must move as few meters as possible

Customers top up prepaid electricity meters by mobile money and receive a 20-digit token to type into the meter. Each meter's state (credit, tariff band, the last token number issued) lives on one of eight token servers; each purchase must go to the server that holds its meter. The utility will add servers as customers grow, and servers will fail. In both cases as few meters as possible should change server, because each move means copying state and risking a duplicate token. The question: how do we add or lose a server and move as few meters as possible?

### 45.2 Learning goals: Place keys on a ring, even the load and bound the busiest server

By the end of this chapter you will be able to:

- show why hash mod N moves most keys when N changes;
- place keys and servers on a consistent-hash ring;
- even out load with virtual nodes, and weight servers by capacity;
- bound any server's load and say what that costs;
- explain what happens to a failed server's keys.

### 45.3 Core ideas: A ring moves one arc where mod N moves almost everything

*Mod N.* Taking a key's hash modulo the number of servers spreads keys evenly. When N changes from 8 to 9, though, a key keeps its server only if its hash gives the same remainder for both: about one key in nine. Nearly everything moves.

**Consistent-hash ring.** Hash servers and keys onto the same circle; a key belongs to the first server clockwise from it. A new server takes over only the arc between itself and the server before it; a removed server's arc passes to the next one. Only about 1/N of the keys move (Chapter 41 used the same ring for replicas).

*Virtual nodes.* With one point per server, arcs differ wildly in length, and one server can own twice its share. Placing each server at many points gives each many small arcs, which average out. A failed server's arcs are then scattered, so its keys spread over all the survivors instead of landing on one neighbour. A server twice as big gets twice as many points.

**Bounded loads.** Even a good ring can leave one server busy, from uneven arcs or busy keys. With bounded loads, no server takes more than c times the average; a key whose owner is full goes clockwise to the next server with room. A small c evens the load and moves more requests off their home server.

Figure 45.1 adds a ninth server under both schemes.

![Left: a table of the lab's first seven meters with the server that hash mod 8 and then hash mod 9 gives each: 04230000000, s7 then s2; 04230000001, s2 then s8; 04230000002, s3 then s5; 04230000003, s1 then s2; 04230000004, s0 then s5; 04230000005, s7 then s6; 04230000006, s1 then s4. None of the seven keeps its server; in the lab 88.9% of meters move. Right: a ring of eight servers, s0 to s7. A ninth, s8, joins between s1 and s2 and takes only the arc between s1 and itself; in the lab, with 100 virtual nodes for each server, 10.3% of meters move.](../figures/part5/figure_45_1.svg)

**Figure 45.1.** Mod N moves almost every meter when a server joins; a ring, drawn here with one point for each server, moves only one arc. Source: sections 45.3 and 45.4.


*Takeaway.* Use a ring so a change moves about 1/N of the keys, add virtual nodes to even the load, and bound loads when one server still runs hot.

### 45.4 Worked example: A ring moves about a tenth of the meters where mod N moves nearly nine tenths

With 100,000 meters on 8 servers, adding a ninth moves the meters shown in Table 45.1.

**Table 45.1.** Meters that move when a ninth server joins

| Scheme | Meters that move | Why |
| --- | --- | --- |
| Hash mod N | about 8/9 ≈ 88.9% | a key stays only if hash mod 8 = hash mod 9 |
| Ring, ideal | 1/9 ≈ 11.1% | the new server's fair share, taken from the others |
| Ring, 100 virtual nodes | 10.3% (measured) | close to the ideal; the new server's arcs are a little short |

At 2 KB of state per meter, mod N copies 178 MB; the ring copies about 21 MB.

*Steps to check the table.*

1. With hash mod N, a key stays put only if hash mod 8 equals hash mod 9, which holds for 1 key in 9, so 8/9 ≈ 88.9% move.
2. An ideal ring moves only the new server's fair share, 1/9 ≈ 11.1%; the lab measures 10.3% with 100 virtual nodes.
3. At 2 KB a meter, 88.9% of 100,000 meters is 178 MB; 10.3% is about 21 MB.

*Try it with.* There are 50,000 meters on 4 servers and a fifth joins, with 2 KB of state per meter. How many meters, and how many megabytes, move under hash mod N and under an ideal ring?

### 45.5 Trade-offs: Evenness, bounded loads and ring changes each have a price

- *Points against evenness.* More virtual nodes even the load and make the ring larger for every client to hold and update. Choose more virtual nodes when load must be even; choose fewer when every client must hold and update the ring cheaply.
- *Bounded loads.* Even load, but some requests go to a server that does not hold the meter's state and must fetch it. Choose a bound when one hot server could stop sales; choose the plain ring when a meter's state is costly to fetch from another server.
- *Ring changes.* Clients must agree on the ring; push changes from one place, versioned.
- *Other schemes.* Rendezvous (highest random weight) hashing and jump consistent hashing need no ring to store. Rendezvous hashing scores every server for each key; jump hashing can add or remove only the last server in the list.

### 45.6 Common mistakes: Four ways a ring still moves the wrong data

- *Hash mod N for state that is expensive to move.* The fix is a ring, so that growth moves about 1/N of the state.
- *One point per server.* Uneven, and a failure can nearly double one neighbour's load: in the lab's ring, when s4 fails, s6 goes from 16,646 meters to 31,108. Fix: 100 or more points per server.
- *Forgetting capacity.* Equal shares for unequal servers overload the small ones. Fix: give each server points in proportion to its capacity.
- *Moving keys before their state is copied.* A new server answers before it has the meter's last token number, and can issue that number again. Fix: copy the state first, then publish the new ring.

### 45.7 The lab: Add a server, even the load, weight two servers and bound the busiest

*Goal.* Add a ninth server under mod N and under a ring; measure evenness with 1 to 1,000 virtual nodes; weight two servers double; and cap the busiest server with bounded loads.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch45_token_hashing/hashing_lab.py` in the companion repository. Meter numbers are hashed with MD5 (Message-Digest algorithm 5); purchases are random with a fixed seed.

The ring and the lookup:

```python
class Ring:
    def __init__(self, weights, vnodes=100):
        """weights: server name -> relative capacity; a server gets vnodes x weight points."""
        self.points = sorted((h(f"{s}#{i}"), s)
                             for s, w in weights.items() for i in range(int(vnodes * w)))
        self.hashes = [p for p, _ in self.points]

    def owner(self, key):
        i = bisect.bisect(self.hashes, h(key)) % len(self.points)
        return self.points[i][1]
```

*Steps.*

1. Run `python -m labs.ch45_token_hashing.hashing_lab`.
2. In Part A, compare the meters that move; try fewer virtual nodes: `--vnodes 10`.
3. In Part B, compare the busiest server's share as virtual nodes increase.
4. In Part C, check that the double-capacity servers get about twice as many meters.
5. In Part D, compare the busiest server with and without bounded loads; try a tighter bound: `--bound 1.1`.

*Results to expect.* Table 45.2 gives the results (from the lab, default seeds).

**Table 45.2.** Lab results: adding, evening out, weighting and bounding

| Run | Result |
| --- | --- |
| Part A | mod N: 88.9% move; ring with 100 virtual nodes: 10.3% |
| `--vnodes 10` | ring: 13.0% move |
| Part B | busiest server 2.15, 1.47, 1.09, 1.04 × its share with 1, 10, 100, 1,000 virtual nodes |
| Part C | s0 18,146 and s1 20,121 meters; others 9,181 to 10,892; worst 1.09 × weighted share |
| Part D | owner only: busiest 1.46 × average; bounded at 1.25: 1.25 ×, 2.6% of requests elsewhere |
| `--bound 1.1` | 1.10 ×, 5.3% elsewhere |


*When your result differs.* The seed is fixed, so the shares and percentages in Table 45.2 must match exactly. If they differ, check `--vnodes` and `--bound` against their defaults for the main run; fewer virtual nodes make the move share and the busiest server worse.

*Limits of the lab.* Servers are entries in a table and a meter is a number. There is no real state to copy, no server that fails mid-move and no clients holding an old ring, which is where ring changes go wrong in practice.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can work out why mod N moves about 8/9 of keys.
- [ ] I can explain why more virtual nodes even out the load.
- [ ] I can say what a request sent to a non-owner costs.

### 45.8 Exercises: Recall the ring, count moved meters, extend the lab

The answers are under Chapter 45 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. Why does mod N move most keys when N changes, and how does a ring avoid it?
2. What do virtual nodes do for evenness and for failures?
3. What is consistent hashing with bounded loads?

*Apply*

4. A utility has 12 token servers and 60,000 meters, and adds a 13th. How many meters move under hash mod N, and how many in an ideal ring?

*Extend the lab*

5. Remove server s3 from a ring with 1 and with 100 virtual nodes. How many servers receive its meters, and how loaded is the busiest afterwards? Then remove s4 instead, and explain the difference.
6. Compare 10, 50, 100, 200 and 500 virtual nodes: points on the ring and the busiest server's share.
7. On the small ring, try bounds c of 1.05, 1.1, 1.25, 1.5 and 2. How busy is the busiest server, and how many requests go elsewhere?

*Diagnose*

8. A team gives every token server 500 virtual nodes and says every server now carries exactly the same load. Find the error.

*Interview question*

9. "Design how prepaid-meter records are spread over token servers so that servers can be added and can fail without reissuing or losing tokens."

*Write your own*

10. Suppose files or customers in an office are divided among clerks by number, and one more clerk joins. Count how many change hands if the rule is number modulo clerks, and how many if only a fair share moves. Name one busy file that neither rule can spread.

### 45.9 Design record: A decision record for the token-server ring

The decision that is hardest to change later is the first row of Table 45.3, because every client and every stored meter depends on the placement rule. The lab settles it with one comparison: a ninth server moves 10.3% of the meters on a ring and 88.9% under mod N. The other rows tune the ring and can change on any day. Appendix A has the empty form.

**Table 45.3.** Decision record for the token-server ring

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Placement | A consistent-hash ring, not hash mod N | Adding a ninth server moved 10.3% of the meters with a ring and 88.9% with mod N (from the lab, default seed) | Servers rarely change and the state is cheap to move |
| Virtual nodes | 100 for each unit of capacity | The busiest server held 1.09 times its share, against 2.15 with one point; the ring holds 800 points for 8 servers (from the lab) | Clients cannot hold or update a ring that size |
| Capacity | Weight by points | Two double-capacity servers held 18,146 and 20,121 meters against 9,181 to 10,892 for the others, at most 1.09 times the weighted share (from the lab) | Capacities change often |
| A failed server | Spread its meters over the survivors | When s4 failed, the busiest survivor held 1.09 times its share with 100 virtual nodes and 2.18 times with one point (from `solutions/ch45_token_hashing/extensions.py`) | Failures arrive together, for example a whole rack |
| Busy meters | Bounded loads at c = 1.25 | The busiest server held 1.25 times the average and 2.6% of requests went elsewhere; at c = 1.1, 5.3% (from the lab) | Fetching a meter's state from another server costs more than the imbalance |

For your own data, replace 2 KB a meter with the size of your own records and work out how long the copy takes at your network's speed. If you can copy everything in a quiet hour and you add a server once in several years, mod N may be enough; write that down as the reason.

### 45.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Version the ring and publish each change from one place, so that every client routes with the same ring. Copy a meter's state to its new owner before the ring change takes effect, and keep the old owner answering until the copy is checked. Place each meter's replicas on the next distinct servers, in different racks where you can. A ring does not fix a single very busy meter, so keep that meter's token numbers serialised on its owner. Rendezvous and jump hashing are alternatives when the server list is small and changes slowly.

*Review checklist.*

- Is the ring built from a version that every client can read?
- Is a server's state copied before it takes traffic?
- Does each server hold enough virtual nodes for the evenness you need?
- Are weights set from real capacity?
- Do replicas sit on distinct servers and racks?
- Is there a bound or a cache for hot meters?
- Are token numbers for one meter issued by one server at a time?

*Failure stories.* With one point for each server on the ring, the lab's busiest server held 2.15 times its share. When s4 failed, all 14,462 of its meters went to one neighbour, which then held 2.18 times its share (from the lab and the extensions, default seed). Source: the lab, not an outside incident.


*Last checked.* December 2026. The cited papers' details were checked, but the papers were not read again; check the proofs and bounds in the originals before relying on a figure.

### 45.11 Summary: A ring moves about 1/N of the keys, virtual nodes even the load and bounds clip the rest

- Mod N moves almost every key; a ring moves about 1/N.
- Virtual nodes even the load and spread a failed server's keys; weights are more points.
- Bounded loads cap the busiest server at the cost of some requests leaving home.

Further reading: David Karger et al., "Consistent Hashing and Random Trees", STOC, 1997. Vahab Mirrokni, Mikkel Thorup and Morteza Zadimoghaddam, "Consistent Hashing with Bounded Loads", SODA, 2018.

## Chapter 46: A receipt-number generator for tax e-receipts

*Needs: Chapter 4 (a transaction makes a read and a write one step) and Chapter 37 (an atomic increment stops two callers taking one number). You will meet: time-based ID, machine number, clock step. Time: about 1.5 hours to read, 1 hour for the lab.*

![A shopkeeper sits at a table on her shop veranda and writes receipts by hand. The till beside her shows a crossed-out signal. Across the street three more shopkeepers sit outside their shops and write receipts of their own.](../figures/illustrations/out/46.svg)

**Opening picture.** With no network, each shop writes its own receipts by hand. Nobody can ask the others which numbers they have used.

### 46.1 The problem: Every receipt needs a unique number, even on a till that is offline for hours

Registered businesses issue electronic receipts that the tax authority can verify. Every receipt needs a number that no other receipt anywhere has, issued by thousands of tills at once, including tills that are offline for hours. Asking a central server for each number would make every sale wait on the network and stop sales when the network is down.

The design makes numbers locally, on each till, from parts that guarantee uniqueness: when, where, and which one in that moment. The question: how can thousands of tills, some offline, issue numbers that never repeat?

### 46.2 Learning goals: Pack an ID, lock the generator, survive a clock step and know its limits

By the end of this chapter you will be able to:

- pack time, machine and sequence into a 64-bit ID, and work out what each field allows;
- make the generator safe for several threads;
- handle a clock that steps backwards;
- compare how well such IDs sort by time across machines with different clocks;
- say when a regulator's rules need something else (gapless numbering).

### 46.3 Core ideas: Time, till and sequence together give each receipt a number no other till can make

**Time-based ID.** An ID made of three parts: milliseconds since a chosen epoch (41 bits), the machine's number (10 bits) and a sequence within the millisecond (12 bits) fit in a signed 64-bit integer. Two IDs can only be equal if the same machine issued both in the same millisecond with the same sequence, which the generator prevents. Because time comes first, IDs sort roughly by when they were issued.

**Machine number.** The guarantee holds only if no two machines share a number. Numbers must be handed out by one authority (leased at start-up, or tied to the till's registration), never typed by hand.

*Threads.* Reading the sequence and storing the next value must happen as one step; otherwise two threads take the same number. A lock around the generator does it.

**Clock step.** Time synchronisation sometimes sets a clock back. A generator that does not notice reuses milliseconds it has already used, and the sequence restarts at zero: duplicates. It must wait until the clock passes the last millisecond used (or refuse to issue until then), and remember that millisecond across restarts. When a till uses all 4,096 numbers in one millisecond, it waits for the next.

*Gapless numbers.* These IDs leave gaps, because a millisecond with no sale uses no number. A tax rule that forbids gaps needs a counter for each till instead (section 46.5).

Figure 46.1 shows one real ID bit by bit, and what the till does when its clock is set back.

![A strip of 64 cells, one for each bit of a receipt ID; a dark cell is 1 and a light cell is 0. From the left: 1 sign bit, always 0; 41 bits of time, enough for 69.7 years of milliseconds; 10 bits for the till, enough for 1,024 tills; and 12 bits for the sequence, enough for 4,096 IDs in a millisecond. The ID drawn holds time 123,456 ms, till 7 and sequence 0. Below, a time line shows a clock set back 5 ms: the till makes no IDs until the clock catches up with the last millisecond it used.](../figures/part5/figure_46_1.svg)

**Figure 46.1.** A receipt ID packs time, till and sequence into 64 bits so a till can make it alone. The time bits come first, so IDs sort roughly by the moment they were made. Source: sections 46.3 and 46.4, and the lab in section 46.7.


*Takeaway.* Keep each till's number unique, lock the generator, make it wait out a clock that steps back, and remember that the order is only rough.

### 46.4 Worked example: A 41/10/12 split lasts 69.7 years, but 50,000 tills need more machine bits

The bit budget and two other splits are set out in Table 46.1, with what each allows and trades away.

**Table 46.1.** Three ways to split 64 bits into time, machine and sequence

| Split (time / machine / sequence) | Lasts | Tills | IDs per ms per till |
| --- | --- | --- | --- |
| 41 / 10 / 12 | 2⁴¹ ms ≈ 69.7 years | 1,024 | 4,096 |
| 41 / 13 / 9 | 69.7 years | 8,192 | 512 |
| 39 / 14 / 10 | 2³⁹ ms ≈ 17.4 years | 16,384 | 1,024 |

A national system with 50,000 tills does not fit 10 or even 14 machine bits; it gives a number to each receipt server rather than each till, or uses a wider ID.

*Steps to check the table.*

1. 41 bits of milliseconds last 2⁴¹ ms, about 69.7 years.
2. 10 machine bits give 2¹⁰ = 1,024 tills, and 12 sequence bits give 2¹² = 4,096 IDs per millisecond per till.
3. Moving bits from one field to another buys tills or speed and costs the other; 50,000 tills do not fit in 14 bits.

*Try it with.* A split of 40 / 13 / 10 bits. How long does it last, how many tills can it serve, and how many IDs per millisecond per till?

### 46.5 Trade-offs: Local generation is fast and offline-safe, but only roughly ordered

- *Local against central.* Local generation needs no network; a central counter gives gapless, strictly ordered numbers and is a bottleneck and a single point of failure. Choose local generation when tills must sell with the network down; choose a central counter when numbers must be gapless and ordered, and the network can be trusted.
- *Roughly sorted.* IDs sort by time only to within the clocks' disagreement; use the ID for identity, a recorded time for ordering.
- *Gapless numbering.* Some tax rules require each business's receipts numbered without gaps; that needs a per-till counter, reserved in blocks, with voids recorded. Choose a per-till counter reserved in blocks, with voids recorded, when tax rules require no gaps; skip it when uniqueness is all that is needed.
- *Guessability.* Time-based IDs reveal when and roughly how many receipts were issued.

### 46.6 Common mistakes: Four ways a generator quietly repeats or misorders numbers

- *No lock.* Duplicates appear only under load. Fix: lock the read and the update together.
- *Ignoring clock steps.* A correction from the time service makes the till use the same milliseconds twice. Fix: remember the last millisecond used, and wait until the clock passes it.
- *Machine numbers typed into configuration.* Two tills with the same number duplicate everything. Fix: hand the numbers out from one register.
- *Assuming IDs give exact order across tills.* Tills' clocks disagree. Fix: record the time of sale in its own field and sort on that, and treat the order of two sales closer together than the clock error as unknown.

### 46.7 The lab: Make IDs from four threads, step the clock back and sort receipts from 20 tills

*Goal.* Make 80,000 IDs from four threads with and without a lock; step the clock back during 60,000 IDs and compare ignoring, refusing and waiting; and sort receipts from 20 tills whose clocks disagree.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch46_receipt_ids/receipt_id_lab.py` in the companion repository. Part A uses real threads, so its duplicate count varies from run to run. Its generator without a lock also pauses on purpose between the read and the update (`time.sleep(0)`), so that the fault shows in a short run; Parts B and C use a simulated clock and a fixed seed.

The generator's core:

```python
    def _next(self):
        now = self.clock()
        if now < self.last_ms:                          # the clock went backwards
            if self.on_rollback == "wait":
                started = now
                while now < self.last_ms:               # wait until the clock catches up
                    now = self.clock()
                self.waited_ms += now - started
            elif self.on_rollback == "refuse":
                raise RuntimeError("clock moved backwards")
            # "ignore": carry on with the earlier time
        if now == self.last_ms:
            seq = self.seq + 1
            if not self.lock:
                time.sleep(0)                           # another thread may run here (Part A)
            if seq > MAX_SEQ:                           # 4,096 IDs already used this millisecond:
                while now <= self.last_ms:              # wait for the next one
                    now = self.clock()
                self.waited_ms += now - self.last_ms
                seq = 0
            self.seq = seq
        else:
            self.seq = 0
        self.last_ms = now
        return (((now - EPOCH_MS) << (MACHINE_BITS + SEQ_BITS))
                | (self.machine << SEQ_BITS) | self.seq)
```

*Steps.*

1. Run `python -m labs.ch46_receipt_ids.receipt_id_lab`.
2. In Part A, compare the duplicates with and without a lock; try `--threads 2`.
3. In Part B, compare the three ways to react to the clock step; try a bigger step: `--back-ms 50`.
4. In Part C, see how far receipts sort out of their true order as the tills' clocks disagree more.
5. Check that an ID decodes back to its time, till and sequence.

*Results to expect.* Table 46.2 gives the results (from the lab; Part A varies from run to run).

**Table 46.2.** Lab results: threads, a clock step and sorting

| Run | Result |
| --- | --- |
| Part A | without a lock: tens of thousands of duplicates (58,208 of 80,000 in one run; varies); with a lock: 0 |
| Part B, 5 ms step | ignore: 15 duplicates, 1 ID smaller than the one before; refuse: 12 refused; wait: 0 duplicates, 4 ms waited |
| `--back-ms 50` | ignore: 150 duplicates; refuse: 147 refused; wait: 49 ms waited |
| Part C | clocks exact: 16.9% out of order by at most 1 ms; ±20 ms: 79.1%, up to 39 ms; ±500 ms: 93.7%, up to 943 ms |
| Decode | time 123,456 ms, machine 7, sequence 0 |


*When your result differs.* Part A uses real threads, so the number of duplicates without a lock varies from run to run; what must hold is that it is above zero and that the locked run has none. The other parts are fixed and must match Table 46.2.

*Limits of the lab.* The deliberate pause makes duplicates far more common than in ordinary code without a lock, so 58,208 shows that the fault exists, not how often it happens. The clock in Parts B and C is simulated and the tills are objects in one process. There is no real clock synchronisation, no till that restarts with a reused machine number, no offline period of hours, and no gapless counter of the kind a regulator's rules may need.

*Check your work.*

- [ ] My Part B and C numbers match; my Part A shows duplicates without the lock and none with it.
- [ ] I can say where the 15 duplicates in Part B come from.
- [ ] I can work out a bit budget for a given number of tills.
- [ ] I can explain why the worst ordering error is about twice the clock error.

### 46.8 Exercises: Recall the parts, size a bit budget, extend the lab

The answers are under Chapter 46 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What are the three parts of the ID, and what guarantees uniqueness?
2. Why does the generator need a lock?
3. What must happen when the clock moves backwards?

*Apply*

4. A national system has 6,000 receipt servers, and each must be able to make 2,000 IDs in a millisecond. How many machine bits and sequence bits does it need? How many time bits remain in 63 usable bits, and how many years do they last?

*Extend the lab*

5. Work out how long 41 bits of milliseconds last, and how many tills and IDs per millisecond 10 and 12 bits allow.
6. Give two tills the same machine number. How many duplicates do 100,000 IDs contain?
7. Ask for 40,000 IDs at 10,000 a millisecond. Are they unique, over how many milliseconds, and how long does the generator wait?
8. Sort 50,000 receipts from 20 tills by ID. With clocks within 20 ms of true time, how many sort after a receipt issued later, and by how much at most?

*Diagnose*

9. A team sorts receipts by ID and says the order proves which receipt was issued first, since the time bits come first. Find the error.

*Interview question*

10. "Design receipt numbering for a national e-receipt system with tens of thousands of tills, some offline for hours. Numbers must be unique and verifiable."

*Write your own*

11. Design receipt numbers for a business with several tills that sometimes lose their connection. Choose the bits for time, till and sequence, and show the total, the lifetime and the most receipts per till per second. State what a till does when its clock goes back.

### 46.9 Design record: A decision record for the receipt-ID generator

Table 46.3 records the rules that keep a receipt number unique, and one rule about what the number must not be used for. The clock-step row is the one to defend in a review: waiting cost 4 ms, and ignoring the step cost 15 repeated receipts. The last row is still open, and the record says so. Appendix A gives the form.

**Table 46.3.** Decision record for the receipt-ID generator

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Layout | 41 time, 10 machine and 12 sequence bits | Lasts 69.7 years for 1,024 generators at 4,096 IDs a millisecond each (computed) | More than 1,024 generators, which needs the other splits in Table 46.1 |
| Machine numbers | Leased from one authority, checked at start-up | Two tills with the same number produced 50,000 duplicates among 100,000 IDs (from `solutions/ch46_receipt_ids/extensions.py`) | A till cannot reach the registry; lease numbers in advance |
| Threads | One lock around the read and the update | 58,208 of 80,000 IDs repeated without it and none with it (from the lab; the count varies) | The lock limits a till's rate |
| Clock steps | Wait until the clock passes the last millisecond used | A 5 ms step: ignoring gave 15 duplicates, refusing refused 12, waiting gave 0 and cost 4 ms (from the lab) | Waits get long enough to refuse instead |
| Ordering | Use a recorded time, not the ID | With clocks within 20 ms, 79.1% of receipts sorted out of order, by up to 39 ms (from the lab) | Clocks are held to a millisecond |
| Gapless numbers | A counter for each till, reserved in blocks, with voids recorded | Not measured here; depends on the tax authority's rules (assumption) | The regulator requires numbers without gaps |

Before you copy the layout, count your own tills or servers ten years from now and your busiest millisecond, and check both against the bits. Then read your tax authority's rule on gaps and settle the last row first, because a rule against gaps changes the whole design.

### 46.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Lease each machine number with an expiry, and store the last millisecond used on disk so a restart cannot reuse it. Watch for clock steps in the time service's logs and alarm on any step larger than a few milliseconds. Refuse to start if the clock is behind the stored time. If a 64-bit ID is not required, universally unique identifier (UUID) version 7 gives a time-ordered ID with random bits instead of a machine number. Print the ID with a check digit so that a typing error is caught, and remember that time-based IDs reveal when and how often a business sells.

*Review checklist.*

- Does one authority hand out machine numbers?
- Is the generator's read and update one step?
- Does it wait or refuse when the clock moves back?
- Is the last time used stored across restarts?
- Is the bit budget enough for the number of generators and the peak rate?
- Does anything depend on the ID being in exact time order?
- If the law needs gapless numbers, is there a counter for each till with voids recorded?

*Failure stories.* Twitter's Snowflake, announced in 2010 to make IDs without a central counter, refuses to issue IDs when it sees the clock move backwards. Source: Twitter, Snowflake project README (snowflake-2010 branch), github.com/twitter-archive/snowflake; read in December 2026; no numbers are taken from it.


*Last checked.* December 2026. The Snowflake README was read; the 2010 announcement could not be opened. The details of RFC 9562 were checked, not its full text; check the RFC text before citing a layout.

### 46.11 Summary: Unique machine numbers, a lock and clock rules make IDs unique; order needs a recorded time

- Time, machine and sequence give unique, roughly ordered IDs without coordination.
- Unique machine numbers, a lock, and waiting on clock steps are what make them unique.
- Use a recorded time, not the ID, for exact ordering; use counters where gapless numbers are required.

Further reading: Twitter Engineering, "Announcing Snowflake", 2010. RFC 9562, *Universally Unique IDentifiers (UUIDs)*, 2024, on UUID version 7 (time-ordered).

#### Part 5 closer: Looking back

This part solved one problem per chapter and sized each answer with numbers.

*Mixed exercise.* A short-link service must hold ten million links. Why might it choose a counter for the codes and not random codes, and what does each choice cost?

*Answer.* Random codes collide early, so a random code needs more characters to keep collisions rare; Chapter 35 finds eight characters for random codes; a counter needs four for one year's links, and five leave room for growth. A counter never repeats, but one machine must hand out the numbers, which becomes a point of failure and a limit on speed. The choice depends on which cost the service can accept.

*Next.* Part 6 turns to the products people use every day.
