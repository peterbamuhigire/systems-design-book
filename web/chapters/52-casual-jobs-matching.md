---
title: "Matching casual workers with nearby jobs"
description: "Encode a location, search a cell and its neighbours and record a two-sided match once. A worked example, plain explanations and a lab to run yourself."
chapter: 52
part: 6
needs: [22, 44]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-22
---

*Needs: [Chapter 22](ch:22) (an index turns a search into a lookup) and [Chapter 44](ch:44) (a retried action must be safe to repeat). You will meet: geohash, mutual match. Time: about 1.5 hours to read, 1 hour for the lab.*

![A house painter in the foreground, seen from behind with a brush and a tin of paint, raises a hand. Across the street a woman at the open gate of her house raises her hand in reply.](../images/ch52-opening.svg)

**Opening picture.** The painter wants the work and the employer wants the painter. Both say yes at the same moment, and the service must record one match.

## 52.1 The problem: Find the workers near a job without measuring everyone, and record a match exactly once

A service connects households and small businesses with casual workers: a day of laundry, painting a room, a shift on a building site, carrying stock at the market. Employers post a job with a place and a pay; workers within a few kilometres see it and say yes; the employer says yes to a worker; when both have said yes, they are matched and can chat.

Two questions decide whether this works at city scale. How do you find the workers near a job without measuring the distance to every worker in the city? And how do you record a match exactly once when the employer and the worker say yes at the same moment?

## 52.2 Learning goals: Encode a location, search a cell and its neighbours and record a two-sided match once

By the end of this chapter you will be able to:

- encode a location as a geohash and explain what a shared prefix means;
- find points within a radius using a cell and its neighbours;
- choose a geohash precision for a search radius;
- explain how two simultaneous yeses can lose a match or double it;
- record a two-sided match exactly once.

## 52.3 Core ideas: A geohash, the neighbouring cells and a match row with a unique key

**Geohash.** Halve the range of longitude, then latitude, then longitude, and so on; write 1 for the upper half and 0 for the lower. Every 5 bits become one base-32 character. Each character added shrinks the cell, and points that share a prefix lie in the same cell, so a plain text index on the geohash becomes a location index.

*Neighbours.* A job near the edge of its cell has workers just across the edge. Looking in the job's cell and its 8 neighbours finds every worker within one cell side of the job, so the cell must be at least as large as the search radius.

This is drawn in Figure 52.1.

![A map of nine square geohash cells, each 4.9 km wide and labelled with its geohash, drawn from the lab's first job. The job stands near the left edge of the middle cell, s8p1w, which is shaded. A circle of 3 km around it crosses into the cells to its left and below. Dots are workers: of the 69 inside the circle, only 2 are in the job's own cell, and the other 67 are just across the edge. Looking in all nine cells finds all 69.](../images/ch52-figure-52-1.svg)

**Figure 52.1.** Searching nine cells finds workers just across a cell edge. The job sits near the left edge of its own cell, which holds only 2 of the 69 workers within 3 km. Source: section 52.3 and the lab in section 52.7.

**Mutual match.** A match needs two yeses. Each side's action has two steps: record my yes, and look for the other's. If both sides look before either records, neither sees the other and the match is lost; if both record first, both see the other and the match is announced twice. A match row with a unique key, created by an insert that fails if the row exists, makes it happen once.

*Takeaway.* Search the cell and its eight neighbours, and let a unique key decide the match, so no worker is missed and no match is announced twice.

## 52.4 Worked example: Five halvings of longitude and latitude give the bits 11000 and the character s

The steps in Table 52.1 build the first character of the geohash of a job at latitude 0.31, longitude 32.58.

**Table 52.1.** Building a geohash one bit at a time

| Bit | Range halved | Point is in | Bit value |
| --- | --- | --- | --- |
| 1 | longitude −180 to 180 | upper half (≥ 0) | 1 |
| 2 | latitude −90 to 90 | upper half (≥ 0) | 1 |
| 3 | longitude 0 to 180 | lower half (< 90) | 0 |
| 4 | latitude 0 to 90 | lower half (< 45) | 0 |
| 5 | longitude 0 to 90 | lower half (< 45) | 0 |

The bits 11000 are 24, and character 24 of the alphabet `0123456789bcdefghjkmnpqrstuvwxyz` is `s`. Carried on to six characters, the geohash is `s8p1v2`. Near the equator, precision 5 cells are 4.89 km square and precision 6 cells 0.61 km by 1.22 km.

*Steps to check the table.*

1. Longitude 32.58 is in the upper half of −180 to 180, so the first bit is 1.
2. Latitude 0.31 is in the upper half of −90 to 90, so the second bit is 1.
3. Longitude 32.58 is below 90, then below 45, and latitude 0.31 is below 45: the next three bits are 0, 0, 0.
4. The bits 11000 are 24, which is `s` in the alphabet.

*Try it with.* A job is at latitude −10, longitude 50. Work out its first five bits as in Table 52.1, and find the character in the alphabet.

## 52.5 Trade-offs in practice: Precision, geohash or tree, live locations and exact or rounded places

- *Precision.* Larger cells mean more candidates to measure; cells smaller than the radius miss workers. Choose cells at least as wide as the radius, searched with their neighbours, when the search radius is a few kilometres; choose smaller cells only when the radius is smaller too.
- *Geohash or a tree.* Geohash works with any ordered key index; a spatial tree (an R-tree or a quadtree) handles any radius but needs its own index.
- *Live locations.* Frequent location reports keep results fresh but cost index updates; update when the cell changes. Update on every change of cell when workers move often and jobs are urgent; choose a slower update when jobs are planned a day ahead.
- *Exact or approximate location.* Workers' homes should not be shown exactly; a rounded location is enough to rank by distance.

## 52.6 Common mistakes: Four ways a matching service misses workers or announces a match twice

- *Searching only the job's cell.* Workers across the edge are missed.
- *Fixed precision for every radius.* A 10 km search needs coarser cells than a 1 km search.
- *Check-then-act for matches.* Two simultaneous yeses each see nothing.
- *Announcing from both sides without a unique key.* Both people get two notifications and two chats.

## 52.7 The lab: Find nearby workers and record matches

*Goal.* For 200 jobs and 20,000 workers, find the workers within 3 km by scanning everyone, by the job's geohash cell and by the cell and its neighbours; then let 1,000 employer-worker pairs say yes at the same moment under three ways of recording a match.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch52_job_matching/matching_lab.py` in the companion repository. Workers cluster around 12 neighbourhoods of a city near the equator. Random choices use a fixed seed.

The search:

```python
def search(people, posts, radius_km=3.0, precision=5, cells="nine"):
    """For each job, the workers within the radius. 'scan' measures every worker;
    'own' looks only in the job's cell; 'nine' looks in the cell and its eight
    neighbours. Returns (found per job, distance calculations)."""
    index = defaultdict(list)
    for i, p in enumerate(people):
        index[encode(*p, precision)].append(i)
    found, work = [], 0
    for job in posts:
        if cells == "scan":
            candidates = range(len(people))
        else:
            keys = {encode(*job, precision)} if cells == "own" else neighbours(*job, precision)
            candidates = [i for k in keys for i in index[k]]
        work += len(candidates)
        found.append({i for i in candidates if km(job, people[i]) <= radius_km})
    return found, work
```

*Steps.*

1. Run `python -m labs.ch52_job_matching.matching_lab`.
2. Compare workers found, missed and distance calculations for the three searches; compare matches missed and doubled for the three ways of recording.
3. Use cells smaller than the radius: `--precision 6`.

*Results to expect.* Table 52.2 gives the results (from the lab, default seeds).

**Table 52.2.** Lab results: find nearby workers and record matches

| Run | Result |
| --- | --- |
| Part A, measure every worker | 126,320 found; 4,000,000 distance calculations |
| Part A, the job's cell only | 73,974 found, 52,346 missed; 111,109 calculations |
| Part A, cell and 8 neighbours | 126,320 found, 0 missed; 824,698 calculations |
| Part B, check then write | 683 matches missed |
| Part B, write then check | 0 missed; 683 announced twice |
| Part B, insert the match once | 0 missed; 0 announced twice |
| `--precision 6` | cell and 8 neighbours: 95,648 missed |

Nine cells find everyone with a fifth of the work; one cell misses 41% of the pairs; and of the three ways to record a yes, only the unique match row is both complete and single.

This is drawn in Figure 52.2. Each search has two measures: the number of distance calculations it makes, and the number of job-worker pairs it misses out of the 126,320 within 3 km.

![Three searches for the workers within 3 km of 200 jobs, each with two bars. Measuring every worker takes 4,000,000 distance calculations and misses none. The job's cell alone takes 111,109 but misses 52,346 of the 126,320 pairs of a job and a worker within 3 km of it. The cell and its eight neighbours take 824,698 and miss none. Both scales start at zero.](../images/ch52-figure-52-2.svg)

**Figure 52.2.** Searching the cell and its neighbours misses nobody for about a fifth of the work. The job's cell alone is cheaper still, but it misses 52,346 of the 126,320 job-worker pairs. Source: the lab in section 52.7.

*When your result differs.* The workers are placed with a fixed seed, so Table 52.2 must match exactly. If it differs, check that you left `--precision` at its default; `--precision 6` should give the last row's 95,648 misses.

*Limits of the lab.* Distances are measured on a flat grid near the equator, and the two answers of a match are simulated in one process. The lab has no real database with a unique key, no workers who move and no cells near the poles or the date line.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can compute the first character of a geohash by hand.
- [ ] I can say why precision 6 misses workers even with nine cells.
- [ ] I can list an interleaving of the four steps that loses a match.

## 52.8 Exercises and review questions: Recall the mechanisms, encode a point, extend the lab

The answers are under Chapter 52 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What does a geohash encode, and why does a shared prefix mean nearby?
2. Why search the neighbouring cells?
3. How can two simultaneous yeses produce no match, or two?

*Apply*

4. Using the method of Table 52.1, find the first character of the geohash of a point at latitude -1.29, longitude 36.82.

*Extend the lab*

5. For radii of 1, 3 and 10 km, choose the finest safe precision and measure the misses and the work.
6. If the two yeses come up to 0.1, 1 and 10 seconds apart, how often does check-then-write miss a match?
7. Workers walk 200 m a minute. How often does a worker's cell change at precisions 5, 6 and 7?

*Diagnose*

8. A team stores each worker's cell at precision 6 and searches jobs within 3 km using only the job's cell and its 8 neighbours. They say the nine cells always cover the radius. Find the error.

*Interview question*

9. "Design a service that matches casual workers with short jobs near them, where both sides must accept."

*Write your own*

10. Choose a town where people look for someone nearby: a plumber, a rider or a tutor. Set a search radius and estimate the providers and the area. Pick geohash precision 5 or 6, then estimate how many providers a nine-cell search measures.

## 52.9 Design record: A decision record for the matching service

The artefact here is a decision record (template in Appendix A). Table 52.3 fills one from the lab results and the answer-key extensions.

**Table 52.3.** Decision record for the matching service

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Search | Geohash precision 5, the job's cell and its 8 neighbours | All 126,320 pairs found for 824,698 calculations, against 4,000,000 to measure everyone; the job's cell alone misses 52,346 pairs (from the lab, default seed) | The radius grows past the cell side |
| Precision | 5 for radii of 1 and 3 km; 4 for 10 km | At 10 km precision 4 needs 3,999,842 calculations, close to measuring everyone; precision 6 misses 95,648 pairs at 3 km (from the lab and `solutions/ch52_job_matching/extensions.py`) | Searches over wide areas dominate; use a grid sized to the radius or a tree |
| Location updates | Update a worker's index entry only when the cell changes | A walker changes cell in 4.8% of minutes at precision 5, 29.5% at precision 6 and 100% at precision 7 (from the answer-key extensions) | Workers move much faster, for example on motorcycles |
| Match record | Record the yes first, then insert the match under a key that can exist once | Check-then-write misses 683 of 1,000 matches; write-then-check announces 683 twice; the unique match row misses none and doubles none (from the lab) | Matches span more than one database |

Now do the same for your own system.

## 52.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Keep the geohash in an ordered index, such as the primary key of a table of workers by cell, so that a cell lookup is a range read ([Chapter 22](ch:22)). Round the stored location so that a worker's home is not exposed, and show distance bands, not points. Make each yes a request that is safe to repeat ([Chapter 44](ch:44)), and create the match in the same transaction as the second yes. Close a job when it is filled so that searches skip it. Notifications and the chat follow from the match event. Identity checks, ratings and a way to report a job are part of the product, and payment can use the job id as its idempotency key.

*Review checklist.*

- Is the cell at least as large as the search radius?
- Does the search include the eight neighbouring cells?
- Is the index updated only when the cell changes?
- Is a yes recorded before the other side is checked?
- Can a match row exist only once for a job and worker?
- Are stored locations rounded, and are filled jobs closed?

*Failure stories.* The lab's own first matcher checked for the other side's yes before recording its own: with 1,000 pairs saying yes at the same moment it missed 683 matches, and the missed pairs never learned of them (from the lab, default seed). Source: the lab, not an outside incident.

*Further reading.* Gustavo Niemeyer, geohash.org, 2008 (the geohash and its base-32 alphabet). G. M. Morton, "A Computer Oriented Geodetic Data Base and a New Technique in File Sequencing", IBM, 1966 (the interleaved bits behind it).

## 52.11 Summary: A geohash with its neighbours and a unique match row each remove one failure

- A geohash turns a location into a prefix you can index; search the cell and its 8 neighbours, with cells at least the radius.
- Check-then-act loses matches under concurrency; write first and create the match under a unique key.
- Update a moving person's index entry only when their cell changes.

Further reading: Gustavo Niemeyer, geohash.org, 2008 (the geohash and its base-32 alphabet). G. M. Morton, "A Computer Oriented Geodetic Data Base and a New Technique in File Sequencing", IBM, 1966 (the interleaved bits behind it).
