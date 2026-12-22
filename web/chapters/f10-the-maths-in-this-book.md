---
title: "The maths in this book"
description: "The average says the service is fine, and the users say it is not. Describe data fairly and estimate before you build, then test it in a lab."
chapter: F10
part: 0
needs: [F3, F7, F8, F9]
read_minutes: 240
lab_minutes: 45
updated: 2026-12-23
---

*Needs: Chapters [F3](ch:F3), [F7](ch:F7), [F8](ch:F8) and [F9](ch:F9). You will meet: average, median, percentile, power, logarithm, probability, independent events, rate, Little's Law, estimate. Time: about 4 hours to read and practise, 45 minutes for the lab.*

![A service hall with a row of windows along the back wall. Nineteen people walk away to the door on the right. In front, in a row of empty chairs, one tired woman in an orange dress still sits under the wall clock, holding a small paper slip.](../images/chf10-opening.svg)

**Opening picture.** Nineteen people were served quickly and one was not. The average speaks for the nineteen, so it hides the one still in the chair.

## F10.1 The problem: The average says the service is fine, and the users say it is not

A service answers 100 requests. Most take 80 to 100 milliseconds. Five take far longer: three take 800 and two take 2,000. The average is 146 milliseconds, and the dashboard shows it in green. Yet one user in twenty waited close to a second or more, and the two unluckiest waited two seconds.

Nothing in that dashboard is false. It is the wrong number for the question. The book's later chapters use a small set of ideas from school maths again and again: averages and percentiles, powers and logarithms, the chance of several things going right, rates, and rough estimates. You do not need more than that, and you need to feel at home with it.

Which numbers would have shown the trouble? And before a service is built, how do you work out roughly how much it can do?

## F10.2 Learning goals: Describe data fairly and estimate before you build

By the end of this chapter you will be able to:

- Work with percentages, averages, the median and percentiles by hand and in Python.
- Use powers and logarithms and say what a logarithm counts.
- Find the chance that independent events all happen.
- State Little's Law in words and use it once.
- Read a formula and its Greek letters, and read a chart without being fooled.
- Make a back-of-the-envelope estimate and check it by simulation.

## F10.3 Core ideas: Spread, powers, chance, flow and honest charts

Think of a queue at a clinic. The average wait looks fine, while the last patient waits all afternoon. The average describes the queue and hides the patient.

**Average.** The average, or mean, is the sum of the values divided by how many there are. For the 100 response times, it is 14,600 divided by 100, which is 146 milliseconds. A few very large values pull it up, and a few very small ones pull it down, so it can describe a number that almost no request had.

**Median.** The median is the middle value when the values are put in order. For 100 values it sits between the 50th and the 51st. Here both are 80 milliseconds, so the median is 80. A few slow requests do not move it. It tells you what a typical request feels like.

**Percentile.** A percentile says how a value ranks. The 99th percentile, or p99, is the smallest value that 99 of every 100 values do not exceed. We use the nearest-rank method: sort the values, work out the rank as the percentage times the count, round up, and read the value at that place. For p99 of 100 values the rank is 99, and the 99th value is 2,000 milliseconds. The p50 is the median. The slow end of the sorted list is called the tail, and the average hides it. In Figure F10.1 each bar is one request, from the fastest on the left to the slowest on the right. The height of a bar is its response time in milliseconds.

![A bar chart of 100 response times sorted from fastest to slowest: 50 at 80 milliseconds, 30 at 90, 15 at 100, 3 at 800 and 2 at 2,000. A line marks the mean at 146 milliseconds, just above the 95 short bars. A marker shows the 99th percentile at 2,000 milliseconds, among the last two bars.](../images/chf10-figure-10-1.svg)

**Figure F10.1.** Mean and p99 of 100 response times. The mean of 146 ms describes no request at all, while the p99 of 2,000 ms shows what the slowest callers met. Source: section F10.3.

**Power.** A power says how many times to multiply a number by itself: two to the power 10, written 2^10, is 1,024. Memory sizes and the number of nodes in a tree grow like this.

**Logarithm.** The reverse question gives the logarithm: it counts how many times you multiply, or halve. The logarithm base 2 of 1,024 is 10, because you halve 1,024 ten times to reach 1. Searching a sorted list of a million items by halving takes about 20 steps, because 2^20 is just over a million. That is why O(log n) in [Chapter F8](ch:F8) is so cheap.

**Probability.** Probability is a number from 0 to 1 that says how likely something is: 0.9 means nine times in ten.

**Independent events.** When two things do not affect each other they are independent events, and the chance that both happen is the product of their chances. If a call to each of two services succeeds 90 times in 100, the chance that both succeed is 0.9 times 0.9, which is 0.81. Five steps that each succeed 99 times in 100 succeed together about 95 times in 100. The more parts a request touches, the worse its chance.

**Rate.** A rate is an amount per unit of time, such as 50 requests per second.

**Little's Law.** Rates join up through Little's Law ([Chapter 2](ch:2)), which says that the average number of requests in a system equals the arrival rate times the average time each stays. At 50 requests per second, with each request taking 0.2 seconds, there are 10 requests in the system on average. You will use it to size queues and pools.

**Estimate.** An estimate is a rough answer that you work out quickly, to the right size of number, before you build or measure. Eight workers that each take 40 milliseconds per request can do 25 requests per second each, so 200 in all. The estimate is not exact, because real times vary. So you check it by simulation, which is a program that mimics the system with chance in it and a fixed seed. If the two agree, uneven times have not upset the sum. If they do not, look for what the sum left out. The lab's simulation always has the next request ready, so it does not test a rush of arrivals.

A **cost sheet** is an estimate in money: count what the month brings (requests, gigabytes stored, gigabytes sent out), multiply each by its price, and add the lines. Take a rural video service whose 2,000 viewers each watch 30 videos of 50 MB. It sends out 3,000 GB. At an assumed \$0.08 per GB, that one line is \$240 of a \$248.48 bill (Table D.3, `labs/f10_maths/cost_sheet.py`). Check the model as well as the sums: data sent out, also called egress, follows what is watched and not what is stored.

You must also read formulas and charts without being fooled. A formula is a sentence in symbols. Greek letters are names for numbers: sigma, the contention in [Chapter 1](ch:1), and lambda, an arrival rate. Table F10.1 lists the symbols this book uses most.

**Table F10.1.** Reading a formula: symbols and what they mean

| Symbol | Name | In plain words | Example |
| --- | --- | --- | --- |
| n | n | Count or size of the input | 1,000 items |
| p | p | A probability or a percentile | p = 0.9, or p99 |
| lambda (λ) | lambda | Arrival rate | 50 requests per second |
| W | W | Average time in the system | 0.2 seconds |
| L | L | Average number in the system | 10 requests |
| sigma (σ) | sigma | Share of work that waits in line | 0.05 |
| log2 | log base 2 | How many halvings | log2 of 1,024 is 10 |

Two traps catch careful readers. The first is the truncated axis. Two bars of 102 and 98 are 1.04 times apart, but a chart whose axis starts at 97.5 draws them 9 times apart. Figure F10.2 draws the two values twice. The height of each bar is its value, a plain number with no unit. The axis on the left starts at 97.5 and the axis on the right starts at 0.

![Two bar charts of the same values, 102 and 98. On the left the axis starts at 97.5, so the bar for 98 looks nine times shorter than the bar for 102. On the right the axis starts at zero and the two bars look almost equal, 1.04 times apart.](../images/chf10-figure-10-2.svg)

**Figure F10.2.** A truncated axis against the full axis. Read where each axis starts before you compare the heights of the bars. Source: section F10.3.

The second is Simpson's paradox: a result can hold in every group and reverse when the groups are added together. Treatment A heals 93 in 100 in the first group against 87 for B, and 73 against 69 in the second. A wins both. Yet added together, A heals 78 in 100 and B heals 83. The groups are not the same size. Of A's 350 patients, 263 were in the second group, where fewer people heal, and of B's 350 only 80 were. That mix pulls A's total down. In Figure F10.3 the height of each bar is the number of patients healed in every 100, for each group and for the two together.

![A chart of the share healed per 100 under treatments A and B. In group 1, A heals 93 and B 87. In group 2, A heals 73 and B 69. Added together, A heals 78 and B 83, so B is ahead in the total although A is ahead in each group. The counts under the bars give the cause: 263 of A's 350 patients were in group 2, where fewer people heal, and 270 of B's 350 were in group 1.](../images/chf10-figure-10-3.svg)

**Figure F10.3.** Simpson's paradox: two groups and the combined total. The counts under the bars explain the reversal: most patients given A were in the group that heals less often. Source: section F10.3.

The cure for both traps is the same: ask what the numbers are counted from, and look at the full scale.

*Takeaway.* Report the tail and not only the average, check what a number is counted from, and estimate before you build.

## F10.4 Worked example: The slow tail, the capacity and the formula

Take the 100 response times from the lab: 50 at 80 ms, 30 at 90, 15 at 100, 3 at 800 and 2 at 2,000.

1. *Find the mean.* The sum is 4,000 plus 2,700 plus 1,500 plus 2,400 plus 4,000, which is 14,600. Divided by 100 it is 146 ms.
2. *Find the median.* Sort the values. The first 50 are all 80, so the 50th is 80. With nearest rank, p50 is the 50th value, 80 ms.
3. *Find p99.* The rank is 99. The 96th to 98th values are 800 and the 99th and 100th are 2,000. So p99 is 2,000 ms.
4. *Say what it means.* The mean is 146 ms and looks healthy, but one request in 20 takes 800 ms or more, and p99 is 25 times the median.
5. *Estimate the capacity.* Eight workers, 40 ms each: 8 times 1,000 divided by 40 is 200 requests per second.
6. *Check by simulation.* The lab sends 4,000 requests, with service times that vary by 20% either way, to the first free worker. It finds about 200. The estimate was close.
7. *Use Little's Law once.* Take a second, slower service, where each request needs 0.2 seconds of work. At 50 requests per second, 10 requests are in progress on average. If each worker holds one at a time, 10 workers would never rest, so you need more than 10.

Step 7 can save a design. A pool of 8 workers at 0.2 seconds each finishes only 40 requests per second while 50 arrive, so the line grows without end. You know that before you build it.

*Try it with.* Change the eight workers to ten, keep 40 ms each, and estimate the capacity. Then say what the mean would hide if two more requests took 2,000 ms.

## F10.5 Trade-offs: A simple number is easy to read and easy to misuse

- *The average.* You gain: Easy to compute and to explain. You pay: A few extremes hide or distort it. Choose this when the case is: data with no long tail, or totals such as cost per day.
- *The median.* You gain: A typical value that outliers cannot move. You pay: It says nothing about the worst cases. Choose this when the case is: what a typical user sees.
- *A high percentile.* You gain: It shows the slow tail that users feel. You pay: It needs many values to be steady, and it is noisier than the median. Choose this when the case is: promises about response time.
- *A quick estimate.* You gain: An answer in minutes, before any code. You pay: It ignores variation and waiting. Choose this when the case is: ruling designs in or out.
- *A simulation.* You gain: It includes chance, and waiting too if you model the arrivals. You pay: It takes code and care, and it is only as good as its model. Choose this when the case is: checking an estimate that matters.

## F10.6 Common mistakes: Five ways the numbers fool you

- *Reporting only the average.* The symptom is a green dashboard and unhappy users. The fix is to report p50 and p99 together.
- *Averaging percentiles.* The symptom is a number that matches no group of requests. The fix is to merge the raw values, or the counts in each bucket, and take the percentile of the merged data.
- *Multiplying chances that are not independent.* The symptom is an estimate far too good, such as a pair of services that fail together because they share one database. The fix is to ask whether one failure makes another more likely.
- *Trusting a chart with a cut axis.* The symptom is a large change in the picture and a small one in the numbers. The fix is to read the axis labels and start bars at zero.
- *Skipping the check on an estimate.* The symptom is a design built on a number never tested. The fix is a short simulation with a seed.

## F10.7 The lab: Compute percentiles by hand and by code, then estimate and simulate

*Goal.* Work out p50 and p99 by hand and in Python, estimate a service's capacity, then check the estimate by simulation.

*Setup.* A terminal in the repository folder. The code is `labs/f10_maths/stats.py`. It uses only the standard library, uses a fixed seed and changes no files.

*Steps.*

1. By hand, work out the mean, p50 and p99 of the 100 response times in section F10.4, before you run anything.
2. Run `python -m labs.f10_maths.stats`.
3. Compare each number with yours. If one differs, find out why before you go on.
4. Look at `percentile` in `stats.py`. Check that it matches the nearest-rank rule from section F10.3.
5. Type `python` to start Python and enter `from labs.f10_maths.stats import simulate_capacity, estimate_capacity`. Then enter `simulate_capacity(4, 40)` and `estimate_capacity(4, 40)`, for 4 workers and 40 ms. They should agree again, near 100. Type `exit()` to leave Python.
6. Run `python -B -m pytest -q tests/test_part0_f06_f10.py` and write an evidence record for it ([Chapter F9](ch:F9)).
7. In Python, enter `import math` and then `math.log10(1000)`, and say what this logarithm counts. It prints 3.0 because 1,000 is 10 x 10 x 10, which is three tens multiplied together.
8. Find the chance that three independent events, each with a chance of 0.95, all happen: `0.95 * 0.95 * 0.95`. It is about 0.857.
9. Read the two charts in Figure F10.2. Start with the axis: write down where each one begins. Then find the `truncated axis` line in the output and say which of its two numbers each chart shows.

*Results to expect.* The run prints:

```text
mean 146.0 ms   p50 80 ms   p99 2000 ms
Little's Law: 50 req/s x 0.2 s = 10.0 in the system
estimate: 200 req/s; simulated: 200 req/s
truncated axis: {'true_ratio': 1.04, 'visual_ratio': 9.0}
Simpson:
{'a_better_in_every_group': True, 'a_better_overall': False, 'overall_a': 0.78, 'overall_b': 0.826}
```

Figure F10.4 has two parts. In the upper part each row is one worker, and the distance across is one second. In the lower part the length of each bar is the number of requests finished per second, first estimated and then simulated.

![Eight rows, one for each worker, over one second. Each row is filled with 25 requests of 40 milliseconds, one after another. Eight rows of 25 make 200 requests in a second. Below, two bars of equal length show the estimate, 200 requests per second, and the simulated capacity, 200.](../images/chf10-figure-10-4.svg)

**Figure F10.4.** Estimated and simulated capacity of an eight-worker service. Each worker fits 25 requests of 40 ms into one second, so eight workers finish 200. Source: section F10.7.

*When your result differs.* The mean, p50 and p99 must match exactly, because the values are fixed. The simulated capacity should sit within the 5% tolerance of the estimate. If it does not, check that you used eight workers and 40 ms.

*Limits of the lab.* The response times are made up, and in the simulation the next request is always ready. Real traffic comes in bursts and real workers share a database, so the estimate is a first check and not a forecast.

*Check your work.* You have finished the lab when you can answer yes to each:

- [ ] My hand figures for the mean, p50 and p99 match the output.
- [ ] I can say why the p99 is 25 times the median.
- [ ] My estimate and the simulation agree within 5%.
- [ ] I can explain why the truncated axis shows 9 times and not 1.04.

## F10.8 Exercises: Recall the terms, work a percentile, check an estimate

*Recall*

1. Why can the average mislead for response times?
2. What does a logarithm count?
3. State Little's Law in words.

*Apply*

4. A request calls three services that each succeed 95 times in 100, independently. What is the chance that all three succeed?
5. A service gets 120 requests per second and each takes 0.5 seconds. How many requests are in the system on average?

*Extend*

6. Take the values 10, 10, 10, 10, 500. Find the mean, the median and the 80th percentile, and say which describes the typical value best.
7. A report says "average p99 across ten servers is 300 ms". Say what is wrong with that figure and what to ask for.
8. Read the formula L = lambda x W with Table F10.1. Say what L, lambda and W stand for. Then say what a chart whose axis starts at 97.5 does to two bars of 102 and 98, so that you are not fooled by it.

*Write your own*

9. Time ten waits of your own, for water, a bus or a web page. Find the mean, the median and the 90th percentile by nearest rank. Say which number you would give to someone who is planning their day, and why.

*Repair an estimate*

10. A dairy cooperative wants a photo of the scale at every milk delivery, so that arguments about litres can be settled. It has 6,000 farmers, and each delivers twice a day. A photo is 300 KB. Every photo is kept for 90 days on two disks, so that one broken disk loses nothing. A quarter of the day's photos arrive in the busiest hour. All these figures are assumptions. Link speeds are given in kilobits per second (kb/s), and a *kilobit* is 1,000 bits. A colleague sends you this estimate:

```text
Photos a day:     6,000 x 2 = 12,000
Storage a day:    12,000 x 300 KB = 3.6 GB
Storage needed:   3.6 GB x 30 days = 108 GB, so buy one 128 GB disk
Photos a second:  12,000 / 86,400 = 0.14
Link needed:      0.14 x 300 = 42 kb/s, so a 64 kb/s link will do
```

The first two lines are right. The other three hold four faults. Find each one, say how many times too small it makes the answer, and write the estimate again.

The answers are under Chapter F10 in the free answers book, *Systems Design by Doing: Answers to the Questions*. Each states the answer, then the common wrong answer and why it is wrong.

## F10.9 Design record: A capacity estimate for one service

An **estimate record** (template in Appendix A) shows whether eight workers are enough for the load you expect. The sum gives 200 requests per second, and the simulation, with times that vary by 20% either way, gives 200 too. Table F10.2 also names what neither of them tested.

**Table F10.2.** Capacity estimate for one service

| Question | Answer |
| --- | --- |
| Question asked | How many requests per second can eight workers serve? |
| Inputs | 8 workers; 40 ms per request |
| Arithmetic | 8 times 1,000 divided by 40 is 200 |
| Estimate | 200 requests per second |
| Check | Seeded simulation of 4,000 requests gives 200 |
| Tolerance | Within 5% |
| Not covered | Waiting under bursts; slow requests |

For a service of your own, measure the time per request, because every other line depends on it. Then write the busiest load you expect beside the estimate. If the two are close, the row "Not covered" is where the trouble will start.

## F10.10 Notes for practitioners: Percentiles and estimates in production

Skippable on a first reading.

*Production realities.* Teams set promises as percentiles, such as "99% of requests in under 300 ms", because a mean cannot say that. Monitoring systems keep counts in buckets so that percentiles can be merged across servers, and they never average the percentiles themselves. Capacity is first estimated on paper, then tested under load, and the estimate is kept so that the difference between the two can be studied.

*Review checklist.*

- Are p50 and p99 reported together, with the number of values behind them?
- Are percentiles merged from raw counts and never averaged?
- Is each product of probabilities based on events that are really independent?
- Is every estimate checked by a simulation or a measurement?
- Do charts of bars start at zero, and are the axes labelled?

*Failure stories.* The green dashboard is a teaching case, but the Simpson's paradox figures are real. They compare two treatments for kidney stones, with small stones as group 1 and large stones as group 2. Source: C. R. Charig and others, "Comparison of treatment of renal calculi by open surgery, percutaneous nephrolithotomy, and extracorporeal shockwave lithotripsy", *British Medical Journal*, 1986; counts checked in December 2026 against the table in a later review.

*Further reading.* [Chapter 2](ch:2) on latency, throughput and Little's Law, [Chapter F8](ch:F8) on how cost grows and [Chapter 84](ch:84) on designing tests.

## F10.11 Summary: Report the tail, multiply chances with care and check every estimate

- The average hides a slow tail; the median shows the typical value, and p99 is the time that 99 requests in 100 do not exceed.
- A logarithm counts the halvings, so halving a million items down to one takes about 20 steps.
- The chance that independent events all happen is the product of their chances.
- Little's Law links the number in a system to the arrival rate and the time each stays.
- A quick estimate is worth having, and a seeded simulation checks it; read the axis of every chart and ask what a total is counted from.
