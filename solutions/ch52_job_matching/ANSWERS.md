# Chapter 52 answer key: Matching casual workers with nearby jobs

## Lab steps

- **Step 2.** For 200 jobs and 20,000 workers with a 3 km radius, measuring every worker finds 126,320 worker-job pairs in range and takes 4,000,000 distance calculations. Looking only in each job's geohash cell (precision 5, cells 4.89 km square here) takes 111,109 calculations but misses 52,346 pairs, the workers just across a cell edge. Looking in the cell and its 8 neighbours finds all 126,320 with 824,698 calculations, about a fifth of the scan. For matches, when employer and worker say yes at the same moment, checking for the other's yes before recording your own misses 683 of 1,000 matches; recording first and then checking misses none but announces 683 twice; recording first and inserting the match under a key that can exist only once gives every match exactly once.
- **Step 3.** With `--precision 6` the cells are 0.61 km by 1.22 km, smaller than the 3 km radius, so even the nine cells miss 95,648 pairs: the cell must be at least as large as the radius.

## Recall

1. A geohash interleaves the bits of longitude and latitude and writes them in base 32; points that share a longer prefix are in the same, smaller cell, so a prefix lookup finds nearby points.
2. A point near the edge of its cell has neighbours in the next cell; searching the cell and its 8 neighbours covers every point within one cell side.
3. (Goal: how two simultaneous yeses lose or double a match.) A match needs both sides' yes. If each side checks before recording, two simultaneous yeses each see nothing; if each records before checking, both may see the other and announce twice; a unique match row (or an atomic check-and-set) settles it once.

## Apply

4. Longitude -180 to 180: 36.82 is in the upper half (bit 1). Latitude -90 to 90: -1.29 is in the lower half (bit 0). Longitude 0 to 180: 36.82 is below 90 (bit 0). Latitude -90 to 0: -1.29 is above -45 (bit 1). Longitude 0 to 90: 36.82 is below 45 (bit 0). The bits 10010 are 18, and character 18 of the alphabet is `k`.

## Extend the lab

5. Measured with `python -m solutions.ch52_job_matching.extensions`: for radii of 1, 3 and 10 km the finest safe precision is 5, 5 and 4, with no misses and 824,698, 824,698 and 3,999,842 distance calculations. Precision steps are coarse (each step divides a side by 4 or 8), so a 10 km search over one city covers nearly every worker; for wide searches, a grid sized to the radius or a tree index does better.
6. Measured over 100,000 pairs with each side's check and write 5 ms apart: if the two yeses come up to 0.1, 1 and 10 s apart, check-then-write misses 9.74%, 1.05% and 0.09% of matches. Rare, but at thousands of matches a day it happens daily, and the missed pair never learns of the match.
7. Measured: a worker walking 200 m a minute changes cell in 4.8% of minutes at precision 5, 29.5% at precision 6 and 100% at precision 7. Finer cells mean more index updates; update only when the cell changes, not on every location report.

## Diagnose

8. Nine cells cover the radius only when a cell side is at least as long as the radius. At precision 6 the cells are 0.61 km by 1.22 km, smaller than 3 km, so from the middle of a cell nine cells reach only 0.92 km one way and 1.83 km the other, and miss most pairs in range (Lab step 3: 95,648 missed). Pick the finest precision whose cell is at least the radius (Extend 5), or search more rings of cells.

## Interview question

9. Workers share their location (approximately, for privacy) and skills; employers post jobs with a place, pay and time. Workers and jobs are indexed by geohash and skill; a worker's feed is the nearby open jobs from the cell and its neighbours, ranked by distance, pay and fit. A yes from either side is recorded idempotently; a match is a row keyed by (job, worker) created once, which triggers notifications and opens a chat (Chapter 48). Jobs close when filled, so the search excludes them. Ratings after each job feed ranking, and payment can go through mobile money with the job id as the idempotency key.

## Write your own

10. A good answer contains: (a) a radius, the number of providers and the area, which give providers per square kilometre; (b) a cell whose shorter side is at least the radius; (c) the area of nine cells times the density, compared with measuring everyone.

Sample: 400 riders work in a town of 20 km by 20 km, which is 1 rider per square kilometre, and customers accept a rider within 3 km. A precision 5 cell is 4.89 km square, larger than the radius. Nine cells cover 9 × 4.89 × 4.89 ≈ 215 km², so a search measures about 215 riders instead of 400. Precision 6 cells are 0.61 km on their shorter side and would miss riders in range.

The common mistake is to choose the smaller cells because they look more precise. Cells smaller than the radius lose people who should be found.
