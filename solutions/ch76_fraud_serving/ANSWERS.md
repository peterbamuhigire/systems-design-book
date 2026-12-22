# Chapter 76 answer key: Serving at scale

## Lab steps

- **Step 2.** The network's busiest hour has 404 checks for 3,240 customers; scaled to 30 million customers that is 1,039 checks a second. With 1.5 ms of fixed work per call and 0.1 ms per request: 2 cores carry an offered load of 82.9% and a p99 latency of 11.2 ms; 3 cores 55.3% and 3.5 ms; 4 cores 41.4% and 2.5 ms; 6 and 8 cores 27.6% and 20.7%, both 1.6 ms (the service time itself). Latency rises steeply as load approaches 100%, so plan for the busiest hour with headroom, not the average.
- **Step 3.** On 2 cores, batching up to 8 requests a call and waiting at most 2 ms for them cuts the offered load from 82.9% to 30.5%, the mean latency from 3.4 to 3.2 ms and the p99 from 11.2 to 4.1 ms: the fixed per-call work is shared. Allowing 32 a call changes nothing at this rate (batches rarely fill in 2 ms). Waiting up to 10 ms lowers the load to 12.0% but raises the mean to 8.2 ms and the p99 to 13.1 ms: the wait itself becomes the latency.
- **Step 4.** At the float model's threshold 0.030 on days 30 to 44: 8-bit weights change 10 decisions (96 caught, 289 honest flagged, cost 273,900 against 234,800); 8-bit weights and inputs, each input scaled by its largest training value, change 13 (97 caught, 293 honest flagged, cost 241,300).
- **Step 5.** With `--customers 60000000 --input-range p99`: 2,078 checks a second; 2 and 3 cores are overloaded (offered load 165.9% and 110.6%; p99 19,577 ms and 3,149 ms, as the queue grows without limit), 4 cores reach 83.0% and 5.9 ms; batching 8 within 2 ms on 2 cores brings the load to 41.2% and the p99 to 4.2 ms. Scaling inputs by their 99th percentile changes 85 decisions: 77 frauds caught, cost 817,600.

## Recall

1. From the busiest period's request rate times the work per request, plus headroom so that the offered load stays well below 100%, plus redundancy for a failed machine; check the tail latency at that load, not only the average.
2. Batching shares fixed per-call work (parsing, feature fetches, model set-up) across requests, raising throughput per core; the price is the time a request waits for the batch, so cap the wait.
3. Quantization stores weights (and perhaps inputs) as small integers with a scale; it shrinks the model and speeds arithmetic but rounds every value, so check how many decisions change at the operating threshold, not just the average error.

## Apply

4. Two cores at 82.9% means 165.8% of one core's capacity is needed, so 5 cores carry 165.8 ÷ 5 = 33.2%. The load falls in proportion to the number of cores: 165.8 ÷ 6 = 27.6% and 165.8 ÷ 8 = 20.7%, the 6-core and 8-core rows. Past about 6 cores the p99 stops improving (1.6 ms, the service time), so more cores only add cost.

## Extend the lab

5. Measured with `python -m solutions.ch76_fraud_serving.extensions`, for a p99 of at most 5 ms: at the busiest hour, 3 cores one request at a time or 1 core with batches of 8 within 2 ms; at twice that traffic, 5 cores or 1; at three times, 6 cores or 2.
6. Measured: the 8-bit model with 99th-percentile ranges, given its own threshold (0.0147), costs 725,300 (86 caught, 444 honest flagged): far worse than the float model's 234,800. A new threshold cannot restore information that clipping destroyed.
7. Measured: with 99th-percentile ranges, swap_24h is clipped for 34 of the 103 test frauds, new_device for 22, amount against usual for 7 and log amount for 1. The rare binary flags that matter most sit beyond the 99th percentile of their feature, so a percentile range flattens exactly the evidence of fraud. Ranges for quantization must cover the values that matter, not most values.

## Diagnose

8. The busiest hour sets the load, not the daily average, and a queue grows sharply as offered load nears 100%, so p99 latency fails long before the cores are full. Size from the peak with headroom and N+1 redundancy, and check p99 under a load test.

## Interview question

9. Size from the peak (seasonal peaks, salary days, holidays) with headroom and N+1 redundancy, and verify p99 latency under load tests. Reduce per-request cost first: cache features, batch requests with a small wait cap, keep the model small (a linear model or small trees often suffice). Scale horizontally behind a load balancer with autoscaling on queue length and latency, not CPU alone. If quantizing, compare decisions at the operating threshold on recent traffic in shadow mode before switching, and choose ranges that keep rare, strong signals intact.

## Write your own

10. A good answer contains: (a) the busiest hour's count and the two timings; (b) the offered load for each number of workers, one request a trip and in batches; (c) a cap on the wait and a plan for a worker who is absent.

    Sample: 40 prescriptions come in the busiest hour; a trip to the store takes 2 minutes and each prescription 0.5. One at a time, the work is 40 × 2.5 = 100 minutes: 167% for one worker, 83% for two and 56% for three. Four to a trip, it is 10 × 2 + 40 × 0.5 = 40 minutes: 67% for one worker and 33% for two. Choose two workers and up to four prescriptions a trip, and leave after 5 minutes even with fewer. If one worker is absent, the other can still cope.

    The common mistake is to divide the whole day's work by the whole day's hours, which hides the busiest hour.
