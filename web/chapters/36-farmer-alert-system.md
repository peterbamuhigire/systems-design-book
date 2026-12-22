---
title: "A weather and market-price alert system for farmers"
description: "A storm warning must overtake 100,000 prices, survive an outage and respect STOP. Order, retry, fail over and check at send time, then test it in a lab."
chapter: 36
part: 5
needs: [9, 11, 26]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter 9](ch:9) (a queue lets a fast sender and a slow receiver work at their own speeds), [Chapter 11](ch:11) (a failure can be retried or routed around) and [Chapter 26](ch:26) (a queue holds messages until a worker takes them). You will meet: fan-out, priority queue, circuit breaker, starvation. Time: about 1.5 hours to read, 1 hour for the lab.*

![A farmer with a hoe looks up at a dark storm cloud coming from the left. On the path behind, four runners jog in a line, each with a white slip. A fifth runner in an orange shirt sprints past them.](../images/ch36-opening.svg)

**Opening picture.** The runners in line carry the day's prices. The storm warning cannot wait its turn, so it needs a way past them.

## 36.1 The problem: A storm warning must overtake 100,000 prices, survive an outage and respect STOP

Farmers subscribe by short message (SMS) to the alerts they want: rain and storm warnings for their district, and the day's prices for their crops at nearby markets. Every morning the system sends prices to 100,000 farmers. Some mornings the weather service issues a storm warning that must reach a district within minutes, while the prices are still going out. SMS providers accept a limited number of messages a second, fail some of them, and sometimes go down altogether.

The design has to decide what is sent first, what happens when sending fails, and how a farmer's "STOP" is honoured. The question: how do we get a storm warning out in minutes while 100,000 prices are still queued?

## 36.2 Learning goals: Order, retry, fail over and check at send time

By the end of this chapter you will be able to:

- explain why subscriptions, fan-out and sending are separate parts;
- use a priority queue so urgent messages do not wait behind bulk ones;
- retry with exponential backoff, and say why immediate retries fail during an outage;
- fail over between providers with a circuit breaker, and price the trade-off;
- check preferences at send time, not only at queue time.

## 36.3 Core ideas: Separate the parts, put warnings first and check preferences late

*Three parts.* Subscriptions record who wants what (district, crops, language, opt-outs). Fan-out (below) turns an event into messages. Senders drain a queue at the rate the providers accept. Keeping them apart lets each scale and fail on its own (Chapters [9](ch:9) and [26](ch:26)).

**Fan-out.** Fan-out turns one event, "storm warning for Kasese", into one message per matching farmer.

**Priority queue.** A priority queue serves the most urgent waiting message first. A queue in arrival order serves 100,000 prices before a warning that arrived a minute later; a priority queue serves warnings first and prices when no warning waits. Bulk messages are delayed a little; urgent ones are not delayed by bulk.

*Retries and backoff.* Some sends fail for a moment and succeed if tried again. Retrying immediately during an outage uses up every attempt in seconds; waiting longer each time (30, 60, 120 seconds, with a cap on attempts) spreads attempts across the outage ([Chapter 11](ch:11)).

*Failover.* A second provider costs more per message but keeps messages moving when the first is down.

**Circuit breaker.** A circuit breaker decides when to switch: after a run of failures it sends traffic to the backup for a while, then tries the main provider again.

*Late checks.* A message can wait minutes in the queue. A farmer who replies STOP in that time must not receive it, so opt-outs are checked when the message is sent, as well as when it is queued.

*More than one channel.* The same alert may go by app push, SMS or email. Store each farmer's order of preference, and ask again for each kind of alert: a farmer may want prices by push and storms by SMS. A push goes to a *device token*, an address the phone's push service gives to one installed app. The token stops working when the app is removed and can change at other times, so delete a token the push service rejects and save the new one when the app opens. The push service's "accepted" does not prove that the phone showed the alert, so have the app send a receipt when it does. If no receipt comes back within, say, two minutes, send the SMS and mark the push as replaced under the same alert number. Give the push an expiry of two minutes as well, or a phone that comes back into signal shows a second copy. A receipt can still be lost, so the farmer may get both. The app hides an alert number it has already shown, and the SMS carries the same number, so that the farmer can see it is one alert. A menu over unstructured supplementary service data (USSD) is started by the farmer: use it as a menu for reading today's alerts, not as the fallback for a warning.

In Figure 36.1 the breaker has just moved sending to the backup provider, and the two warnings are next to leave.

![A storm warning and market prices enter fan-out, which asks subscriptions who wants what and makes one message per farmer. The messages wait in a priority queue. Two warnings stand at the front, next to the sender, and four prices wait behind them. The sender checks for STOP, sends and retries with backoff. Below it a circuit breaker has switched away from the main provider, which is failing and crossed out, to the backup provider, which sends the SMS to the farmer's phone.](../images/ch36-figure-36-1.svg)

**Figure 36.1.** Warnings jump the queue, and a breaker moves sending to the backup provider. No message goes to the crossed-out provider while the breaker is open. Source: section 36.3.

*Takeaway.* Keep subscriptions, fan-out and senders apart, serve warnings before bulk, back off between retries, and check opt-outs at send time because a message can wait in the queue.

## 36.4 Worked example: One queue sends the last warning after 19 minutes, a priority queue after 3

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

## 36.5 Trade-offs: Faster warnings cost more and can starve bulk messages

- *Speed against cost.* The backup provider is dearer; failing over sooner and to a bigger backup delivers warnings faster and costs more. Choose a big backup when a late warning does more harm than the extra bill; choose a small one when a few minutes' delay is acceptable.
- *Breaker threshold.* A low threshold reacts quickly to an outage and also trips on an ordinary bad day, moving traffic to the dearer provider when retries would have done. Set a low threshold when outages are long and the backup is cheap; raise it when ordinary bad days are common.
- **Starvation.** Starvation is bulk messages that never go because urgent traffic never stops; reserve a share of capacity for them, or raise their priority as they age.
- *At least once.* A retry after a lost acknowledgement can send a message twice; an idempotency key per message lets providers and the sender drop duplicates.

## 36.6 Common mistakes: Four ways an alert system delays, loses or oversends

- *One queue for everything.* Urgent messages wait behind bulk ones. Fix: a priority queue.
- *Retries without backoff or a cap.* Five one-second retries are used up in five seconds; retries with no cap pile up for as long as the outage lasts. Fix: back off and cap the attempts.
- *Measuring only delivered messages.* During an outage, the median delay of messages that arrived looks excellent because the rest were lost. Fix: count losses too.
- *Checking opt-outs only when queueing.* A farmer who replies STOP while a message waits still receives it. Fix: check again when the message is sent.

## 36.7 The lab: Send a storm warning through price morning and a provider outage

*Goal.* Send 100,000 price messages and 20,000 storm warnings through a main provider that takes 100 messages a second, with a backup that takes 50; compare one queue with a priority queue; take the main provider down for 15 minutes and compare no retry, retry with backoff, and retry with failover; then check opt-outs at queue time and at send time.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch36_farm_alerts/alert_lab.py` in the companion repository. The simulation steps one second at a time with a fixed seed. Providers charge for delivered messages: 20 UGX on the main provider, 35 on the backup (assumptions).

The sender's loop, with the opt-out check at send time and the breaker:

```python
                if kind == PRICE and opt_out_check == "send" and t >= 20 and farmer in opted_out:
                    out["suppressed"] += 1
                    continue
                if prov.send(t, rng):  # providers charge for delivered messages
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
                        # one switch counts once
                        out["breaker_trips"] += t >= breaker_open_until
                        # try main again in a minute
                        breaker_open_until, a_fails_in_row = t + 60, 0
                if retry and attempt < 5:
                    # 30, 60, 120, 240, 480 s
                    wait = 30 * 2 ** attempt if backoff else 1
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

## 36.8 Exercises: Recall the pieces, work a queue delay, extend the lab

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

## 36.9 Design record: A failure-mode record for the alert system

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

## 36.10 Notes for practitioners: What production adds to this chapter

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

## 36.11 Summary: Warnings first, backoff and failover, late checks

- Separate subscriptions, fan-out and sending.
- Put urgent messages in front with a priority queue.
- Retry with backoff and a cap; fail over with a circuit breaker; count losses, not only delays.
- Check opt-outs at send time.

Further reading: Michael T. Nygard, *Release It!*, second edition, Pragmatic Bookshelf, 2018, on circuit breakers and timeouts. Marc Brooker, "Exponential Backoff And Jitter", AWS Architecture Blog, 2015.
