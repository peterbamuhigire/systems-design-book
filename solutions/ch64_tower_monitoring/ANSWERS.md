# Chapter 64 answer key: Monitoring a mobile network's cell towers

## Lab steps

- **Step 2.** A day of one tower's temperature every 10 s (8,640 points, 138,240 bytes as raw 8-byte timestamps and 8-byte floats) encodes to 54,741 bytes (6.34 bytes a point) when values are stored as floats in degrees, and to 11,384 bytes (1.32 bytes a point) when the same readings are stored as whole tenths of a degree; random numbers take 71,590 bytes (8.29 bytes a point). All three decode exactly. For 5,000 towers × 20 metrics at 1.4 bytes a point, keeping raw points for 2 years takes 883 GB; raw for 7 days, 5-minute rollups for 90 days and hourly rollups for 2 years takes 33 GB. A 30-second spike to 96% in a 5-minute window averages 46.4%, so only the window's maximum shows it. With a 70-degree threshold and a fan failure at 15:00 that leaves the temperature hovering just above it, alerting on every high reading raises 7 false alerts before the fault and 296 alerts after it (first 11.7 minutes after the failure); requiring 5 minutes of high readings raises no false alerts and 16 after the fault (first after 30.7 minutes); adding hysteresis (clear only below 66) raises 2.
- **Step 3.** With `--high 72 --hold 12`: no false alerts by any rule; instant alerts flap 645 times; a 2-minute sustained rule fires 20 times, first 327.5 minutes after the failure, because the temperature only sometimes holds above 72; hysteresis cuts that to 4.
- **Step 4.** Paper step. A one-day chart at 10-second raw points reads 8,640 points, so draw it from 5-minute rollups (288 points); a 30-day chart reads 8,640 five-minute points or 720 hourly ones, so use hourly; a one-year chart would read 8,760 hourly points, so use a daily rollup built from the hourly ones (365 points) if the store keeps one, or hourly if it does not.

## Recall

1. Timestamps are stored as the change in the gap between readings (usually 0, one bit); values as the XOR with the previous value, storing only the bits that differ. Slowly changing, regularly sampled series shrink to about a byte a point. A decimal float such as 38.4 has a long, ragged bit pattern, so each XOR with the last reading leaves many meaningful bits (45 in the worked example); the whole number 384 changes only a few low bits (8), which is why scaled integers compress almost five times better.
2. A rollup keeps, per series and window, the minimum, maximum, sum and count, so averages and extremes can still be drawn; old raw points can then be deleted.
3. A sustained rule requires the condition to hold for a period before alerting, which ignores noise; hysteresis clears an alert only below a lower threshold, which stops one problem from alerting again and again.

## Apply

4. The gaps are 10, 10, 12 and 10, so the changes in the gap are 0, +2 and −2. The zero costs 1 bit and each of the others 2 + 7 = 9 bits, so the timestamps after the first two cost 1 + 9 + 9 = 19 bits, against 3 × 64 = 192 bits for three raw 8-byte timestamps. One late report costs two 9-bit changes, which is why regular reporting is worth keeping.

## Extend the lab

5. Measured with `python -m solutions.ch64_tower_monitoring.extensions`: with values all equal, a day's timestamps take 2,177 bytes when the reporting clock is always exact, 2,551 bytes when it is a second off on 2% of reports, and 5,062 bytes at 20%. Regular reporting is worth keeping.
6. Measured, with hysteresis: holding 1, 5 and 15 minutes gives no false alerts and 3, 2 and 1 alerts after the fault, first after 18.5, 30.7 and 482.5 minutes. The longer the hold, the later the alert; for a slowly overheating tower, a few minutes is a fair middle.
7. Measured: a 30-day chart of one metric reads 259,200 raw points, 8,640 five-minute rollups or 720 hourly rollups; dashboards should pick the rollup that gives a few hundred to a few thousand points.

## Diagnose

8. The 1.4 bytes a point holds only when readings are stored as whole tenths (1.32 bytes a point). As decimal floats the same readings take 6.34 bytes a point (step 2), about 4.8 times as much, because each XOR leaves many meaningful bits. Scale readings to integers before compressing, or plan storage at the float figure.

## Interview question

9. Towers (or their controllers) push metrics every 10 s to regional collectors that batch and forward them to a time-series store partitioned by tower and time. The store compresses each series with delta-of-delta timestamps and XOR values, keeps raw points for days and min/max/sum/count rollups for months and years. An alerting service evaluates rules over a sliding window, with hold periods and hysteresis, groups alerts by site and region, and suppresses child alerts when a whole site is down (power or backhaul). Dashboards query rollups chosen by time range; a missing-data alert catches towers that stop reporting.

## Write your own

10. A good answer contains: (a) ten readings with their times, and one bit for each zero change in the gap; (b) the mean and the maximum, and what the mean hides; (c) a threshold, a hold time and the result of the rule on the ten readings.

Sample: a vaccine fridge is read every 30 minutes: 4, 4, 5, 4, 9, 4, 5, 4, 4, 5 °C. Ten times give nine equal gaps and eight changes of zero, so 8 bits after the first two times. The mean is 4.8 °C and the maximum is 9 °C, which the mean hides. The rule "above 8 °C for two readings in a row" does not fire, because the door was open for one reading only.

The common mistake is to alert on a single reading. One open door then wakes someone at night, and after a few such nights nobody answers.
