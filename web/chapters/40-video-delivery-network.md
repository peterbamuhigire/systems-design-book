---
title: "A video-lesson delivery network for rural schools"
description: "Tier the caches, serve stale safely and make a release cost one fetch, in a chapter with a worked example, plain explanations and a lab you run yourself."
chapter: 40
part: 5
needs: [14, 15, 23]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-21
---

*Needs: [Chapter 14](ch:14) (a cache keeps popular answers close), [Chapter 15](ch:15) (a cache has a freshness time) and [Chapter 23](ch:23) (a request can be repeated safely). You will meet: edge cache, origin shield, stale-while-revalidate, conditional request. Time: about 1.5 hours to read, 1 hour for the lab.*

## 40.1 The problem: Stream lessons to 200 schools over one slow, costly link, and keep them correct

A ministry records lessons by its best teachers and streams them to 200 rural schools in 20 districts. The link from each district to the capital is slow and expensive; inside a district, a server at the district office can reach the schools quickly. Lessons are watched unevenly: this week's mathematics lesson by everyone, last term's history by a few. Teachers fix mistakes in lessons, so copies must be re-checked, and a new lesson released on Monday morning is opened by every school at 08:00.

The design is a small content delivery network: where to keep copies, how many layers of cache, and how to keep them fresh without making teachers wait. The question: where should copies of a lesson sit, and how do we keep them fresh without making a teacher wait?

## 40.2 Learning goals: Tier the caches, serve stale safely and make a release cost one fetch

By the end of this chapter you will be able to:

- arrange caches in tiers, and say what each tier saves;
- explain an origin shield and measure its effect on origin traffic;
- use stale-while-revalidate so re-checking does not make users wait;
- prevent a thundering herd on a new release with request coalescing;
- use conditional requests (ETags and 304 replies) to make re-checks cheap.

## 40.3 Core ideas: Tiers share fetches, stale copies hide re-checks and coalescing tames a release

**Edge cache.** An edge cache sits near the users and answers the popular lessons; its misses go up a tier.

**Origin shield.** An origin shield is a regional cache in front of the origin. Without it, every edge goes straight to the origin, and twenty districts fetch the same lesson twenty times over the expensive link. The shield answers the misses the districts share, so the origin sees each popular lesson about once.

*Freshness.* A cached copy is fresh for a set time (Cache-Control max-age), then must be re-checked. Re-checking while the teacher waits puts the origin's latency in front of the class.

**Stale-while-revalidate.** With stale-while-revalidate, the edge serves the stale copy at once and re-checks in the background; the next viewer gets the fresh one.

**Conditional request.** A conditional request asks whether the copy has changed. A re-check can ask "has this changed since the version I have?" (If-None-Match with the copy's ETag). If not, the origin answers 304 Not Modified in a few hundred bytes instead of sending the whole video.

*Thundering herd.* When a new lesson is released and every school opens it at once, every edge misses together. If each miss becomes an origin fetch, the origin gets as many requests as there are schools at the worst moment. Coalescing makes later requests wait for the fetch already in flight.

This is drawn in Figure 40.1.

*Diagram 40.1: Edges answer half the views; the shield halves what is left for the origin (the lesson network · edges, a regional shield, the origin).*

![Three school edges send misses to a regional shield, which keeps each lesson and coalesces repeated misses, and the shield sends few fetches to the origin in the capital. Edges answer 50.4 percent of views, and origin fetches fall from 99,209 to 42,388 with the shield. Data over the link falls from 900 GB to 45 GB, or 9 GB pre-loaded at night.](../images/ch40-figure-40-1.svg)

**Figure 40.1.** Edges answer half the views and the shield halves what is left for the origin. Source: section 40.3.

Each tier answers what it can and sends the rest up; the shield is what keeps the capital's link quiet.

*Takeaway.* Let a regional shield answer the misses the districts share, serve stale copies while re-checking in the background, and coalesce misses so a release sends one fetch, not one per school.

## 40.4 Worked example: 900 GB over the link without a shield, 45 GB or less with one

A lesson is 300 MB. Suppose 20 districts each need this week's 30 popular lessons once a day for five days (assumptions). Table 40.1 compares three designs.

**Table 40.1.** Data over the link to the capital: no shield, shield and night pre-load

| Design | Lessons fetched from the origin | Data over the link to the capital |
| --- | --- | --- |
| Each edge fetches each lesson each day | 20 × 30 × 5 = 3,000 | 900 GB |
| Shield keeps each lesson; edges fetch from it | 30 × 5 = 150 (re-checks) | 45 GB, or almost none with 304 replies |
| Lessons pre-loaded to the shield at night | 30 | 9 GB, at night |

The shield turns twenty copies of every fetch into one, and conditional re-checks turn most of those into a few bytes.

*Steps to check the table.*

1. Without a shield, each of 20 edges fetches each of 30 lessons on each of 5 days: 20 × 30 × 5 = 3,000 fetches, which is 900 GB at 300 MB each.
2. With a shield, only the shield fetches from the origin: 30 × 5 = 150 re-checks, or 45 GB if every one is a full copy.
3. With a night pre-load, each lesson crosses the link once: 30 × 300 MB = 9 GB.

*Try it with.* There are 10 districts, 20 popular lessons of 200 MB, and 5 days. How much data crosses the link to the capital with no shield, and with a shield that keeps each lesson?

## 40.5 Trade-offs: Freshness against load, stale serving, cache size and push or pull

- *Freshness against load.* Short freshness times spread corrections quickly and cause more re-checks. Choose this when corrections must reach schools within hours (short freshness times); choose long ones when lessons rarely change.
- *Stale serving.* Stale-while-revalidate hides latency and may show a version one re-check old; set a limit on how stale.
- *Cache size.* Bigger edges answer more views; the origin only notices once edges hold more than the shield already covers.
- *Push or pull.* Pre-loading popular lessons at night uses idle links; pulling on demand needs no forecast. Choose this when the popular lessons are known in advance and the link is idle at night (push); choose pull when demand is hard to forecast.

## 40.6 Common mistakes: Four ways a lesson network wastes its slow link

- *No shield.* Every district fetches the same popular lesson over the expensive link.
- *Re-checks that download the whole file.* Use ETags and 304 replies.
- *No coalescing.* A release turns into a burst of identical origin fetches.
- *One freshness time for everything.* Video segments never change; playlists and lesson lists do.

## 40.7 The lab: Serve a week of views, re-check hourly and release a lesson to every school

*Goal.* Serve a week of lesson views through district edges with and without a shield; re-check lessons hourly with and without stale-while-revalidate; and release a new lesson to every school at once.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch40_lesson_cdn/cdn_lab.py` in the companion repository. The simulation uses 2,000 lessons with Zipf popularity and a fixed seed; edges and the shield are least-recently-used (LRU) caches.

What an edge does with a fresh, stale or missing lesson:

```python
    for now, school, lesson in requests:
        edge = edges[school % DISTRICTS]
        state = edge.look(lesson, now)
        if state == "fresh":
            out["edge_hit"] += 1
            continue
        if state == "stale" and swr:
            out["served_stale"] += 1  # the teacher gets the stale copy at once
            fetch_from_above(lesson, now)        # refreshed in the background
            edge.put(lesson, now)
            continue
        out["waited"] += 1                       # the teacher waits for the fetch
        fetch_from_above(lesson, now)
        edge.put(lesson, now)
```

*Steps.*

1. Run `python -m labs.ch40_lesson_cdn.cdn_lab`.
2. In Part A, compare origin fetches with and without the shield.
3. Give the edges more room: `--edge-size 400`.
4. In Part B, compare the views on which teachers wait, with and without stale-while-revalidate; then re-check every six hours: `--ttl-hours 6`.
5. In Part C, count origin fetches for the Monday release with and without coalescing.

*Results to expect.* Table 40.2 gives the results (from the lab, default seeds).

**Table 40.2.** Lab results: shield, stale-while-revalidate and coalescing

| Run | Result |
| --- | --- |
| Part A | edges answer 50.4%; origin fetches 99,209 without the shield, 42,388 with it |
| `--edge-size 400` | edges answer 71.1%; origin 57,791 without, 35,275 with |
| Part B, hourly re-checks | teachers wait on 135,881 views; with stale-while-revalidate 99,209 (36,672 served stale); origin 65,358 either way |
| `--ttl-hours 6` | waits 104,233 against 99,209 (5,024 served stale); origin 44,261 |
| Part C | 77 origin fetches without coalescing, 1 with |

The shield cuts origin traffic by more than half, stale-while-revalidate removes every wait that is only a re-check, and coalescing turns a release into one fetch.

*When your result differs.* The seed is fixed, so every count in Table 40.2 must match exactly. If they differ, check `--edge-size` and `--ttl-hours` against their defaults for the main run.

*Limits of the lab.* The lab counts fetches, not bytes or seconds, and a view is a single request. There is no link failure, no partial download of a video, and no schools going offline, which a rural network has often.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can say why the edges' hit ratio does not change when the shield is added.
- [ ] I can say which waits stale-while-revalidate removes and which it cannot.
- [ ] I can explain the 77 fetches in Part C.

## 40.8 Exercises: Recall the pieces, count the link, extend the lab

The answers are in `solutions/ch40_lesson_cdn/ANSWERS.md`.

*Recall*

1. What does a shield do that edges cannot, and what does each of the two cache tiers save?
2. What is stale-while-revalidate, and what does a viewer see?
3. What is request coalescing, and when does it matter?

*Apply*

4. A new 300 MB lesson is fetched once by each of 12 district edges. How much data crosses the link to the capital with no shield, and with a shield that fetches it once? The next day each edge re-checks the lesson through the shield, the shield re-checks it once, and it has not changed (a 1 KB 304 reply). How much crosses the link then?

*Extend the lab*

5. Of the week's origin requests with hourly re-checks, how many re-check a stale copy? How much data crosses the link if each downloads the 300 MB lesson, and if each gets a 1 KB 304 reply?
6. With the shield, measure the edge hit ratio and origin fetches for edges of 50, 100, 200, 400 and 800 lessons.
7. Without coalescing, how many origin fetches does the release cause when a fetch takes 0.5, 2 and 5 seconds?

*Diagnose*

8. A team turns on stale-while-revalidate and says that once a correction is published, the next viewer sees the corrected lesson. Find the error.

*Interview question*

9. "Design video delivery for rural schools over slow, expensive links to the capital, so that new lessons arrive on time and corrections spread."

## 40.9 Design record: A decision record for the lesson network

The artefact here is a decision record (template in Appendix A). Table 40.3 fills one from the lab results and the answer-key extensions.

**Table 40.3.** Decision record for the lesson network

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Tiers | District edges plus a regional shield | The origin sees 42,388 fetches with the shield against 99,209 without it; edges answer 50.4% either way (from the lab) | The shield itself becomes the bottleneck |
| Edge size | At least as large as the shield shares | Edges of 50 to 800 lessons answer 40.3% to 80.6% of views, but the origin falls from 42,454 to 24,910 fetches only as edges grow past 200 (from `solutions/ch40_lesson_cdn/extensions.py`) | Disk at the schools costs more than the link |
| Freshness | Stale-while-revalidate with a stated window | 135,881 waiting views fall to 99,209, with 36,672 served stale; the origin sees 65,358 either way (from the lab) | A correction must reach classes at once |
| Re-checks | Conditional, with ETags | 19,607 GB if each re-check downloads the lesson, 12,721 GB with 304 replies (from the extensions) | Lessons change more than they stay |
| Release | Coalesce at the shield and edges | 77 origin fetches without coalescing, 1 with; 20 to 200 as a fetch slows from 0.5 s to 5 s (from the lab and the extensions) | Never |
| Pre-loading | Next week's lessons to the shield at night | A choice, not a measurement: it uses an idle link and needs a forecast of popularity | The forecast is often wrong |

Now do the same for your own system.

## 40.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Give video segments long freshness times, since they never change, and playlists short ones. Put a limit on how stale a served copy may be. Let a school keep watching from its edge when the link to the capital is down, and pre-load next week's lessons while the link is idle. Name each file by a hash of its content, so a corrected lesson is a new file and no old copy can be mistaken for it. Watch the shield's hit ratio and the bytes over the link, because they are the numbers that cost money.

*Review checklist.*

- Is there a shield between the edges and the origin?
- Do re-checks use ETags and 304 replies?
- Does stale-while-revalidate have a limit?
- Do misses on the same lesson coalesce?
- Do segments and playlists have different freshness times?
- Can a school watch while the link is down?
- Is the next week's popular content pre-loaded at night?
- Is the shield's hit ratio measured?

*Failure stories.* RFC 5861 exists because caches that had to wait for the origin on every expired copy made users wait for a check that usually found nothing changed; the stale-while-revalidate directive was written to remove that wait. Source: RFC 5861, *Hypertext Transfer Protocol (HTTP) Cache-Control Extensions for Stale Content*, 2010, recalled and not re-fetched in this run (December 2026); no numbers are taken from it.

*Further reading.* RFC 9111, *HTTP Caching*, 2022. RFC 5861, 2010.

## 40.11 Summary: Tier the caches, serve stale while re-checking and coalesce a release

- Edges answer the popular content; a shield answers what the edges share.
- Serve stale while re-checking; make re-checks conditional.
- Coalesce misses so a release costs one fetch.

Further reading: RFC 9111, *HTTP Caching*, 2022. RFC 5861, *HTTP Cache-Control Extensions for Stale Content*, 2010 (stale-while-revalidate).
