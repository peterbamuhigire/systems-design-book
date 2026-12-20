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

## Exercises in the chapter

| Question | Answer |
|---|---|
| 4. Three services at 0.95 | 0.95 x 0.95 x 0.95 = 0.857, about 86 in 100. Wrong answer: 0.95, because every step must succeed. |
| 5. 120 req/s x 0.5 s | 60 requests in the system on average (Little's Law). |
| 6. 10, 10, 10, 10, 500 | Mean 108, median 10, p80 10. The median and p80 describe the typical value; one extreme drags the mean. |
| 7. Average of p99 across servers | A percentile of each server cannot be averaged into the percentile of all requests. Ask for the merged counts or the raw values and take p99 of those. |
| 8. L = lambda x W | L is the average number in the system, lambda the arrival rate and W the average time each stays. A truncated axis makes 102 against 98 look nine times apart when they are 1.04 times apart; check where the axis starts. |
