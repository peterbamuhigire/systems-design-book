# Chapter 8 answer key: Distributed tracing

## Lab steps

- **Step 2.** auth.verify_token and meter.lookup run in parallel (3-21 and 4-58 ms). tariff.quote (60-118) waits for both. payment.collect (121-405) follows the tariff quote. Inside payment, fraud.score and mobile_money.debit run in sequence.
- **Step 3.** The critical path is gateway, meter.lookup (with its redis and postgres calls), tariff.quote (with subsidy.lookup) and payment.collect (with fraud.score and mobile_money.debit). Only auth.verify_token is off it, because it overlapped the meter lookup, which finished later.
- **Step 4.** With mobile_money.debit ending at 300 ms and payment.collect at 304, the request in a real system would end around 311 ms (7 ms of gateway work after payment). The critical path keeps the same spans, and mobile_money.debit (137 ms of self time) is still the largest contributor.
- **Step 5.** If meter.lookup runs until 100 ms, the tariff quote cannot start until about 102 ms, and everything after it moves 42 ms later: the request takes about 454 ms. The meter lookup is on the critical path, so every millisecond added to it is added to the request. Adding the same span to auth would change nothing until auth outlasted the meter lookup.
- **Step 6.** Head sampling must keep about 90% of traces (9,026 of 10,000) to keep 50 of the 57 errors. Tail sampling keeps all 57 while storing 232 traces.

## Recall

1. The trace id and its own span id (the parent id for the next service), in the `traceparent` header.
2. 300 - 100 = 200 ms (the two children overlap, so together they cover 100 ms).
3. Whole traces must be buffered in memory until they finish, and all spans of a trace must reach the same collector; decisions are delayed by the buffer time.

## Apply

4. Walk back from 500 ms: C finishes last (480). The child that finished last before C started (220) is A (ends 210); B (ends 110) overlapped A, so it is skipped. The critical path is `checkout`, A and C. The children cover 10 to 210 and 220 to 480, which is 200 + 260 = 460 ms, so the self time of `checkout` is 500 - 460 = 40 ms. Making B twice as fast shortens nothing: it ran alongside A. The common wrong answer is to put every child on the path: B is off it.

## Extend the lab

5. Measured with `python -m solutions.ch08_distributed_tracing.extensions`: on the lab trace the top three are mobile_money.debit (238 ms), subsidy.lookup (46 ms) and postgres SELECT meter (45 ms). On a test trace where report.render (80 ms) runs alongside a longer ledger read, the top three are postgres SELECT entries (60 ms), cache GET (40 ms) and the root (0 ms): report.render does not appear, because nothing waited for it.
6. Measured: the lab trace flattens to 10 OpenTelemetry-style span records and rebuilds into 1 tree with the same 9-span critical path. With payment.collect's record lost, the rebuild gives 3 roots (the gateway, fraud.score and mobile_money.debit): orphaned spans are how broken context propagation shows up.
7. Measured: 10,000 traces over three endpoints, with tariff.quote at double latency for traces 4,000 to 4,999 and an SLO of 600 ms. The base tail sampler keeps 278. With each endpoint's p99 taken over its last 1,000 traces, the rule adds 524, all from tariff.quote. Over only the last 200 traces, it adds 1,272, and two endpoints that never slowed down are flagged too (429 and 399 traces), because a p99 of 200 samples is too noisy to compare with an SLO.

## Diagnose

8. The keep-or-drop decision is made at the start, before anyone knows the request will be slow, so a slow request is kept no more often than a fast one: 1% of 1,000, about 10 traces. To keep the slow ones, decide at the end (tail-based sampling, which costs buffering every span until the request finishes) or add a rule that always keeps traces over the latency limit. The common wrong answer is "slow requests are rare, so random sampling will catch them": rarity makes the problem worse, because the few you want are thinned by the same 1%.

## Interview question

9. Compare trace waterfalls from before and after the release for the same endpoint. Look for: a new sequential call that used to be parallel; an added call on the critical path; more retries (repeated spans); or self time appearing in a span (untraced work or lock waits). Since no single service's p99 changed much, suspect composition: fan-out (Chapter 2's tail amplification) or a change in call order, both visible only in traces.

## Write your own

10. A good answer contains: (a) a table of steps with start, end and at least one overlap; (b) the critical path found by walking back from the end; (c) the self time of the whole visit, which is the time no step covers; (d) a choice made from the longest time on the path.

    Sample: a clinic visit from minute 0 to 70. Registration 2 to 10, file search 3 to 9, triage 10 to 18, consultation 25 to 40, laboratory 42 to 62, pharmacy 64 to 69. The critical path is registration, triage, consultation, laboratory, pharmacy: 8 + 8 + 15 + 20 + 5 = 56 minutes. The self time of the visit is 70 - 56 = 14 minutes, all of it waiting between steps. The laboratory, 20 of 70 minutes (29%), comes first.

    The common mistake is to speed up the file search. It ran beside registration, which took longer, so the visit would still last 70 minutes. Another is to leave out the 14 minutes of waiting, which is more than triage takes.

## Correction note

The first edition of this chapter found the critical path by following only the child that finished last at each level. That misses siblings that ran one after another (meter lookup, then tariff, then payment). The chapter, lab and tests now walk back from each span's end, as tracing tools do.
