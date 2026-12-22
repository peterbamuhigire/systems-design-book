# Chapter 40 answer key: A video-lesson delivery network for rural schools

## Lab steps

- **Step 2.** Over 200,000 lesson views in a week, district edges holding 100 lessons answer 50.4% of views. Without a regional shield, every other view goes to the origin: 99,209 fetches. With the shield (600 lessons) between edges and origin, the origin sees 42,388: the shield answers the misses that several districts share.
- **Step 3.** With `--edge-size 400`, edges answer 71.1% of views, and the origin sees 57,791 fetches without the shield and 35,275 with it.
- **Step 4.** When lessons are checked for corrections an hour after they were fetched, refreshing while the teacher waits makes teachers wait on 135,881 views; stale-while-revalidate serves 36,672 of those at once from the stale copy and refreshes in the background, leaving 99,209 waits (the true misses). The origin sees the same 65,358 requests either way. With `--ttl-hours 6`: 104,233 waits against 99,209, 5,024 served stale, and 44,261 origin requests.
- **Step 5.** When all 200 schools open a new lesson within 5 seconds and an origin fetch takes 2 s, the origin is asked 77 times without coalescing and once when the shield and edges join fetches already in flight.

## Recall

1. An edge near the users answers most requests; a shield (a regional cache in front of the origin) answers the misses the edges have in common, so the origin and the expensive link to it carry less. The edge tier saves the users' waiting time; the shield tier saves the origin's work and the link's traffic.
2. Serve a stale copy at once and fetch a fresh one in the background, within a stated window (the stale-while-revalidate directive of Cache-Control).
3. When many requests miss on the same object at once, one fetch is made and the others wait for it (request coalescing, or collapsed forwarding).

## Apply

4. With no shield each of the 12 edges fetches the lesson: 12 × 300 MB = 3,600 MB (3.6 GB) crosses the link. With a shield that fetches it once, 300 MB crosses. The next day the shield re-checks with the ETag and the origin answers 304 Not Modified, so about 1 KB crosses the link; the edges' re-checks stop at the shield and cost the link nothing. The common wrong answer is 12 KB, forgetting that the shield makes the check once.

## Extend the lab

5. Measured with `python -m solutions.ch40_lesson_cdn.extensions`: of 65,358 origin requests in the week (with hourly checks), 22,955 re-check a stale copy. If each re-check downloads the 300 MB lesson, the week moves 19,607 GB from the origin; if re-checks ask "changed since?" and get a 1 KB 304 Not Modified, 12,721 GB.
6. Measured, with the shield: edges of 50, 100, 200, 400 and 800 lessons answer 40.3%, 50.4%, 60.7%, 71.1% and 80.6% of views, and the origin sees 42,454, 42,388, 41,009, 35,275 and 24,910 fetches. Small edges gain little at the origin because the shield already holds what they miss; edges must hold more than the shield shares to cut origin traffic.
7. Measured: without coalescing, the release costs 20 origin fetches when a fetch takes 0.5 s, 77 at 2 s and 200 at 5 s (every school); with coalescing, 1 in every case. The slower the origin, the more coalescing matters.

## Diagnose

8. The first viewer after the freshness time runs out is still served the stale copy at once, while the re-check runs in the background; only the viewer after that sees the correction. Before the freshness time runs out nobody is re-checking at all. A teacher can show the old lesson to a whole class, so for a serious correction purge the copy or shorten the freshness time instead of relying on stale serving.

## Interview question

9. Put an edge cache in each district (or school cluster) and a shield cache regionally in front of a single origin. Encode each lesson once into a few bitrates (Chapter 49) and cut it into segments that cache well. Set long freshness times for segments, which never change, and short ones with stale-while-revalidate and ETags for playlists. Coalesce requests at the shield. Pre-load the next week's lessons to edges at night when the link is idle, and let schools keep watching from the edge when the link to the capital is down.

## Write your own

10. A good answer contains: (a) the file size and the number of people; (b) the data over the link without and with a local copy, re-checks included; (c) a freshness time that suits how often the file changes.

    Sample: 40 pupils download a 50 MB past paper. Without a copy, 40 × 50 MB = 2,000 MB crosses the link. With one local copy, 50 MB does, plus five daily re-checks of about 1 KB each. A past paper does not change, so a day-old copy is safe.

    The common mistake is to download the whole file again at every check. A re-check only asks whether the file has changed.
