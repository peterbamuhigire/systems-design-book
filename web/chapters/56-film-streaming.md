---
title: "A streaming service for local films"
description: "Decide what each region's servers hold tonight and which server each viewer uses. Fill servers from a forecast, steer viewers and split the catalogue."
chapter: 56
part: 6
needs: [40, 45, 49]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter 40](ch:40) (caches near the viewer), [Chapter 45](ch:45) (placing data across servers) and [Chapter 49](ch:49) (a film stored once in several bitrates). You will meet: predictive fill, steering, shared hot set. Time: about 1.5 hours to read, 1 hour for the lab.*

![Night in a small town. On the left a family of four, seen from behind, watches a film on a small television in a lit room. On the right a man carries three film reels from the open back of a van to a shop, where the shopkeeper waits at the lit door.](../images/ch56-opening.svg)

**Opening picture.** Film reels reach the shop at night, ready for tomorrow's viewers. A film service also fills its local servers overnight.

## 56.1 The problem: Decide what each region's servers hold tonight and which server each viewer uses

A service streams films made in the region: dramas, comedies and series in five languages. Viewers in each region mostly watch films in their own language, and every week a few new releases take a large share of views. Carrying every stream from one central origin across the backbone at 21:00 is slow and expensive, so the service places servers inside internet providers in each region, with room for a tenth of the catalogue.

Two decisions shape the service: what to put on each region's servers before tomorrow's viewers arrive, and which of a city's servers each viewer should use. The question: what should each region's servers hold tonight, and which server should each viewer use?

## 56.2 Learning goals: Fill servers from a forecast, steer viewers and split the catalogue

By the end of this chapter you will be able to:

- fill edge servers overnight from a forecast instead of on demand;
- show why a forecast needs known future events, such as releases;
- steer viewers to a server that has the film and has room;
- decide which films to copy to every server and which to split;
- compare off-peak and peak-time copying.

## 56.3 Core ideas: A forecast fill, steering that checks room and a shared hot set

**Predictive fill.** A nightly copy of the films a region is expected to watch onto its servers, chosen from yesterday's regional views and scheduled releases. At night the links into each provider are idle. On-demand caching instead copies a film on its first miss, at peak time, and evicts something that may be wanted again.

**Steering.** The choice, at the moment a viewer presses play, of the server that will stream the film. A steering service returns a server that has the film and spare capacity, preferring one close to the viewer; the player falls back to others, then to the origin.

**Shared hot set.** The few films that would overload one server, copied to every server in a city so that their viewers spread across all of them.

*Long tail.* Servers in one city can hold the same films or different ones. The same films are simple, but the city then holds no more films than one server; different films give more choice, but a hit film's viewers all land on one server. Copying the few films that would overload a server to every server and splitting the rest gets most of both (Figure 56.1).

![A viewer's phone asks the steering service, which picks a server that has the film and has room and answers with its name, Server 3; the phone then plays from Server 3. Four servers each hold 300 films: the same 60 hottest films, shaded, and a different slice of 240 from the long tail. Below, four bars give the expected streams when films are only split by hash: 1,733, 432, 444 and 775, against a line at the 1,000 streams a server can carry; the server with the top film is over it. With the split alone the city holds 1,200 films and 900 streams go to the origin; with the hot set on every server it holds 1,020 and 259 go to the origin.](../images/ch56-figure-56-1.svg)

**Figure 56.1.** Every server in the city holds the hottest films, and the rest are split between them. The bars show why: with a split alone, one server is asked for far more than its limit. Source: section 56.3 and the lab in section 56.7.

*Takeaway.* Fill servers overnight from a forecast, steer each viewer to a server with room, and copy only the hottest films everywhere, so peak traffic stays off the origin.

## 56.4 Worked example: Splitting 1,200 films by hash puts 1,733 expected streams on the server with the top film

How much load does the most popular film bring, if the 1,200 most watched films are split across 4 servers by hash, with 3,600 streams in the city? Table 56.1 gives the expected figures.

**Table 56.1.** One popular film overloads the server that holds it

| Quantity | Value |
| --- | --- |
| The top film's expected streams | 967 of 3,600 |
| The next four films | 242, 107, 97 and 69 |
| Expected streams on the server that holds the top film | 1,733 |
| Expected streams on the other three | 432, 444 and 775 |
| Capacity per server | 1,000 |

The server with the top film is asked for 733 more streams than it can carry while the others have room (the lab's expected\_load function computes these figures). The four servers' figures add up to 3,384; the other 216 streams are for films that no server holds. Put the top film on every server and its 967 streams spread over all four.

*Steps to check the table.*

1. The server holding the top film is asked for 1,733 streams and carries 1,000, so it is 1,733 − 1,000 = 733 over.
2. With the top film on all four servers, each takes about 967 ÷ 4 ≈ 242 of its streams.
3. That server's load falls to about 1,733 − 967 + 242 = 1,008, close to its capacity of 1,000.

*Try it with.* A film is expected to draw 1,200 streams in the city, and a server carries 1,000. What is the smallest number of servers that must hold it, and how many streams does each then carry?

## 56.5 Trade-offs in practice: Forecast or reaction, copies or a split, and how precisely to steer

- *Forecast or react.* A forecast fills at night and can include releases; reacting needs no forecast but copies at peak. Choose a forecast that includes new releases when they take a large share of views; choose reacting when you have no forecast you trust.
- *Replicate or split.* Copies everywhere spread load; splitting stores more distinct films. Copy a few films everywhere when they take most of the load; split the long tail of less-watched films by hash.
- *Steering precision.* Steering on live load needs fresh reports from every server; steering on location alone is simple and overloads.
- *Disk or forecast.* A better forecast can be worth as much as a bigger disk.

## 56.6 Common mistakes: Four ways a film service fills its servers or steers its viewers badly

- *Filling from yesterday only.* Tomorrow's releases are missing.
- *National top lists for regional servers.* Each region watches its own languages.
- *Steering to the nearest server only.* It fills while others idle.
- *Splitting the hottest films.* One server carries a hit alone.

## 56.7 The lab: Fill the servers and steer viewers

*Goal.* Fill a region's servers four ways and measure the share of tomorrow's views they serve; steer 3,600 concurrent streams in a city with four servers four ways and count the streams sent to the origin.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch56_film_streaming/film_lab.py` in the companion repository. 3,000 films in 5 languages; each region watches its own language five times as much; 10 releases take a quarter of tomorrow's views. Each server holds 300 films and 1,000 streams. Random choices use a fixed seed.

The steering loop:

```python
    load = [0] * servers
    to_origin = 0
    for _ in range(streams):
        film = rng.choices(range(FILMS), weights=weights)[0]
        home = rng.choices(range(servers), weights=near)[0]
        have = [s for s in range(servers) if film in holds[s]]
        if policy == "nearest":
            choice = home if film in holds[home] and load[home] < slots else None
        else:
            free = [s for s in have if load[s] < slots]
            choice = min(free, key=lambda s: (load[s], s != home)) if free else None
        if choice is None:
            to_origin += 1
        else:
            load[choice] += 1
    return to_origin, len(set().union(*holds))
```

*Steps.*

1. Run `python -m labs.ch56_film_streaming.film_lab`.
2. Compare the four fills, then the four ways of placing films and steering viewers.
3. Double the servers' disks and lower the load: `--capacity 600 --streams 3000`.

*Results to expect.* Table 56.2 gives the results (from the lab, default seeds).

**Table 56.2.** Lab results: fill the servers and steer viewers

| Run | Result |
| --- | --- |
| Part A, on-demand caching | 74.8% of views served locally |
| Part A, yesterday's national top 300 | 54.6% |
| Part A, yesterday's regional top 300 | 57.1% |
| Part A, regional top 290 + 10 releases | 81.8% |
| Part B, nearest server, same 300 films | 851 streams to the origin; 300 films in the city |
| Part B, least-loaded server, same 300 films | 690; 300 films |
| Part B, 1,200 films split by hash | 900; 1,200 films |
| Part B, top 60 everywhere + the rest split | 259; 1,020 films |
| `--capacity 600 --streams 3000` | regional + releases 87.9%; hot set + split: 53 to the origin, 2,220 films |

Releases make the difference in Part A: without them, a forecast is worse than reacting. In Part B, the hot set plus split sends under two-fifths as many streams to the origin as the best same-everywhere layout, with more than three times the films.

*When your result differs.* The catalogue, views and releases use a fixed seed, so Table 56.2 must match exactly. If it differs, check that you left `--capacity` and `--streams` at their defaults; only the last row changes them.

*Limits of the lab.* The films, languages and views are made up, and streams are counted, not played. Every film takes the same space, the overnight copy is assumed to finish, and no server fails. On-demand caching starts the day with yesterday's films already on the servers; reversing their starting order changes its share only from 74.8% to 74.9%.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can say why the national top 300 does worst.
- [ ] I can explain why splitting all films by hash sends more streams to the origin than keeping the same films everywhere.
- [ ] I can say what on-demand caching costs that the hit rate does not show.

## 56.8 Exercises and review questions: Recall the mechanisms, size a hot set, extend the lab

The answers are under Chapter 56 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What is predictive fill, and when does it run?
2. Why does a film missing from a region's servers cost more than a local one?
3. What does a steering service choose, and from what?

*Apply*

4. In Table 56.1 the server that holds the top film carries 1,733 streams, of which 967 are the top film. Put the top film on 2 servers, then on all 4, and spread its 967 streams evenly. How many streams does each copy carry, and is a server that carries 766 streams of other films then within its 1,000?

*Extend the lab*

5. Try servers that hold 150, 300 and 600 films. How do on-demand caching and the regional fill compare, and what does the forecast lose if the 10 known releases are left out?
6. Copy the top 20, 60 or 150 films to every server. Which sends fewest streams to the origin?
7. How many GB does the overnight fill copy, against the GB on-demand caching copies at peak time?

*Diagnose*

8. A team fills each region's servers overnight with yesterday's regional top films and says that is the best forecast, so no list of new releases is needed. Find the error.

*Interview question*

9. "Design a film-streaming service for viewers across several regions, with servers inside internet providers."

*Write your own*

10. Take a business or service with several branches, such as a pharmacy or library. Estimate tomorrow's requests for its most wanted item and one branch's limit. Compare keeping that item at one branch with keeping it at all. Which known event would change your forecast?

## 56.9 Design record: A decision record for the film service

The record for this service is an order for tonight's copy job. It says what each region's servers receive and which films go to all of them. Filling from regional views plus scheduled releases served 81.8% of views locally, against 74.8% for copying on demand. Table 56.3 gives the evidence in the Appendix A template.

**Table 56.3.** Decision record for the film service

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Fill | Overnight, from the region's top 290 films plus the 10 scheduled releases | Serves 81.8% of views locally, against 74.8% for on-demand caching and 54.6% for a national top 300 (from the lab) | Releases are not known a day ahead |
| Copy volume | Fill at night, when links are idle | Copies 200 GB at night, against 252,112 GB at peak time for on-demand caching (from the answer-key extensions) | Night links are no longer idle |
| Steering | A server that has the film and room, preferring a near one | Sends 690 streams to the origin, against 851 for nearest-only (from the lab) | Servers cannot report their load in time |
| Placement | Start with the top 60 films on every server, as in Figure 56.1, and split the rest | 259 streams to the origin with 1,020 films, against 900 with 1,200 films for a hash split (from the lab) | The next fill: a top 20 sent only 219 and a top 150 sent 372 (from the answer-key extensions). Also when a new hit overloads one server |
| Disk | Improve the forecast before buying bigger disks | A forecast fill at 150 films a server serves 75.4%, as much as on-demand caching at 300 films (74.8%), on half the disk (from the answer-key extensions) | The forecast stops improving the hit rate |

Work out which films would overload one of your own servers and copy only those everywhere. Of the three sizes tried here, 20 films did better than 60.

## 56.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Keep an origin that can serve every film, because a new server, a failed disk or a wrong forecast sends viewers there ([Chapter 40](ch:40)). Report each server's load to the steering service every few seconds, and let the player fall back down a ranked list. Encode each film into several bitrates and copy only the rungs a region plays ([Chapter 49](ch:49)). Measure the share of views served locally every day and compare it with the forecast's promise. Check the copy job finishes before the evening peak, and alert when it does not. Watch for a release that is far bigger than forecast, and have a rule that copies it to every server within the hour.

*Review checklist.*

- Is each region filled from its own views plus known releases?
- Does the fill run when links are idle, and does it finish before the evening peak?
- Does steering choose a server that has the film and room?
- Are the films that would overload a server on every server?
- Can the origin serve a film no server holds?
- Is the share of views served locally measured every day?

*Failure stories.* Filling every region with the same national top 300 served 54.6% of views locally, below the 74.8% of plain on-demand caching (from the lab, default seed).

*Further reading.* Erik Nygren, Ramesh Sitaraman and Jennifer Sun, "The Akamai Network: A Platform for High-Performance Internet Applications", ACM SIGOPS Operating Systems Review 44(3), 2010 (mapping users to servers). Chapter 40 covers caches, shields and revalidation.

## 56.11 Summary: A forecast fill, steering that checks room and a shared hot set each cut origin traffic

- Fill regional servers overnight from regional views plus known releases.
- Steer each viewer to a server that has the film and room, not just the nearest.
- Replicate the few films that would overload one server; split the long tail.
