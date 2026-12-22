# Chapter 13 answer key: Horizontal vs vertical scaling

Code for step 6 and exercise 5 is in `scheduled.py`; run `python -m solutions.ch13_scaling.scheduled`.

## Lab steps

- **Step 2.** n = ceil(3000 / (250 × 0.75)) + 1 = 16 + 1 = 17 machines; 17 × 24 = 408 units.
- **Step 3.** At 16:55 the autoscaler sizes the fleet for 1,500 tx/s: ceil(1500 / 187.5) + 1 = 9 machines, 2,250 tx/s of capacity. At 17:00 load jumps to 3,000. The 17:00 decision asks for 8 more, which start serving at 17:10, so the fleet is overloaded from 17:00 to 17:09: 10 minutes, at a worst utilisation of 3000 / 2250 = 133%.
- **Step 4.** With `--boot-min 2` the overload lasts 2 minutes; with `--boot-min 5`, 5 minutes. The overload is exactly the boot time, because a decision falls at the very moment of the jump. If the jump came just after a decision, the wait for the next one would be added.
- **Step 5.** With `--target-util 0.6` the overload still lasts 10 minutes and cost rises to 235 units. Running cooler adds headroom (worst utilisation 109% instead of 133%), but a fleet sized at 60% for 1,500 tx/s cannot carry 3,000. A step change needs capacity added before it.
- **Step 6.** Predicted answer, checked in exercise 5: requesting 17 machines at 16:45 (ready at 16:55) and keeping them until 17:30 removes the overload completely: 0 minutes overloaded, worst utilisation 71%, for 196 units instead of 194.

## Recall

1. 1 / 25 = 4%.
2. ceil(8000 / (400 × 0.7)) + 1 = ceil(28.6) + 1 = 30 machines.
3. The measurement interval (up to 5 minutes here) and the boot time (10 minutes here). The decision itself is quick.

## Apply

4. ceil(5000 / (250 × 0.8)) + 1 = 25 + 1 = 26 machines. At a 60% target: ceil(5000 / 150) + 1 = 34 + 1 = 35 machines. The common wrong answer is to leave out the spare, or to divide by the capacity without the utilisation target, which gives 20 and an overloaded fleet.

## Extend the lab

5. Run `python -m solutions.ch13_scaling.scheduled`: reactive only costs 194 units and is overloaded 10 minutes; adding the 16:45 schedule costs 196 and removes the overload (worst utilisation 71%). The schedule adds about 1% to the cost and removes the 10-minute gap, as the boot time is spent before the jump.
6. The fixed fleet of 17 drops to 16: at 3,000 tx/s that is 3000 / 4000 = 75% utilisation, still fine, because the spare was planned. The autoscaling fleet at 17:30 runs 17 machines sized at 75%; losing one leaves 16, also 75%, and the autoscaler replaces it within the boot time.
7. Measured with `python -m solutions.ch13_scaling.cooldown`: with no cooldown and with a 15-minute cooldown the autoscaler takes 22 actions either way, costs 194 machine-hours and is overloaded for 10 minutes. On this smooth load curve there is no flapping to suppress, so the cooldown changes nothing. A cooldown earns its keep only when the load is noisy enough to cross the scale-in threshold and back within a few minutes; add noise to `load_at` to see it matter.
8. The database caps the whole system at 2,500 tx/s: above that, adding front-end machines adds nothing (Chapter 1's bottleneck). At 17:00 the platform is overloaded whatever the fleet does, until the database tier is scaled (Chapter 18).

## Diagnose

9. The sum plans for 100% utilisation, so queues grow without limit, and one failure leaves 11 machines facing 3,000 tx/s. It ignores the target utilisation (75%) and the spare. Right size: 3,000 / (250 × 0.75) = 16, plus one spare = 17 machines, as in the worked example.

## Interview question

10. Plan for the first three days of term at ten times normal load: scheduled scale-out the evening before, sized with n = ceil(peak / (c × u)) + 1 and one extra spare for the first morning; reactive autoscaling on top for surprises; a load test at the planned peak a week before. Make sure the database and the mobile-money integrations can take the peak too, or queue payments (Chapter 9). If a machine fails on the first morning, the spare absorbs it and the autoscaler replaces it within its boot time.

## Write your own

11. A good answer uses the peak hour, applies the target utilisation before rounding up, and adds the spare after rounding.

    Sample: 90 customers arrive in the busiest hour, one attendant serves 20 an hour and the target is 75%. The kiosk needs 90 / (20 × 0.75) = 6 attendants, plus 1 spare: 7. If one leaves, 1/7 = 14% of the service goes, and the other six are exactly at the target. The rest of the day may need only two or three, which is the case for scheduled scaling.

    The common mistake is to divide by the full rate, 90 / 20 = 4.5, and call 5 attendants enough. They would be busy 90% of the time, and the queue would be long.
