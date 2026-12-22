---
title: "Serving at scale"
description: "A service that is fine at the average can be slow at the peak. Size a service, batch its calls and shrink its model with care, then test it in a lab."
chapter: 76
part: 7
needs: [66, 67, 68, 69, 70, 71, 72, 73, 74, 75]
read_minutes: 60
lab_minutes: 60
updated: 2026-12-22
---

*Needs: Chapters [66](ch:66) to [75](ch:75). You will meet: offered load, micro-batching, quantisation. Time: about 1 hour to read, 1 hour for the lab.*

![Two views of the same small ferry at the end of the same wooden jetty on a lake. On the left, under a high noon sun, a packed queue fills the jetty. On the right, with the sun low over the hills, the jetty is empty.](../images/ch76-opening.svg)

**Opening picture.** The ferry stands for a service. Sized for the average hour, it is idle in the evening and leaves a crowd waiting at noon.

## 76.1 The problem: A service that is fine at the average can be slow at the peak

The lab network has 3,240 customers (3,200 ordinary ones and 40 mule accounts); the real service has millions, and its busiest hour sets the bill. The team must decide how many machines the fraud check needs, whether to score requests one at a time or in batches, and whether a smaller, 8-bit version of the model is safe to run. Each choice trades cost against latency or accuracy, and each can be measured before it reaches customers. The question: how many machines does the check need at the busiest hour, and can batching and an 8-bit model cut that safely?

## 76.2 Learning goals: Size a service, batch its calls and shrink its model with care

By the end of this chapter you will be able to:

- size a service from its peak request rate and the work per request;
- explain why latency rises steeply as load nears capacity;
- use micro-batching to share fixed per-call work, and cap the wait it adds;
- quantise a model to 8-bit integers and count the decisions that change;
- choose quantisation ranges that keep rare, strong signals.

## 76.3 Core ideas: Capacity from the peak, micro-batching, quantisation and rare signals

*Capacity from the peak.* Requests per second at the busiest time, times the work per request, divided by what one core can do, gives the share of the cores kept busy. The tail latency climbs steeply as that share nears 100%. Plan for the peak with headroom, plus a spare for a failed machine.

**Offered load.** The work that arrives in a period divided by the work the cores can do in it; near 100% the queue grows quickly, and above it the queue grows without limit.

**Micro-batching.** Scoring several waiting requests in one call, with a cap on how long the first one waits, so that they share the fixed cost of the call. Parsing, fetching features and setting up the model are paid once per call, not once per request. A request may wait for company, so batching needs a cap on the wait.

This is drawn in Figure 76.1.

![An example with 3 requests. Scored one call each, every call pays 1.5 ms of fixed work and 0.1 ms for its request, 4.8 ms in all. Held in a queue until 8 have arrived or 2 ms have passed, the 3 go in one call that pays the fixed work once, 1.8 ms in all. In the lab, on 2 cores at 1,039 checks a second, the load falls from 82.9% to 30.5% and the 99th-percentile latency from 11.2 to 4.1 ms.](../images/ch76-figure-76-1.svg)

**Figure 76.1.** Waiting up to a short window lets requests share the fixed cost of one model call. The upper part is an example with three requests; the loads are from the lab. Source: lab ch76_fraud_serving, `python -m labs.ch76_fraud_serving.serving_lab`, default seed.

**Quantisation.** Storing weights, and perhaps inputs, as 8-bit integers with a scale makes a model four times smaller than 32-bit floats and lets it use faster integer arithmetic. Each value is rounded, and values outside the chosen range are clipped; what matters is how many decisions change at the operating threshold.

*Ranges and rare signals.* A range that covers 99% of values sounds safe, but in fraud the 1% beyond it holds the evidence. A subscriber identity module (SIM) swap or a new device is rare by nature.

*Takeaway.* Size from the peak with headroom and a spare, batch with a cap on the wait, and judge quantisation by the decisions it changes at the threshold, not by the range it covers.

## 76.4 Worked example: Two cores are enough on paper and comfortable only with batching

The busiest hour of the lab network has 404 checks. Scaled to 30 million customers that is 404 × 30,000,000 / 3,240 / 3,600, about 1,039 checks a second. Each call costs 1.5 ms of fixed work plus 0.1 ms per request. Table 76.1 gives the result:

**Table 76.1.** Offered load and p99 latency by core count and batching

| Plan | Offered load | p99 latency |
| --- | --- | --- |
| 2 cores, one request a call | 82.9% | 11.2 ms |
| 3 cores, one request a call | 55.3% | 3.5 ms |
| 4 cores, one request a call | 41.4% | 2.5 ms |
| 2 cores, up to 8 a call within 2 ms | 30.5% | 4.1 ms |

Two cores are enough on paper but slow at the tail; batching makes them comfortable.

*Steps to check the table.*

1. Take the busiest hour: 404 checks, scaled by 30,000,000 / 3,240 and divided by 3,600 seconds, about 1,039 a second.
2. One call costs 1.5 + 0.1 = 1.6 ms, so 1,039 × 1.6 = 1,662 ms of work each second.
3. Divide by what 2 cores can do, 2,000 ms: 1,662 / 2,000 is about 83.1%. The table's 82.9% is measured on simulated random arrivals, which came to slightly fewer checks.

*Try it with.* At 1,039 checks a second and 1.6 ms a call, what offered load do 4 cores carry? Compare it with the table.

## 76.5 Trade-offs in practice: Headroom, batch size, smaller models, scale up or out

- *Headroom against cost.* Spare capacity absorbs peaks and failures; it costs money every hour it is idle. Choose more headroom when a missed payment is costly or a machine can fail at the peak; choose less when traffic is steady and a short slowdown is cheap.
- *Batch size and wait.* Bigger batches save more work at high traffic; the wait cap bounds what a request pays at low traffic. Batch the calls when traffic is heavy and the fixed cost of a call is large; choose single calls when traffic is light or latency is tight.
- *Smaller models.* Quantisation saves memory and time; it must be checked at the threshold, on recent traffic, in shadow ([Chapter 74](ch:74)).
- *Scale up or out.* Bigger machines are simple; more machines add resilience and need load balancing.

## 76.6 Common mistakes: Five ways to size or shrink a service wrongly

- *Sizing from the average.* The busiest hour, salary days and holidays decide.
- *Reading utilisation without latency.* At 80% the tail can already be several times the service time.
- *Batching without a wait cap.* At quiet times requests wait for company that never comes.
- *Judging quantisation by average error.* Count changed decisions at the threshold.
- *Percentile ranges for rare flags.* They clip exactly the values that mark fraud.

## 76.7 The lab: Size the service, batch the calls, shrink the model

*Goal.* Size the fraud check for a national service, compare plain and batched serving, and measure what 8-bit quantisation does to decisions.

*Setup.* Python 3.11 or later, standard library only. The lab is `labs/ch76_fraud_serving/serving_lab.py`. Requests arrive at random (Poisson) at the peak rate for 30 simulated seconds and share one queue in front of the cores. The cost per call (1.5 ms fixed, 0.1 ms per request) is an assumption, not a measurement. Part C quantises the [Chapter 67](ch:67) model and scores days 30 to 44 at its threshold, 0.030.

The serving simulation:

```python
def simulate(rate, cores, batch=1, wait_ms=0.0, per_call_ms=1.5, per_item_ms=0.1,
             seconds=30, seed=76):
    """Poisson arrivals at `rate` per second to `cores` workers sharing one
    queue. A free worker takes up to `batch` waiting requests; if fewer are
    waiting it holds the oldest for at most `wait_ms` for more to arrive.
    A call costs `per_call_ms` plus `per_item_ms` per request.
    Returns latencies in ms (queueing + batching + service) and the offered
    load: work divided by what the cores can do while requests arrive. Above
    100% the queue grows without limit."""
    rng = random.Random(seed)
    arrivals, t = [], 0.0
    while t < seconds * 1000:
        t += rng.expovariate(rate / 1000)
        arrivals.append(t)
    free = [0.0] * cores                    # time each worker becomes free (a heap)
    heapq.heapify(free)
    lat, busy, i, n = [], 0.0, 0, len(arrivals)
    while i < n:
        ready = max(heapq.heappop(free), arrivals[i])
        # start when the batch is full or the oldest request has waited wait_ms, never
        # before ready
        full = arrivals[i + batch - 1] if i + batch - 1 < n else float("inf")
        start = max(ready, min(full, arrivals[i] + wait_ms)) if batch > 1 else ready
        j = i + 1
        while j < n and j - i < batch and arrivals[j] <= start:
            j += 1
        service = per_call_ms + per_item_ms * (j - i)
        done = start + service
        busy += service
        lat.extend(done - a for a in arrivals[i:j])
        heapq.heappush(free, done)
        i = j
    return lat, busy / (cores * arrivals[-1])
```

*Steps.*

1. Run `python -m labs.ch76_fraud_serving.serving_lab`.
2. Part A: read the peak rate, and the offered load and p99 latency for 2 to 8 cores.
3. Part B: compare one request a call with batches, and with a long wait.
4. Part C: count the decisions each 8-bit version changes, and their cost.
5. Double the customers and use percentile ranges: `--customers 60000000 --input-range p99`.

*Results to expect.* Table 76.2 gives the results (from the lab, default seed).

**Table 76.2.** Lab results: capacity, batching and an 8-bit model

| Run | Result |
| --- | --- |
| Part A | 1,039 checks a second; 2 / 3 / 4 / 6 / 8 cores: load 82.9% / 55.3% / 41.4% / 27.6% / 20.7%; p99 11.2 / 3.5 / 2.5 / 1.6 / 1.6 ms |
| Part B, 2 cores | one a call: p99 11.2 ms; up to 8 or 32 within 2 ms: load 30.5%, p99 4.1 ms; up to 32 within 10 ms: load 12.0%, mean 8.2 ms, p99 13.1 ms |
| Part C, 8-bit weights | 10 decisions changed; 96 caught, 289 honest flagged; cost 273,900 (float 234,800) |
| Part C, 8-bit weights and inputs, largest-value ranges | 13 changed; 97 caught, 293 honest flagged; cost 241,300 |
| `--customers 60000000 --input-range p99` | 2,078 a second; 2 and 3 cores overloaded (load 165.9%, 110.6%); 4 cores 83.0%, p99 5.9 ms; batching on 2 cores 41.2%, 4.2 ms; 99th-percentile ranges change 85 decisions, cost 817,600 |

Latency stays near the service time until the load is high, then climbs fast; batching cuts the work per request by more than half. An 8-bit model with ranges that cover every training value changes about a dozen of 54,246 decisions; ranges cut at the 99th percentile change 85 and more than triple the cost.

The same run is charted in Figure 76.2, with one bar for each number of cores; a bar's length is the offered load in %.

![Five bars from zero to 100% give the offered load at 1,039 checks a second: 82.9% on 2 cores, 55.3% on 3 cores, 41.4% on 4 cores, 27.6% on 6 cores, 20.7% on 8 cores. Under each bar stand its cores and the 99th-percentile latency: 11.2, 3.5, 2.5, 1.6, 1.6 ms. The load on 2 cores is marked as the highest.](../images/ch76-figure-76-2.svg)

**Figure 76.2.** Load falls from 82.9% on 2 cores to 41.4% on 4 and 20.7% on 8. The slowest 1% of checks gain most from the first extra cores and little after that. Source: lab ch76_fraud_serving, `python -m labs.ch76_fraud_serving.serving_lab`, default seed.

*When your result differs.* Arrivals use `seed=76` and the model is Chapter 67's, so Table 76.2 must match exactly. If it differs, check that the cost per call is still 1.5 ms plus 0.1 ms per request; if only the last row differs, check `--customers 60000000 --input-range p99`.

*Limits of the lab.* The cost per call and the random arrivals are assumptions, and each core serves one call at a time. The lab has no network, no retries, no failed machine and no real 8-bit arithmetic to time.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can say why 2 cores have a p99 of 11.2 ms although the service time is 1.6 ms.
- [ ] I can say why a 10 ms batching wait raised latency.
- [ ] I can say which features the 99th-percentile ranges clipped, and why that matters.

## 76.8 Exercises and review questions: Recall the ideas, size a service, extend the lab

The answers are under Chapter 76 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. How do you work out how many cores a service needs?
2. What does micro-batching save, and what does it cost?
3. What does quantisation change in a model, and how should you check it?

*Apply*

4. At 1,039 checks a second, 2 cores carry an offered load of 82.9%. What load would 5 cores carry, and what does that tell you about the 6-core and 8-core rows of Table 76.2?

*Extend the lab*

5. Find the fewest cores that keep the p99 at or below 5 ms at 1, 2 and 3 times the busiest hour, with and without batches of 8 within 2 ms.
6. Give the 8-bit model with 99th-percentile ranges its own threshold. Does that recover the cost?
7. With 99th-percentile ranges, count for each feature how many frauds have it clipped.

*Diagnose*

8. A team sizes the fraud service from the average checks a second over the day and plans to run it at 95% offered load. Find the error.

*Interview question*

9. "The fraud service must handle five times today's traffic next year at the same latency. How do you plan it?"

*Write your own*

10. Time a job you can watch, such as fetching medicines at a clinic: the fixed minutes a trip and the minutes an item. For the busiest hour, work out the offered load with one, two and three workers. Then serve several requests a trip, cap the wait, and choose.

## 76.9 Design record: A decision record for serving at scale

The artefact here is a decision record (template in Appendix A). Table 76.3 fills one from the lab results and the answer-key extensions.

**Table 76.3.** Decision record for serving at scale

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Capacity | Size for the busiest hour with headroom: 3 cores, one request a call | 2 cores carried 82.9% load with p99 11.2 ms; 3 cores 55.3% and 3.5 ms (from the lab) | Traffic grows; at 60,000,000 customers (2,078 checks a second) 2 and 3 cores were overloaded and 4 cores reached 83.0% (from the lab) |
| Batching | Up to 8 requests within a 2 ms wait | On 2 cores the load fell to 30.5% and the p99 to 4.1 ms; a 10 ms wait raised the p99 to 13.1 ms (from the lab) | Quiet-hour latency matters more than cost |
| Quantisation | 8-bit weights and inputs with largest-value ranges, switched on only after a shadow check at the threshold | 13 of 54,246 decisions changed; cost 241,300 against 234,800 for the float model (from the lab) | A feature is added or the threshold moves |
| Ranges | Cover every training value, never a percentile | 99th-percentile ranges changed 85 decisions and cost 817,600; swap\_24h was clipped for 34 of 103 frauds (from the lab and the answer-key extensions) | Training data holds values beyond today's largest |

Now do the same for your own system.

## 76.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Real traffic is bursty, not smooth: salary days, holidays and retries after an outage arrive together, and a retry storm can lift the load above 100% within seconds. Autoscaling reacts in minutes, so keep headroom for the burst and scale on queue length and latency, not on processor use alone. The cost per call in the lab is an assumption; measure it on the real hardware, with real feature fetches, before sizing anything. Record the quantisation check, the ranges chosen and the decisions changed in the runs log, and promote the smaller model only through the promotion check ([Chapter 71](ch:71)) and a shadow run ([Chapter 74](ch:74)).

*Review checklist.*

- Is the service sized from the busiest hour, with headroom and a spare machine?
- Is the p99 latency measured at that load, not only the average?
- Does batching have a cap on the wait, and is the quiet-hour latency checked?
- Is the cost per call measured, not assumed?
- Are quantisation ranges set to cover rare, strong values?
- Are decisions changed at the threshold counted on recent traffic, in shadow, before switching?

*Failure stories.* In the lab, 2 cores ran at 82.9% offered load and the p99 latency was 11.2 ms, although the service time is 1.6 ms. Quantising with 99th-percentile ranges clipped swap\_24h for 34 of 103 frauds and more than tripled the cost (from the lab, default seed). Source: the lab, not an outside incident.

*Last checked.* December 2026. The authors, titles and years of both readings were checked.

*Further reading.* Mor Harchol-Balter, the 2013 Cambridge University Press book on queueing theory applied to computer systems. Benoit Jacob and others, "Quantization and Training of Neural Networks for Efficient Integer-Arithmetic-Only Inference", CVPR 2018.

## 76.11 Summary: Size from the peak, batch with a cap and quantise without clipping the evidence

- Size from the peak with headroom and redundancy, and check the tail latency at that load.
- Batch to share fixed work, with a cap on the wait.
- Quantise with ranges that keep rare signals, and count changed decisions at the threshold before switching.
