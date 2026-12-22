# Chapter 36 answer key: A weather and market-price alert system for farmers

## Lab steps

- **Step 2.** With one first-in, first-out queue, the storm warnings wait behind the 100,000 price messages: half reach farmers after 1,042 s (17 minutes) and 95% after 1,134 s. With a priority queue, half arrive after 102 s and 95% after 193 s, and the prices finish a little later (p95 1,173 s instead of 969 s). Nothing is lost, and the cost is the same, 2.39 million UGX.
- **Step 3.** With the main provider down for 15 minutes from 09:02 and no retry or failover, 14,129 warnings and 76,113 price messages are lost; only 0.59 million UGX is spent, because providers charge for delivered messages. The warnings that did arrive had p50 29 s, which only describes the lucky ones.
- **Step 4.** Retrying with backoff (30, 60, 120, 240 and 480 s, five retries) loses no prices and only 271 warnings, but the warnings now arrive after a median of 1,243 s: they wait out the outage. Adding failover to the backup provider (50 messages a second, opened after 20 failures in a row and retried after a minute) loses none, with warnings p50 146 s and p95 332 s, for 3.04 million UGX instead of 2.38 million.
- **Step 5.** With `--outage-min 5`, retry alone delivers warnings at p50 402 s and loses none; failover still gives p50 146 s for 2.61 million UGX. With `--backup-per-s 100`, failover gives warnings p95 196 s, almost as if there were no outage, for 3.69 million UGX.
- **Step 6.** When 500 farmers reply STOP after the prices are queued, checking opt-outs only when queueing sends 488 of them a message after they asked to stop; checking again at send time holds those 488 back.

## Recall

1. A priority queue serves the most urgent message first; a single queue serves in arrival order, so an urgent message waits behind everything queued before it.
2. Retry with exponential backoff (and a cap on attempts) for failures that pass; fail over to another provider when one is down, with a circuit breaker deciding when (Chapter 11).
3. Check permissions and preferences as late as possible, at send time, because they can change while a message waits. Subscriptions, fan-out and sending are kept as separate parts so each can scale and fail on its own: a provider outage must not lose subscriptions, and a fan-out spike must not slow the senders (Chapters 9 and 26).

## Apply

4. With one queue the warnings join the end of 30,000 prices: 36,000 messages at 100 a second is 360 s, so the last warning goes at 360 s. With a priority queue the 6,000 warnings go first: 6,000 / 100 = 60 s. The last price goes at 360 s in both cases, because the sending rate is the same and the total work is the same; priority moves the delay of 60 s from the warnings to the prices. The common wrong answer is that priority makes everything faster. It does not: it chooses who waits.

## Extend the lab

5. Measured with `python -m solutions.ch36_farm_alerts.extensions`, on a day with no outage: opening the breaker after 3 failures in a row trips it twice when the main provider fails 2% of messages and 41 times when it fails 30%, raising the bill from 2.39 to 2.48 and 4.13 million UGX; after 5 failures, 0 and 37 trips (2.39 and 3.99 million); after 20, never (2.39 million in both). A threshold too low sends traffic to the dearer backup on an ordinary bad day, when retries alone would have done.
6. Measured: retrying after 1 second instead of backing off loses 14,129 warnings during the 15-minute outage, every warning sent while it lasted, because five retries are used up in five seconds; with backoff, 271. Prices lose 0 either way, because they wait in the queue behind the warnings until the outage is over.
7. Measured: with a backup of 25, 50, 75 and 100 messages a second, warnings p95 is 604, 332, 242 and 196 s, and the day costs 2.72, 3.04, 3.36 and 3.69 million UGX. Keeping warnings under 5 minutes during a 15-minute outage needs a backup of about 75 messages a second.

## Diagnose

8. Five retries at 1-second spacing are used up in five seconds, long before the outage ends. Exercise 6 measured 14,129 warnings lost this way, against 271 with backoff. Space retries out (backoff with a cap) and fail over to the second provider.

## Interview question

9. Separate subscriptions (farmer, district, crops, language, opt-outs) from sending. Producers (weather service, market data) publish events; a fan-out service turns each into messages for the matching farmers and puts them on a priority queue, warnings ahead of prices. Senders take messages at the providers' rate, check opt-outs at send time, retry failures with backoff and a cap, and fail over to a second provider through a circuit breaker. Record each message's state (queued, sent, delivered, failed) with an idempotency key so a retry never sends twice, and watch the warning delay end to end.

## Write your own

10. A good answer contains: (a) two message types with counts and one sending rate; (b) the time of the last urgent message with one queue and with priority; (c) a message that waits long enough for someone to reply STOP before it goes.

    Sample: a school has 600 fee reminders queued when it must send 150 "closed today" messages, at 30 messages a minute. With one queue the last urgent message leaves after 750 / 30 = 25 minutes; with priority, after 150 / 30 = 5. The fee reminders finish at 25 minutes either way, and each needs a STOP check just before sending.

    The common mistake is to say that priority makes everything faster. It moves the wait from the urgent messages to the others.
