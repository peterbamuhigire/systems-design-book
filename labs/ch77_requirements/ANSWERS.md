# Chapter 77 answer key

| Question | Answer |
|---|---|
| Requirement problems in the clinic table | none (two functional rows, two quality rows) |
| "The screen must be fast" | fails at least four checks: no measure, percentile, unit or values |
| p95 of the good system (4 workers, 60 ms service) | 494 ms, planned 800 ms: PASS |
| p95 of the planted bad system (1 worker, 400 ms service) | far above 800 ms (the queue grows without limit): FAIL |
| Why a percentile, not an average | a few very slow bookings hide inside a good average |

## Exercises in Chapter 77 (book/part8.md)

| Exercise | Answer |
|---|---|
| 1 | Clinic owner (pays, wants low cost), nurse and patient (use it: speed, a reminder), operator (keeps it running), maintainer (changes it safely), regulator (rules for health records). |
| 2 | A measure, a percentile, a unit and the values that count as acceptable (least, planned and best). |
| 3 | An average hides the slow few. One booking in twenty can take seconds while the average looks good. Wrong answer: "the average is more accurate". It is exact, but it answers a different question. |
| 4 | It lacks the measure, the percentile, the unit and the values (also the direction). |
| 5 | A conversation: 950 ms is worse than planned (800) and better than least (1,200). Wrong answer: "fail". Only a value beyond least fails. |
| 6 | Add a row such as `Q3 | quality | Reminder SMS is sent soon after booking | send delay | 99 | s | lower | 300 | 60 | 10` and the table still reports none. |
| 7 | `--users 400` still passes in the lab (good system p95 526 ms; the planted bad system 1,441,280 ms, FAIL). The assumption broken is that 40 users at once is the peak; the result is only as good as that assumption, which is why it is written down. |
| 8 | The requirement states no load, so the test proves nothing about the peak. A fit criterion needs the condition under which it holds (for example 40 users at once), and the test must be run at that load. |
| 9 | Ask who it must be friendly to and how a test would show it: for example, a new nurse books a patient unaided in three taps in under a minute. Then write least, planned and best values. |

## Write your own

10. A good answer contains: (a) a time that a clock can measure, with where it starts and stops; (b) the percentile, the unit, the load and three values, set before timing; (c) a verdict that follows from the values.

   *Sample, a shop till.* Time from the last item to the printed receipt, 95th percentile, seconds, on a Saturday with two tills open; least 90, planned 60, best 30. Of 20 sales sorted from fastest to slowest, the 19th took 72 seconds. That is between planned and least, so it is a conversation, not a pass.

   *Common mistake:* choosing the values after seeing the times, so that the test cannot fail.
