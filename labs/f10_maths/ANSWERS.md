# F10 answer key

| Question | Answer |
|---|---|
| Mean of the 100 response times | 146.0 ms |
| p50 and p99 (nearest rank) | 80 ms and 2000 ms |
| Little's Law, 50 req/s x 0.2 s | 10 in the system |
| Capacity, 8 workers at 40 ms | 200 req/s (simulation agrees within 5%) |
| Both events succeed at 0.9 each | 0.81 |
| Truncated axis | bars 1.04 times apart look 9 times apart |
| Simpson | A wins in both groups (93% v 87%, 73% v 69%) but loses overall (78% v 83%) |

## Exercises

| Question | Answer |
|---|---|
| 1. Why the average misleads | A few very slow requests pull it up, so it can describe a time that almost no request had, and it hides how slow the worst were. Wrong answer: "the average was calculated wrongly". The sum is right; the question is wrong. |
| 2. What a logarithm counts | How many times you multiply, or halve. The logarithm base 2 of 1,024 is 10. Wrong answer: 512, which halves only once. |
| 3. Little's Law | The average number in a system is the arrival rate times the average time each one stays. Wrong answer: dividing the rate by the time. |
| 4. Three services at 0.95 | 0.95 x 0.95 x 0.95 = 0.857, about 86 in 100. Wrong answer: 0.95, because every step must succeed. |
| 5. 120 req/s x 0.5 s | 60 requests in the system on average (Little's Law). Wrong answer: 240, which divides 120 by 0.5. |
| 6. 10, 10, 10, 10, 500 | Mean 108, median 10, p80 10. The median and p80 describe the typical value; one extreme drags the mean. Wrong answer: p80 is 500; the rank is 0.8 x 5 = 4, and the 4th value is 10. |
| 7. Average of p99 across servers | A percentile of each server cannot be averaged into the percentile of all requests. Ask for the merged counts or the raw values and take p99 of those. Wrong answer: "use the median of the ten p99 values", which has the same fault. |
| 8. L = lambda x W | L is the average number in the system, lambda the arrival rate and W the average time each stays. A truncated axis makes 102 against 98 look nine times apart when they are 1.04 times apart; check where the axis starts. Wrong answer: "lambda is the time each stays", which swaps the two. |

## Repair an estimate

Exercise 10, the dairy cooperative. The four faults, in the order they appear:

| Fault | What went wrong | Effect |
|---|---|---|
| An input changed halfway | The photos are kept for 90 days, but the sum uses 30 | Storage 3 times too small |
| A missing copy | Every photo is on two disks, but the sum counts one | Storage 2 times too small |
| An average used as a peak | 0.14 photos a second spreads the day over 24 hours; the busiest hour brings a quarter of the photos | Link 6 times too small |
| A unit | 300 is in kilobytes, but the answer is written in kilobits; a byte is 8 bits | Link 8 times too small |

The estimate again:

```
Photos a day:       6,000 x 2 = 12,000
Storage a day:      12,000 x 300 KB = 3.6 GB
Storage, one copy:  3.6 GB x 90 days = 324 GB
Storage, two disks: 324 GB x 2 = 648 GB
Busiest hour:       12,000 / 4 = 3,000 photos
Photos a second:    3,000 / 3,600 = 0.83
Link needed:        3,000 x 300 KB / 3,600 s = 250 KB/s
In kilobits:        250 x 8 = 2,000 kb/s
```

Storage is 6 times the first answer (3 x 2) and the link is 48 times (6 x 8). Buy two disks that
each hold more than 324 GB. Buy a link faster than 2,000 kb/s, because deliveries bunch up inside the
busiest hour too.

Common wrong answer: one disk of 648 GB or more. The total is right, but both copies are then on the
same disk, and one fault loses them both. Another is to stop at 250 and call it kb/s, which leaves
the unit fault in place.

## Write your own

A good answer has ten values in order, a mean, a median and a 90th percentile that can be checked
from them, and a choice that fits the person who will use the number.

Sample: ten waits for a bus, in minutes and in order: 4, 5, 5, 6, 6, 6, 7, 9, 30, 42. The sum is
120, so the mean is 12. The 5th value is 6, so the median is 6. The rank for the 90th percentile is
0.9 x 10 = 9, and the 9th value is 30. Someone who must not be late should plan for 30 minutes,
because 9 of the 10 waits were no longer than that. The mean of 12 describes none of the ten waits.

Common mistake: reading the 9th value from the list in the order that it was written down. Sort
the values first.

*Try it with* in section F10.4: ten workers give 250 requests per second. With two more requests of
2,000 ms, the mean of the 102 values is about 182 ms and the median is still 80, so the mean hides
that four callers waited two seconds.
