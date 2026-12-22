---
title: "Horizontal vs vertical scaling"
description: "Salary day doubles the load in one minute. Size a fleet, compute blast radius and compare three designs, then test it in a lab you run yourself."
chapter: 13
part: 2
needs: [1, 2]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter 1](ch:1) (capacity and bottlenecks) and [Chapter 2](ch:2) (latency rises steeply near full utilisation). You will meet: vertical scaling, horizontal scaling, blast radius, fleet sizing, autoscaling, scheduled scaling. Time: about 1.5 hours to read, 1 hour for the lab.*

![In a market yard an old lorry stands under a load of sacks far too high for it. Beside it is a line of equal handcarts, each with the same two sacks. A worker pushes one more cart up to the end of the line.](../images/ch13-opening.svg)

**Opening picture.** One lorry can carry only so much. Small carts can join one at a time as the load grows, and so can servers.

## 13.1 The problem: Salary day doubles the load in one minute

A mobile-money platform handles about 300 transactions a second at night and 1,500 through a normal afternoon. On salary day, at 17:00, employers' payroll runs land in millions of wallets at once, and load doubles to 3,000 a second within a minute.

The team has three options. Buy one machine big enough for 17:00 and let it idle the rest of the day. Run a fleet of small machines sized for the peak. Or run a fleet that grows and shrinks with the load. Each costs a different amount, survives failures differently, and copes differently with a sudden spike. This chapter measures all three. The question: which of the three options costs least and survives best?

## 13.2 Learning goals: Size a fleet, compute blast radius and compare three designs

By the end of this chapter you will be able to:

- define vertical and horizontal scaling and name the limits of each;
- explain why larger machines usually cost more per unit of capacity;
- compute the blast radius of a fleet;
- compute the size of a fleet for a peak with a utilisation target and one spare machine;
- explain how a reactive autoscaler works and why boot time matters;
- compare cost, overload and failure impact for the three designs.

## 13.3 Core ideas: Fleets are sized for the peak, and autoscalers lag by the boot time

**Vertical scaling.** Also called scaling up, it means a bigger machine: more cores, memory and disk. It needs no change to the software, and it avoids the coordination costs of [Chapter 1](ch:1). Its limits: the biggest machine on sale, a price that rises faster than capacity near the top of the range, and a single machine whose failure takes everything down.

**Horizontal scaling.** Also called scaling out, it means more machines behind a balancer that shares requests among them ([Chapter 16](ch:16)). Capacity grows in small steps and the failure of one machine removes only a slice. It works best when servers are stateless: any server can handle any request because the state lives in a shared database or cache.

**Blast radius** is the share of capacity or users affected when one component fails. One machine: 100%. A fleet of n identical machines: 1/n.

**Fleet sizing.** [Chapter 2](ch:2) showed that latency rises steeply as utilisation approaches 100%, so fleets are sized to run below a target utilisation u at peak. With peak load L, per-machine capacity c and one spare (N + 1):

$$
n = \left\lceil \frac{L}{c \, u} \right\rceil + 1
$$

**Autoscaling.** A reactive autoscaler measures load every few minutes, computes the machines it needs with the same formula, and asks for more or releases some. Three delays stand between a spike and new capacity: the measurement interval, the decision, and the time a new machine takes to boot and pass health checks (often 2 to 10 minutes). During those minutes, the existing machines carry the spike alone.

**Scheduled scaling.** Predictable spikes need it. Salary day at 17:00 is on the calendar, and adding machines at 16:45 avoids the gap that reactive scaling cannot.

Figure 13.1 shows the loop that a reactive autoscaler repeats, and the ten overloaded minutes it leaves on salary day.

![Top, a loop of three steps that runs again every 5 minutes: measure the load, decide how many machines are needed and request them. The new machines then take 10 minutes to boot. Bottom, a chart from 16:50 to 17:20: the load jumps from 1,500 to 3,000 transactions a second at 17:00, but 9 machines can carry only 2,250 until 8 more are ready at 17:10 and capacity rises to 4,250. Between those times the machines are overloaded for 10 minutes, at 133% of capacity.](../images/ch13-figure-13-1.svg)

**Figure 13.1.** The reactive autoscaling loop and its boot-time lag. The shaded gap after 17:00 lasts 10 minutes, the time the new machines take to boot. Source: section 13.7.

*Takeaway.* Size the fleet for the peak plus a spare, and schedule what you can predict, because an autoscaler only reacts after the boot time.

## 13.4 Worked example: Seventeen small machines cost 408 units, and one big one costs 576

Words first: the fleet is the peak load divided by the load one machine may carry, rounded up, plus one spare. The peak load L is 3,000 tx/s, one small machine has a capacity c of 250 tx/s, the target utilisation u is 0.75, and n is the fleet size:

$$
n = \left\lceil \frac{3000}{250 \times 0.75} \right\rceil + 1 = \lceil 16 \rceil + 1 = 17
$$

The lab's illustrative prices are 1 unit per small machine per hour, 10 for a machine eight times larger (2,000 tx/s) and 24 for one sixteen times larger (4,000 tx/s). Running 17 small machines all day costs 17 × 24 = 408 units; the 16× machine costs 24 × 24 = 576 units, and its failure stops every transaction. The 8× machine is cheaper, at 240 units, but is overloaded from 17:00 for as long as load stays above 2,000 tx/s.

To size a fleet by hand, start from what one machine can carry:

1. *Usable capacity.* One small machine carries c × u = 250 × 0.75 = 187.5 tx/s.
2. *Fleet.* Divide the peak: 3,000 / 187.5 = 16 machines.
3. *Spare.* Add one: 17.
4. *Price.* 17 machines × 24 hours × 1 unit = 408 units. Compare 576 for the 16× machine, and note that its failure stops everything.

*Try it with.* The peak is 2,000 tx/s, c = 250 and u = 0.8. How big is the fleet with one spare, and what does it cost for a day at 1 unit per machine-hour?

## 13.5 Trade-offs: Scale up while it is simple, scale out when the ceiling nears

- *Scale up first, while it is cheap.* For small systems, one bigger database server is simpler than sharding ([Chapter 21](ch:21)). Plan the move to horizontal once the next size up is near the top of the price curve.
- *Keep the stateless tiers horizontal.* Web and API servers scale out easily; put session state in a shared store.
- *Autoscale for daily curves, schedule for known events.* Reactive scaling saves money on smooth daily curves. Schedule the extra machines when the date is known: salary days, school-fee deadlines and exam-results days.
- *Make machines boot fast.* Pre-built images and small start-up work shorten the overload window more than any tuning of thresholds.
- *Scale in slowly.* Removing machines too eagerly causes flapping: the fleet shrinks, load rises, the fleet grows again.

## 13.6 Common mistakes: Four ways to size a fleet wrongly

- *Sizing for average load.* Average load says nothing about the salary-day peak.
- *Forgetting the spare.* A fleet sized exactly for peak is overloaded the moment one machine fails.
- *Counting on autoscaling for a step change.* Load can double faster than a machine can boot.
- *Scaling out a stateful tier as if it were stateless.* Adding database servers needs replication or sharding, not just more machines.

## 13.7 The lab: Model cost, blast radius and autoscaling

*Goal.* Simulate salary day minute by minute and compare one big machine, a fixed fleet and an autoscaling fleet on cost, minutes overloaded and the share of capacity one failure removes.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch13_scaling/salary_day_lab.py` in the companion repository. Load follows an hourly profile, rising from 300 tx/s at night to 1,500 through the afternoon, then jumping to 3,000 at 17:00 and falling back through the evening. Prices are illustrative units, not any provider's price list.

The autoscaler decides every 5 minutes, and new machines start serving `boot_min` minutes after they are requested:

```python
for m in range(1440):
    running += sum(c for t, c in pending if t == m)
    pending = [(t, c) for t, c in pending if t > m]
    load = load_at(m)
    if m % every_min == 0:
        want = max(min_machines, math.ceil(load / (SMALL_CAPACITY * target_util)) + spare)
        coming = sum(c for _, c in pending)
        if want > running + coming:
            pending.append((m + boot_min, want - running - coming))
        elif want < running:
            running = want                    # scale in at once
    cap = running * SMALL_CAPACITY
    over += load > cap
    worst = max(worst, load / cap)
    machine_minutes += running + sum(c for _, c in pending)  # booting machines cost too
```

*Steps.*

1. Run `python -m labs.ch13_scaling.salary_day_lab`.
2. Check the fixed fleet's 17 machines and its cost against the worked example.
3. Explain why the autoscaling fleet is overloaded for exactly 10 minutes, and when.
4. Make machines boot faster: add `--boot-min 2`, then `--boot-min 5`. How do the overloaded minutes change?
5. Lower the autoscaler's target: add `--target-util 0.6`. Does running cooler at 16:59 prevent the overload? What does it cost?
6. Predict, on paper: if the autoscaler requested enough machines for 3,000 tx/s at 16:45, what would happen to the overload and the cost? (Exercise 5 builds it.)

*Results to expect.* Table 13.1 gives the results (from the lab, default settings).

**Table 13.1.** Lab results: cost, overload and blast radius of four designs

| Design | Cost (units) | Overloaded | One failure removes |
| --- | --- | --- | --- |
| Vertical, one 8× machine | 240 | 180 min | 100% |
| Vertical, one 16× machine | 576 | 0 min | 100% |
| Horizontal, 17 small machines all day | 408 | 0 min | 6% |
| Horizontal, autoscaling | 194 | 10 min | one small machine |

The autoscaling fleet's worst utilisation is 133%: from 17:00 to 17:09, nine machines sized for 1,500 tx/s carry 3,000 while eight more boot. With `--boot-min 2` the overload lasts 2 minutes, and with `--boot-min 5` it lasts 5. With `--target-util 0.6` it still lasts 10 minutes and costs 235 units, because a cooler fleet sized for 1,500 tx/s carries only 2,750 tx/s, still less than the 3,000 that arrive.

*When your result differs.* The model is deterministic, so Table 13.1 must match to the unit. If the overload minutes differ, check that `--boot-min` and `--target-util` are at their defaults.

*Limits of the lab.* The lab replays one hourly load profile with made-up prices. The jump at 17:00 falls exactly on one of the autoscaler's five-minute decisions, which is the best case: a jump just after a decision would add almost five minutes to the overload. The model has no cooldown, health-check delay or account quota, and it treats every machine as equal; real fleets are messier.

*Check your work.*

- [ ] My table matches.
- [ ] I can say why the 8× machine is overloaded for 180 minutes (load is above 2,000 tx/s from 17:00 until 20:00).
- [ ] I can explain why a lower target utilisation does not fix a step change.
- [ ] My step 6 prediction says scheduled scaling removes the overload for a small extra cost.

## 13.8 Exercises: Recall the formula, size a fleet, extend the lab

The answers are under Chapter 13 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. A fleet of 25 machines loses one. What is the blast radius?
2. Peak load is 8,000 requests a second, each machine handles 400, and the target utilisation is 70%. How many machines do you need, with one spare?
3. Name two delays between a spike and new capacity in a reactive autoscaler.

*Apply*

4. A ticketing site peaks at 5,000 requests a second. Each machine handles 250, the target utilisation is 80% and one spare is wanted. How many machines? How many if the target is 60%?

*Extend the lab*

5. Add scheduled scaling to the lab: at 16:45, request enough machines for 3,000 tx/s. Rerun and compare cost and overload.
6. Make a random machine fail at 17:30 in the fixed fleet and in the autoscaling fleet. What happens to utilisation in each?
7. Add a cooldown: the autoscaler may not scale in within 15 minutes of scaling out. Does it reduce the number of scaling actions?
8. Model the database: it is one machine with a capacity of 2,500 tx/s, whatever the size of the fleet. What does that do to the fleet's usefulness at 17:00?

*Diagnose*

9. A team sizes the salary-day fleet as peak divided by machine capacity: 3,000 / 250 = 12 machines, with no spare. Find the errors and give the right size.

*Interview question*

10. "A school-fees payment platform sees ten times normal traffic in the first three days of each term. Design its capacity plan, including what happens if a machine fails on the first morning."

*Write your own*

11. Find the busiest hour at a place where people queue, such as a mobile-money kiosk on market day. Treat each attendant as a machine. Estimate the arrivals, one attendant's rate and a target utilisation, then compute the attendants needed with one spare and the blast radius of losing one.

## 13.9 Design record: A capacity estimate for salary day

The platform pays for 17 machines only when it needs them. The capacity estimate in Table 13.2 (template in Appendix A) shows why the decision is a schedule: reacting alone leaves 10 overloaded minutes, and exercise 5 removes them for 2 more cost units a day. Peak load and machine capacity are assumptions, and target utilisation is a rule of thumb from [Chapter 2](ch:2). In your own estimate, measure the first two before you trust the fleet size.

**Table 13.2.** Capacity estimate for the salary-day platform

| Item | Value | Source |
| --- | --- | --- |
| Peak load | 3,000 tx/s at 17:00 | Lab profile (assumption) |
| Machine capacity | 250 tx/s | Lab setting (assumption) |
| Target utilisation | 0.75 | Chapter 2 rule of thumb |
| Fleet size with one spare | 17 machines | Worked example |
| Blast radius of one failure | 1/17, about 6% | From the lab, default settings |
| Cost per day | 408 units fixed; 194 with autoscaling | From the lab, default settings |
| Overload risk | 10 minutes at 17:00 if autoscaling reacts | From the lab, boot time 10 minutes |
| Decision | Scheduled scaling at 16:45, reactive scaling for the rest of the day | Steps 4 to 6, exercise 5 |

## 13.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Cloud autoscaling groups add a cooldown and a warm-up period, and a machine that has booted may still be refused traffic until its health check passes. Quotas on the number of machines in a region can stop a scale-out that the formula asks for. The database, not the web tier, is usually the first limit.

*Review checklist.*

- Is the fleet sized for the peak, not the average?
- Is there at least one spare machine?
- Do you know the boot time to a passing health check?
- Are known events scheduled ahead of time?
- Are the servers stateless?
- Is the database able to carry the scaled-out tier?
- Is the account quota above the largest fleet you may need?

*Failure stories.* The Site Reliability Engineering book describes overload cascades in which a failed machine's load lands on the rest and tips them over, which is why a spare and load shedding matter. The details of the named works were checked in December 2026; the passages themselves were not read again.

*Further reading.* Luiz André Barroso, Urs Hölzle and Parthasarathy Ranganathan, *The Datacenter as a Computer*, third edition, 2018. Betsy Beyer et al. (eds.), *Site Reliability Engineering*, O'Reilly, 2016, the chapters on load balancing and handling overload.

## 13.11 Summary: Size for the peak, keep a spare and schedule what you can predict

- Vertical scaling is simple but has a ceiling, a rising price and a 100% blast radius.
- Horizontal scaling needs stateless servers and gives small failure slices.
- Size fleets for the peak at a target utilisation, plus at least one spare.
- Reactive autoscaling saves money but lags step changes by the boot time; schedule known events.
- The stateful tier usually becomes the next bottleneck.

Further reading: Luiz André Barroso, Urs Hölzle and Parthasarathy Ranganathan, *The Datacenter as a Computer*, third edition, 2018. Betsy Beyer et al. (eds.), *Site Reliability Engineering*, O'Reilly, 2016.
