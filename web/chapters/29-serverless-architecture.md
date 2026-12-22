---
title: "Serverless architecture"
description: "A member dialling at 3 a.m. waits almost a second. Judge when on-demand code beats servers, and what it costs in waits, then test it in a lab."
chapter: 29
part: 3
needs: [2, 13]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter 2](ch:2) (a percentile shows what the slowest requests wait) and [Chapter 13](ch:13) (scaling out adds machines as load grows). You will meet: function as a service, cold start, warm instance, provisioned instance. Time: about 1.5 hours to read, 1 hour for the lab.*

![At night a man sits at a table by a lamp and holds a keypad phone. Through his open window, across the dark town, an office block stands with every window dark except one, which has just lit up.](../images/ch29-opening.svg)

**Opening picture.** At night nobody keeps the office lit. The first caller waits while someone wakes and finds the light: the price of an empty office.

## 29.1 The problem: A member dialling at 3 a.m. waits almost a second

A savings and loans cooperative lets members check balances and request loans by dialling an Unstructured Supplementary Service Data (USSD) code. The menu service is small, but its traffic is uneven: almost nothing at night, a morning rush, an evening rush, and sudden bursts when a short message service (SMS) promotion tells every member to dial in at noon. Two always-on servers sit idle most of the day.

A serverless platform runs the code only when a request comes, and bills per request. That looks ideal, until a member dialling at 3 a.m. waits almost a second for the platform to start an instance. The question: when is paying per request the better deal, and who pays the cold-start wait?

## 29.2 Learning goals: Judge when on-demand code beats servers, and what it costs in waits

By the end of this chapter you will be able to:

- define how a function-as-a-service platform runs, scales and bills code;
- find what makes cold starts more or less frequent;
- simulate a day of traffic and measure cold starts by hour;
- compare a serverless bill with always-on servers and find the break-even;
- compare mitigations: keeping instances warm, provisioned instances and shorter start-up.

## 29.3 Core ideas: The platform starts code on demand, so quiet hours and bursts pay in waiting

**Function as a service.** In a function-as-a-service platform you give the platform a function; it runs it in instances it creates and destroys as requests come and go, often one request per instance at a time. You do not manage servers, and you pay per request and per second of running time, not for idle time.

**Cold start.** A cold start is the wait of a request that finds no idle instance while the platform starts one: it loads the runtime and your code and runs your start-up (opening connections, reading configuration). That can take from a fraction of a second to several seconds.

**Warm instance.** A warm instance is an idle instance the platform keeps for a while after its last request (10 minutes in the lab), so the next request skips the cold start. Idle instances are reclaimed after that time.

*When cold starts happen.* When traffic is so sparse that instances are reclaimed between requests (nights), and when traffic rises faster than warm instances free up (bursts). Steady traffic keeps instances warm.

*The bill.* Serverless cost grows in proportion to traffic: at the lab's prices, 667,351 requests cost \$0.29, so ten times the traffic costs about \$2.93. Always-on servers cost the same whether busy or idle, and come in whole machines, with at least two for redundancy. At low and spiky traffic serverless is cheaper; past some steady rate, servers are.

**Provisioned instance.** A provisioned instance is an instance you pay to keep warm at all times, which removes cold starts for that many requests at once and brings back the cost of idle capacity.

*Limits.* Execution time limits, no reliable local state between requests, concurrency limits, and harder local testing. Session state (a USSD session spans several requests) must live in an external store.

Figure 29.1 times a warm request against a cold one, then marks the night's 18 requests.

![Two time bars on one scale. When a warm instance is idle, a request is answered in 60 ms. When none is idle, the platform first starts an instance for 800 ms and then answers, 860 ms in all. Below, a line from 00:00 to 05:00 marks the night's 18 requests; 7 of them, drawn as orange squares, had no request in the 10 minutes before them and were cold. The other 11, drawn as blue circles, found the instance still warm. Over the whole day 57 of 667,351 requests were cold.](../images/ch29-figure-29-1.svg)

**Figure 29.1.** A request waits for a cold start only when no warm instance is idle. Most requests at night still find a warm instance, and a gap of more than 10 minutes is what makes one cold. Source: section 29.3.

*Takeaway.* Serverless wins when traffic is low or spiky, and cold starts fall on the quiet hours and the bursts, so keep session state outside the function.

## 29.4 Worked example: A whole day has 57 cold starts, and 7 of them fall at night

The lab's day has 667,351 requests and only 57 cold starts, 0.009%, so the p99 is still 60 ms. But at night there are 18 requests, and 7 of them (39%) wait 860 ms instead of 60.

At the lab's prices (assumptions, not a provider's list), the day costs \$0.29 serverless against \$2.40 for two always-on servers. Serverless is charged at \$0.20 per million requests plus \$0.000004 for each second an instance runs. A server costs \$0.05 an hour, or \$1.20 a day, and answers 150 requests a second. The lab rents enough servers for the busiest hour (25 requests a second today) plus one spare, and never fewer than two. The serverless bill grows with traffic and the servers' bill in steps of one machine, as Table 29.1 shows.

**Table 29.1.** Daily cost of serverless against always-on servers as traffic grows

| Traffic | Serverless, \$/day | Always-on servers | Servers, \$/day |
| --- | --- | --- | --- |
| x1 | 0.29 | 2 | 2.40 |
| x10 | 2.93 | 3 | 3.60 |
| x30 | 8.79 | 6 | 7.20 |
| x100 | 29.31 | 18 | 21.60 |

Serverless first costs more at 16.5 times today's traffic. After that the servers are dearer again for two short stretches: from about 18.0 to 20.5 times, when a fifth server is added, and from about 24.0 to 24.6 times, when a sixth is. From there to 30 times, serverless costs more.

*Steps to check the bill.*

1. Count the night requests that were cold: 7 of 18 is 39%.
2. Price the day both ways: \$0.29 serverless, 2 servers at \$1.20 each is \$2.40.
3. Scale the traffic and find where the serverless line crosses the servers' steps.

*Try it with.* At x30 traffic the lab gives \$8.79 serverless and six servers at \$7.20. Which is cheaper, by how much a day, and what does one more always-on server add to the servers' bill?

*A bill for twelve months.* Price a pay-per-request bill like any cost sheet ([Chapter F10](ch:F10)): count the units, multiply by the price per unit, and date every price. Then separate what flows from what is stored. Requests, running time and bytes sent are paid for once. Stored data is paid for again every month until someone deletes it.

Take the menu at 20,000,000 requests a month, about 30 of the lab's days. Each request runs for 60 ms, sends a 2 KB reply and leaves a 3 KB log record, so the logs grow by 60 GB a month. These example prices are made up for the exercise and are not quotes: UGX 100 a month for each GB held at the month's end, 750 per million requests, 15 per 1,000 seconds of running time and 350 per GB sent. Table 29.2 shows the bill.

**Table 29.2.** Twelve months of the USSD menu at example prices, in whole UGX

| Line | Kind | Month 1 | Month 12 | Twelve months | With logs kept 3 months |
| --- | --- | --- | --- | --- | --- |
| Log storage | stored | 6,000 | 72,000 | 468,000 | 198,000 |
| Requests | flows | 15,000 | 15,000 | 180,000 | 180,000 |
| Running time | flows | 18,000 | 18,000 | 216,000 | 216,000 |
| Bytes sent | flows | 14,000 | 14,000 | 168,000 | 168,000 |
| Total | | 53,000 | 119,000 | 1,032,000 | 762,000 |

Storage is the smallest line in month 1 and the largest over the year, because month 12 pays for twelve months of logs: 12 × 60 × 100 = 72,000. Deleting logs older than three months stops the growth and saves UGX 270,000. First check how long the cooperative must keep its records.

## 29.5 Trade-offs: Paying per use buys cheap quiet hours and sells off the first request

- *Pay per use against pay for capacity.* Servers win for high, steady traffic. Choose serverless when traffic is low, spiky or hard to forecast.
- *Cold starts against cost.* Keeping instances always warm (provisioned) removes cold starts and brings back the cost of idle capacity. Choose this when a slow first request costs users more than the idle capacity costs you.
- *Start-up time is yours to shrink.* Small packages, lazy initialisation and reused connections shorten every cold start.
- *Lock-in.* Function code is portable; triggers, permissions and the surrounding services often are not.

## 29.6 Common mistakes: Four ways serverless disappoints

- *Judging cold starts by the p99 of the whole day.* Fix: look at the quiet hours and the bursts, where they concentrate.
- *Heavy start-up code.* Every cold start pays for it. Fix: shrink the package and open connections lazily.
- *Keeping session state in the instance.* The next request may land in another instance. Fix: keep session state in an external store.
- *Moving to serverless without a bill forecast.* At high steady traffic it costs more. Fix: compute the break-even first.

## 29.7 The lab: Run a day of USSD traffic on a serverless platform

*Goal.* Simulate a day of USSD menu requests on a platform that starts instances on demand and reclaims idle ones. Measure cold starts by hour, add a noon burst, and compare the day's bill with always-on servers as traffic grows.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch29_serverless/ussd_serverless_lab.py` in the companion repository. Traffic follows an hourly profile with random arrivals and a fixed seed. Prices are lab assumptions of a realistic order, not any provider's price list.

For each request, the platform reclaims instances idle too long, then reuses the most recently used idle instance or starts a new one:

```python
        # reclaim the long-idle ones
        idle = [(f, i) for f, i in idle if t - f <= keep_warm_s]
        h = int(t // 3600)
        req_by_hour[h] += 1
        if idle:
            idle.sort()
            _, iid = idle.pop()  # most recently used
            d = SERVICE_S
        else:
            iid, next_id = next_id, next_id + 1
            d = COLD_S + SERVICE_S
            cold += 1
            cold_by_hour[h] += 1
        lat.append(d)
        billed += d
        heapq.heappush(busy, (t + d, iid))
```

*Steps.*

1. Run `python -m labs.ch29_serverless.ussd_serverless_lab`.
2. Record the day's cold starts and the p50 and p99. Why is the p99 still 60 ms?
3. Compare the hour after noon with the night. Who suffers cold starts?
4. Add the promotion: `--burst 200`. Where do the extra cold starts come from?
5. Reclaim idle instances after 1 minute: `--keep-warm-min 1`.
6. In Part B, find where serverless stops being cheaper.
7. Make start-up slow: `--cold-ms 3000`. What changes, and what does not?
8. Price twelve months: `--bill`, then `--bill --keep-months 3`. Which line is the largest each time?

*Results to expect.* Table 29.3 gives the results (from the lab, seed 1). Step 8 prints the figures in Table 29.2.

**Table 29.3.** Lab results: cold starts and cost for a day of USSD traffic

| Run | Result |
| --- | --- |
| Default | 667,351 requests; 57 cold starts (0.009%); p50 and p99 60 ms; 12:00 to 13:00: 3 cold; night: 18 requests, 39% cold |
| `--burst 200` | 181 cold starts, 127 of them between 12:00 and 13:00 |
| `--keep-warm-min 1` | 563 cold starts; 25 at noon; every night request cold |
| Part B | \$0.29 against \$2.40 today; serverless first dearer at 16.5 times today's traffic |
| `--cold-ms 3000` | 58 cold starts, each now 3 seconds |

The cost of both options is drawn in Figure 29.2. The horizontal axis is traffic as a multiple of today's, from 1 to 30 times, and the vertical axis is cost in dollars a day.

![A line chart of dollars a day, from 0 to 9, against traffic as a multiple of today's, from 1 to 30 times. The serverless line is straight and rises from \$0.29 at today's traffic to \$8.79 at 30 times. The always-on servers' line is a staircase: \$2.40 for 2 servers today, \$3.60 for 3 at 10 times and \$7.20 for 6 at 30 times. The serverless line first passes above the staircase at 16.5 times today's traffic. A fifth and a sixth server each lift the staircase back above it for a short stretch, and from 25 to 30 times serverless costs more.](../images/ch29-figure-29-2.svg)

**Figure 29.2.** The serverless line first crosses the servers' step line at about 16.5 times today's traffic. The servers' line rises in steps because servers are bought whole, so the two lines cross more than once. Source: section 29.7.

Serverless is about eight times cheaper for this service today, and stays cheaper until traffic reaches about 16.5 times today's.

*When your result differs.* The seed and the hourly profile are fixed, so the counts must match Table 29.3 exactly. If the cold starts differ, check that `--burst`, `--keep-warm-min` and `--cold-ms` are at their defaults.

*Limits of the lab.* The platform is a simple model with made-up prices. Real providers reclaim instances by their own rules, charge for memory and duration in their own units, and change both over time. Use the lab to learn the shape of the cost and not to forecast a bill.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can explain why the day's p99 hides the cold starts.
- [ ] I can say why a burst causes cold starts even in the busiest hour.
- [ ] I can compute the cost of one more always-on server per day.

## 29.8 Exercises: Recall the platform, average a night, extend the lab

The answers are under Chapter 29 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What is a cold start, and when does it happen?
2. How does a serverless bill differ from a server bill?
3. Name three limits of serverless platforms.

*Apply*

4. In one night hour, 6 requests arrive: 3 are cold starts at 860 ms and 3 are warm at 60 ms. What is the mean latency, and what would a reader who quotes the warm 60 ms miss?

*Extend the lab*

5. Keep 5 and then 20 instances always warm (provisioned). How many cold starts does the noon burst cause now?
6. With the noon burst, compare cold starts of 200 ms, 800 ms and 3,000 ms. Why do slower start-ups cause more cold starts?
7. Compare the cost per 1,000 requests of serverless and two always-on servers at today's traffic.

*Diagnose*

8. A team prices one day of USSD traffic: serverless \$0.29, two always-on servers \$2.40. They conclude that serverless is cheaper and will stay so when the traffic grows 30 times. Find the error.

*Interview question*

9. "A cooperative's USSD menu has little traffic at night, rushes in the morning and evening, and bursts when promotions go out. Choose between serverless and always-on servers, and say how you would keep the menu responsive."

*Write your own*

10. Think of something your home, farm or business could either pay for per use or own, such as a maize sheller or a printer. Write both monthly costs, find the number of uses at which owning becomes cheaper, and decide which suits an ordinary month.

*Price a year*

11. A clinic's app stores 40 GB of new scans each month, deletes none, and sends 100 GB a month to doctors' phones. At the example prices of Table 29.2, what do storage and sending each cost over twelve months? In which month does storage first cost more than sending, and which line would you cut first?

## 29.9 Design record: A hosting decision record for the USSD menu

Where should the menu run? The number that could overturn the answer in Table 29.4 is the break-even, 16.5 times today's traffic, so this decision record (template in Appendix A) puts it in the last column of the first row. The prices are the lab's assumptions, not a provider's list. For your own service, use your provider's prices with the date you read them, and work out the break-even again.

**Table 29.4.** Hosting decision record for the USSD menu service

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Hosting | Serverless for now | \$0.29 a day against \$2.40 for two servers (from the lab, Part B; prices are assumptions) | Traffic passes 16.5 times today's |
| Idle time before reclaim | Keep the platform default | 57 cold starts a day; with 1 minute, 563 (from the lab) | Night users complain |
| Noon promotions | Provision 5 instances before a promotion | On a day with a noon burst, cold starts fall from 181 to 125; 20 instances give 12 (from `solutions/ch29_serverless/extensions.py`) | The idle cost of provisioned instances grows |
| Start-up time | Keep it near 200 ms | Cold starts at noon: 31 at 200 ms, 127 at 800 ms, 397 at 3,000 ms (from the extensions) | The code gains heavy start-up work |
| Session state | An external store, not the instance | Not measured in the lab (assumption) | A session spans many requests |
| Log records | Delete after three months, if the record-keeping rules allow | UGX 762,000 a year against 1,032,000 (from the lab, `--bill`; example prices) | An auditor needs older logs |

## 29.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Providers set their own limits on running time, memory, package size and concurrent instances, and change them; read the current figures from the provider's documentation before you design. Measure cold starts from real logs, by hour, since a cold start's cost depends on the runtime and the start-up code. Also budget for the services around the functions (gateways, queues, logs), which can cost more than the functions.

*Review checklist.*

- Is the p99 measured by hour, not only for the whole day?
- Does the start-up code open connections lazily and load only what it needs?
- Is session state held outside the instance?
- Is there a forecast of the bill at ten times today's traffic?
- Do you know the provider's time, memory and concurrency limits?
- Is the break-even point against always-on servers written down?
- Is a plan in place for promotions and other known bursts?

*Failure stories.* The Berkeley view of serverless computing lists cold starts, limits on running time and state, and the cost of steady heavy work as the main drawbacks of the model. Source: Jonas and others, "Cloud Programming Simplified: A Berkeley View on Serverless Computing", UC Berkeley technical report, 2019. Shahrad and others studied the invocation patterns of a large provider and found that many functions are called rarely, which is why cold-start policy matters. Source: "Serverless in the Wild", USENIX ATC, 2020. The details of both were checked in December 2026 (the works were not read again).

*Further reading.* The provider documentation for the platform you use, on execution limits and provisioned concurrency.

## 29.11 Summary: Cold starts fall on quiet hours and bursts, and the bill has a break-even

- Serverless runs code on demand, scales by starting instances, and bills per use.
- Cold starts fall on sparse traffic and on bursts; the day's p99 hides them.
- Provisioned instances and short start-up reduce cold starts; both have costs.
- Serverless is cheaper for low, spiky traffic; always-on servers win past a steady rate you can compute.

Further reading: Eric Jonas et al., "Cloud Programming Simplified: A Berkeley View on Serverless Computing", UC Berkeley technical report, 2019. Mohammad Shahrad et al., "Serverless in the Wild: Characterizing and Optimizing the Serverless Workload at a Large Cloud Provider", USENIX ATC, 2020.
