# Chapter 49 answer key: Lecture-video platform for universities

## Lab steps

- **Step 2.** Run one task after another, processing a lecture takes 74 minutes. As a graph on 4 workers it takes 29 minutes, which equals the critical path (check upload, transcode 720p, package, publish). Uploading 600 MB over a connection that drops every 150 MB on average: starting again after each drop sends 17,051 MB; resuming in 5 MB chunks sends 619 MB. Playing a 29-minute lecture on mobile data: always 720p stalls for 1,246 s; always 480p stalls for 30 s; always 240p never stalls but averages 0.40 Mbit/s; adaptive bitrate never stalls and averages 1.09 Mbit/s, with 75 quality changes.
- **Step 3.** With `--workers 2 --chunk-mb 50`: processing takes 42 minutes (two workers cannot keep up with four transcodes), and 50 MB chunks send 764 MB, because each drop throws away more of the chunk in flight.

## Recall

1. A directed acyclic graph of tasks: each task runs once everything it depends on has finished, so independent tasks (the four transcodes, thumbnails, captions) run side by side.
2. The file is sent in numbered chunks; the server records which chunks it holds, so after a drop the client asks and sends only the missing ones.
3. The lecture is encoded at several bitrates and cut into short segments listed in a manifest; the player picks the rendition for each segment from measured throughput and how much is buffered.

## Apply

4. Starting again: 150 x (e^(300/150) - 1) = 150 x (7.389 - 1) = about 958 MB. Resuming in 5 MB chunks: each chunk costs 150 x (e^(5/150) - 1) = about 5.08 MB, and there are 60 chunks, so about 305 MB. Resuming sends about three times less, and the gap widens exponentially as the file grows.

## Extend the lab

5. Measured with `python -m solutions.ch49_lecture_video.extensions`: 1, 2, 3, 4 and 8 workers publish after 74, 42, 31, 29 and 29 minutes. Beyond 4 workers nothing improves: the critical path of 29 minutes is the floor. To go faster, shorten the path itself, for example by cutting the 720p transcode into segments transcoded in parallel.
6. Measured, counting 50 KB of overhead per request: 1 MB chunks send 604 MB in about 605 requests (634 MB with overhead); 5 MB, 619 MB in about 124 (625 MB); 25 MB, 689 MB in about 28 (690 MB); 100 MB, 962 MB in about 10 (963 MB). Small chunks waste overhead, large ones waste resends; on this connection 5 MB is the sweet spot.
7. Measured: moving up only after 1, 3 and 6 good segments in a row gives 75, 60 and 39 quality changes, at an average of 1.09, 1.06 and 1.01 Mbit/s, with no stalls in any case. Waiting a little before moving up cuts the distracting jumps for a small loss in average quality. Yes: waiting for 6 good segments cuts jumps from 75 to 39 and causes no stall, because the player still moves down at once when throughput falls; the price is 0.08 Mbit/s of average quality.

## Diagnose

8. More workers help only while there are independent tasks to run. The graph's critical path (check, transcode 720p, package, publish) takes 29 minutes however many workers there are, so beyond 4 workers nothing improves (Extend 5). Shorten the path itself, for example by transcoding in segments.

## Interview question

9. The lecturer's browser asks for an upload session and sends the file in resumable chunks straight to object storage. When the last chunk lands, an event starts a processing graph run by a queue of workers: check, extract audio, transcode to a ladder of renditions in segments, captions from speech, thumbnails, package into a manifest, publish. Each task is idempotent and retried; the run's state is stored so a crashed worker's task is picked up by another. Students fetch the manifest and segments through a CDN (Chapter 40); the player adapts bitrate to the connection, and the app lets students download a low rendition on campus Wi-Fi to watch offline. Watch progress is written in batches.

## Write your own

10. A good answer contains: (a) the file size and the average megabytes between drops, with the way they were estimated; (b) both totals from the formula in section 49.4; (c) a decision based on the difference.

Sample: a health worker sends a 90 MB training video on a link that drops every 40 MB. Starting again costs 40 × (e^(90/40) − 1) ≈ 340 MB. In 5 MB chunks each costs 40 × (e^(5/40) − 1) ≈ 5.33 MB, and 18 chunks cost about 96 MB. Resuming saves about 244 MB on each upload, so it is worth building.

The common mistake is to use minutes between drops with a size in megabytes. Both figures in the exponent must be in the same unit.
