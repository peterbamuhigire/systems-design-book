---
title: "Monitoring and alerting for a mobile network's cell towers"
description: "Keep ten thousand readings a second and alert only on real faults. Compress, roll up, retain and alert without noise, then test it in a lab."
chapter: 64
part: 6
needs: [10]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-22
---

*Needs: Chapters [10](ch:10) (windows), 26 (queues) and 36 (time-series storage). You will meet: delta-of-delta timestamp, rollup, hold period, alert hysteresis. Time: about 1.5 hours to read, 1 hour for the lab.*

![A technician with a tool bag climbs a red-earth path to a fenced phone tower beside an orange generator hut on a hilltop. Far below in the valley, an operator in a small control room watches screens with charts.](../images/ch64-opening.svg)

**Opening picture.** The control room knows the tower only by its readings. It must be sure the fault is real before it sends someone up the hill.

## 64.1 The problem: Keep ten thousand readings a second and alert only on real faults

A mobile operator runs 5,000 cell towers, many on hilltops reached by a long drive. Each tower reports about 20 metrics every 10 seconds: cabinet temperature, battery voltage, generator fuel, traffic, dropped calls. The network operations centre must keep this history, draw charts over days or years, and raise an alert when a tower is about to fail, without waking engineers for noise.

That is 10,000 points a second, forever, and a stream of alerting decisions on noisy readings. The question: how can a network keep ten thousand readings a second for years and still alert only on real faults?

## 64.2 Learning goals: Compress, roll up, retain and alert without noise

By the end of this chapter you will be able to:

- compress a time series with delta-of-delta timestamps and values with exclusive-or (XOR);
- explain why readings stored as scaled integers compress far better than decimal floats;
- plan retention with raw points and rollups, and keep what alerts need;
- write alert rules with a hold period and hysteresis;
- pick the rollup a chart should read.

## 64.3 Core ideas: Delta-of-delta timestamps, XOR values, rollups and alert rules

**Delta-of-delta timestamp.** Readings arrive every 10 seconds, so the gap between timestamps barely changes. Storing the change in the gap costs one bit when it is zero and nine bits when the clock is off by a second.

**XOR values.** Consecutive readings are close. The XOR of their 64-bit patterns has long runs of zeros at both ends. Storing only the bits between them, and reusing the previous window when it fits, costs only a few bits when two readings have similar patterns. Decimal readings such as 38.3 have long, messy binary fractions, so the same readings stored as whole tenths (383) compress much better.

**Rollup.** Old raw points are replaced by per-window summaries (minimum, maximum, sum and count), which still draw averages and extremes. The maximum matters: an average hides short spikes.

This is drawn in Figure 64.1.

![A telephone tower sends 20 metrics, one reading of each every 10 seconds. They are kept in three tiers, drawn as bars on a line of 730 days that starts at zero. Raw points, one every 10 seconds, are kept for 7 days, a sliver at the start. Rollups of 5 minutes are kept for 90 days, and hourly rollups for 2 years. Each rollup keeps the minimum, maximum, sum and count of its window. In a 5-minute window with a 30-second power spike the average load is 46.4% but the maximum is 96.0%. Two bars give the space for 5,000 towers over two years: 883 GB if every raw point is kept and 33 GB with the three tiers.](../images/ch64-figure-64-1.svg)

**Figure 64.1.** Fine detail is kept for days and summaries for years. Each rollup keeps the maximum, so a short spike that the average hides can still be seen. Source: section 64.3 and the lab in section 64.7.

**Usage metrics.** A system you run needs four layers of numbers, from the outside in: traffic (how many requests), errors (how many failed), latency (how long they took) and business use (what customers did with it). A tax portal that counts only traffic cannot tell a busy filing day from one where every paid-tier filing fails. The same alert rules below apply to each layer.

*Alert rules.* Alerting on every high reading fires on noise and again on every wobble. Two devices fix that.

**Hold period.** How long a condition must last before it raises an alert (here, high for 5 minutes), so that noise is ignored.

**Alert hysteresis.** Clearing an alert only when the reading falls below a lower threshold than the one that raised it, so that one problem does not alert again and again.

*Takeaway.* Store readings as scaled integers with delta-of-delta times, keep rollups with their maxima for years, and alert only on conditions that last.

## 64.4 Worked example: A reading costs 8 bits as a whole number of tenths and 45 as a float

Timestamps 0, 10, 20, 31, 41 seconds, and two readings stored as floats and as tenths. Table 64.1 counts the bits.

**Table 64.1.** Bits stored for timestamps and readings

| Item | Stored as | Bits |
| --- | --- | --- |
| Gaps 10, 10, 11, 10 | changes 0, +1, −1 | 1, then 2 + 7, then 2 + 7 |
| 38.3 then 38.4, as floats | XOR: 19 leading zeros, 0 trailing | 45 meaningful bits |
| 383 then 384, as tenths | XOR: 12 leading zeros, 44 trailing | 8 meaningful bits |

The same reading costs about a sixth as many bits when it is stored as a whole number of tenths.

*Steps to check the table.*

1. The timestamps 0, 10, 20, 31, 41 give gaps 10, 10, 11, 10, so the changes in the gap are 0, +1 and −1.
2. A change of zero costs 1 bit; each non-zero change costs a 2-bit marker plus 7 bits of value, as the table shows.
3. For the readings, the XOR of the float patterns leaves 45 meaningful bits between its zero runs. The XOR of the whole tenths 383 and 384 leaves 8, so they need about a sixth as many. The few marker bits for each XOR value are not counted.

*Try it with.* Take the timestamps 0, 10, 20, 30, 40, 50. What are the changes in the gap, and how many bits does the table's rule give for them?

## 64.5 Trade-offs in practice: Raw retention, rollup windows, hold period and hysteresis gap

- *Raw retention.* Longer raw history helps investigations and costs storage linearly. Keep raw data longer when engineers often investigate old faults at full detail; choose short raw retention with rollups when only trends are needed for older data.
- *Rollup windows.* Finer windows draw better charts and cost more.
- *Hold period.* Longer holds mean fewer false alerts and later true ones. Choose a long hold when readings are noisy and a late alert is acceptable; choose a short hold when a fault such as a dead battery must be caught within minutes.
- *Hysteresis gap.* Wider gaps stop flapping and can keep a recovered tower in alert for longer.

## 64.6 Common mistakes: Four ways a monitoring system hides faults or cries wolf

- *Storing decimal readings as floats.* They compress poorly.
- *Rolling up with averages only.* Spikes disappear.
- *Alerting on single readings.* Noise pages engineers at night.
- *No alert for silence.* A tower that stops reporting looks perfectly healthy.

## 64.7 The lab: Compress, roll up and alert

*Goal.* Compress a day of one tower's temperature three ways and decode it; price two retention plans and look inside one 5-minute window; run three alert rules over a day in which a cooling fan fails.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch64_tower_monitoring/monitor_lab.py` in the companion repository. The encoder packs delta-of-delta times and XOR values bit by bit, and the decoder reverses it. Part B prices every stored point at 1.4 bytes. The fan failure leaves the temperature hovering just above the 70-degree threshold. Random choices use a fixed seed.

The heart of the simulation, the alert rules:

```python
def alerts(values, rule, high=70, low=66, hold=30):
    """'instant': alert whenever a reading is above `high`. 'sustained': only
    after `hold` readings in a row above it (5 minutes). 'hysteresis':
    sustained, and the alert clears only when readings fall below `low`.
    Returns (alerts raised before the fault, alerts raised after it, minutes
    from the fault to the first alert after it)."""
    firing, run, raised = False, 0, []
    for i, x in enumerate(values):
        run = run + 1 if x > high else 0
        if not firing:
            if (rule == "instant" and x > high) or (rule != "instant" and run >= hold):
                firing = True
                raised.append(i)
        else:
            clear = x < low if rule == "hysteresis" else x <= high
            if clear:
                firing = False
    before = sum(i < 5400 for i in raised)
    after = [i for i in raised if i >= 5400]
    return before, len(after), (after[0] - 5400) * 10 / 60 if after else None
```

*Steps.*

1. Run `python -m labs.ch64_tower_monitoring.monitor_lab`.
2. Compare bytes per point for the three encodings; compare the two retention plans and the spike's average and maximum; compare false alerts, alerts after the fault and delay for the three rules.
3. Raise the threshold and shorten the hold: `--high 72 --hold 12`.
4. Paper step: with the rollup sizes from step 2 (one point per 5 minutes, one per hour), choose which rollup a one-day chart, a 30-day chart and a one-year chart should read, so that each draws a few hundred to a few thousand points.

*Results to expect.* Table 64.2 gives the results (from the lab, default seed).

**Table 64.2.** Lab results: compression, retention and alerting

| Run | Result |
| --- | --- |
| Part A, degrees as floats | 54,741 bytes; 6.34 bytes a point |
| Part A, tenths as integers | 11,384 bytes; 1.32 bytes a point |
| Part A, random numbers | 71,590 bytes; 8.29 bytes a point; all decode exactly |
| Part B, raw for 2 years | 883 GB |
| Part B, raw 7 days, 5-minute 90 days, hourly 2 years | 33 GB |
| Part B, a 30 s spike | window average 46.4%; maximum 96.0% |
| Part C, instant | 7 false alerts; 296 alerts after the fault; first after 11.7 minutes |
| Part C, sustained | 0 false; 16 after; first after 30.7 minutes |
| Part C, hysteresis | 0 false; 2 after; first after 30.7 minutes |
| `--high 72 --hold 12` | instant: 645 alerts after the fault; sustained 20 and hysteresis 4, first after 327.5 minutes |

Whole tenths compress to about a byte a point; tiered retention keeps two years for a twenty-seventh of the space; and a hold plus hysteresis turns 303 pages into 2.

*When your result differs.* The readings and the fault use a fixed seed, so Table 64.2 must match exactly. If it differs, check that you left `--high` and `--hold` at their defaults; only the last row changes them.

*Limits of the lab.* The readings are generated from a smooth curve with noise, and the encoders are simplified versions of the real ones. The lab has no real tower data, no database and no paging system.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can count the bits for the worked example's timestamps.
- [ ] I can explain why random values do not compress, although their timestamps do.
- [ ] I can say why the instant rule alerts 296 times for one fault.

## 64.8 Exercises and review questions: Recall monitoring terms, count bits, extend the lab

The answers are under Chapter 64 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. How are timestamps and values encoded, and why does it work for monitoring data? Why do readings stored as scaled integers compress far better than decimal floats?
2. What does a rollup keep, and why the maximum?
3. What do a hold period and hysteresis each prevent?

*Apply*

4. A tower reports at 0, 10, 20, 32 and 42 seconds. Write the changes in the gaps and count the bits, using the sizes in Table 64.1 (one bit for a zero change, 2 + 7 bits otherwise).

*Extend the lab*

5. How many bytes do a day's timestamps take when the reporting clock is a second off on 0%, 2% and 20% of reports?
6. Use holds of 1, 5 and 15 minutes with hysteresis. How do false alerts, repeats and delay change?
7. How many points does a 30-day chart read from raw points, 5-minute rollups and hourly rollups?

*Diagnose*

8. A team sizes its storage at 1.4 bytes a point, as in the lab, but stores readings as decimal floats in degrees. The disk fills far faster than planned. Find the error.

*Interview question*

9. "Design monitoring and alerting for 5,000 cell towers reporting 20 metrics every 10 seconds."

*Write your own*

10. Take ten readings that someone records at a regular interval, such as a fridge temperature or a water level. Count the bits their timestamps need as changes in the gap. Then compute the mean and maximum, and write an alert rule with a hold time.

## 64.9 Design record: A decision record for tower monitoring

The artefact here is a decision record (template in Appendix A). Table 64.3 fills one from the lab results and the answer-key extensions.

**Table 64.3.** Decision record for tower monitoring

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Encoding | Delta-of-delta timestamps and XOR values, with readings stored as whole tenths | 1.32 bytes a point, against 6.34 as floats and 8.29 for random numbers (from the lab) | A reading cannot be scaled to a whole number |
| Retention | Raw points for 7 days, 5-minute rollups for 90 days, hourly rollups for 2 years | 33 GB, against 883 GB for raw points for 2 years (from the lab) | Investigations need raw points older than 7 days |
| Rollup contents | Minimum, maximum, sum and count | A 30-second spike to 96.0% shows as a window average of 46.4%; only the maximum shows it (from the lab) | Never for the maximum |
| Alert rule | A 5-minute hold with hysteresis, clearing below 66 | 0 false alerts and 2 after the fault, against 7 and 296 for the instant rule; the first alert comes 30.7 minutes after the fault (from the lab) | Engineers must hear of a fault sooner than that |
| Charts | Read the rollup that gives hundreds to thousands of points | A 30-day chart reads 720 hourly points, against 259,200 raw ones (from the answer-key extensions) | Charts need a finer window than the rollups keep |

Now do the same for your own system.

## 64.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Alert on silence: a tower that stops reporting must raise its own alert, or it looks healthy. Group alerts by site and region, and suppress the child alerts when a whole site is down, so that one lost power feed is one page. Towers buffer readings while the backhaul is down, so the store must accept late and out-of-order points and the rollups must be recomputed for the windows they touch. Count the distinct series before choosing a store, because every tower, metric and label adds one. Page for faults that need a person now and open a ticket for the rest. Rehearse a real fault, such as switching off a cooling fan, and time how long the alert takes to arrive.

*Review checklist.*

- Are readings stored as scaled integers, not decimal floats?
- Do rollups keep the minimum, maximum, sum and count?
- Does every alert rule have a hold period and hysteresis?
- Is there an alert for a tower that stops reporting?
- Are child alerts suppressed when a whole site is down?
- Does the store accept late and out-of-order points?

*Failure stories.* The lab's instant rule raised 296 alerts after one fan failure, because the temperature hovered just above the threshold (from the lab, default seed). Source: the lab, not an outside incident.

*Further reading.* Tuomas Pelkonen and others, "Gorilla: A Fast, Scalable, In-Memory Time Series Database", PVLDB 8(12), 2015 (the timestamp and value encodings). Betsy Beyer and others (eds.), *Site Reliability Engineering*, O'Reilly, 2016, chapter 6 (alerting on symptoms). [Chapter 36](ch:36) covers time-series storage.

## 64.11 Summary: Store readings as scaled integers, keep rollups for years and alert on sustained conditions

- Delta-of-delta timestamps and XOR values shrink regular, slowly changing series to about a byte a point; store readings as scaled integers.
- Keep raw points for days and min/max/sum/count rollups for years.
- Alert on sustained conditions, with hysteresis, and alert on silence too.

Further reading: Tuomas Pelkonen and others, "Gorilla: A Fast, Scalable, In-Memory Time Series Database", PVLDB 8(12), 2015. Betsy Beyer, Chris Jones, Jennifer Petoff and Niall Murphy (eds.), *Site Reliability Engineering*, O'Reilly, 2016, chapter 6, "Monitoring Distributed Systems".
