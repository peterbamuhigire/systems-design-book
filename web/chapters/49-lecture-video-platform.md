---
title: "A lecture-video platform for universities"
description: "Find the critical path, resume an upload, adapt the quality and steady the jumps. A worked example, plain explanations and a lab to run yourself."
chapter: 49
part: 6
needs: [26, 40, 44]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter 26](ch:26) (a queue feeds workers), [Chapter 40](ch:40) (a delivery network serves video segments near the viewer) and [Chapter 44](ch:44) (a retried task must be safe to repeat). You will meet: task graph, resumable upload, signed upload link, adaptive bitrate. Time: about 1.5 hours to read, 1 hour for the lab.*

![Two rooms side by side. On the left a lecturer talks beside a blackboard while a phone on a tripod films. On the right, at night, a student sits by a bunk bed in a hostel and watches the same lecturer on a small phone propped against books.](../images/ch49-opening.svg)

**Opening picture.** One phone records an hour of video. The student’s phone is smaller, the connection slower, so the system must prepare the lecture for them first.

## 49.1 The problem: A lecture must be uploaded over a poor link, processed quickly and played at a quality the viewer's connection can hold

A group of public universities wants one platform for recorded lectures. Lecturers upload an hour of video from campus, often over a connection that drops. Before students can watch, each lecture must be checked, transcoded into several qualities, captioned and packaged. Students then watch on campus Wi-Fi, in a hostel, or on a phone with mobile data that rises and falls by the minute.

Three things go wrong in a naive design: processing runs one step after another and takes over an hour; a dropped upload starts again from zero; and a lecture played at one fixed quality either stalls on a phone or looks poor on Wi-Fi. The question: how do we upload over a dropping link, process an hour of video quickly and play it at a quality the viewer's line can hold?

## 49.2 Learning goals: Find the critical path, resume an upload, adapt the quality and steady the jumps

By the end of this chapter you will be able to:

- model processing as a graph of tasks and find its critical path;
- explain how resumable uploads survive dropped connections, and choose a chunk size;
- describe adaptive bitrate streaming: renditions, segments and a manifest;
- compare fixed quality with adaptive bitrate by stalls and average quality;
- reduce quality jumps without causing stalls.

## 49.3 Core ideas: A task graph, resumable chunks and adaptive bitrate answer the three failures

**Task graph.** Each task names the tasks it needs first. A scheduler runs every task whose inputs are ready on any free worker, so the four transcodes, the thumbnails and the captions run side by side. The longest chain of dependent tasks, the *critical path*, is the shortest time the whole graph can take, however many workers there are (Figure 49.1).

![Ten steps are bars on a time line from 0 to 29 minutes, each starting as soon as the steps it needs are done. The critical path is blue, each bar starting where the one before it ends: check upload 1 minute, transcode 720p 24, package for streaming 3 and publish 1. The other steps are grey and finish with time to spare: the 480p, 360p and 240p transcodes, extract audio, captions and thumbnails. One worker takes 74 minutes, two take 42 and four or more take 29.](../images/ch49-figure-49-1.svg)

**Figure 49.1.** The critical path sets the floor at 29 minutes, however many workers there are. Follow the pale blue bars: each one starts only when the one before it ends. Source: section 49.3 and the lab in section 49.7.

**Resumable upload.** The client asks the server for an upload session, then sends the file in chunks. The server records how much it holds. After a drop, the client asks for the offset and sends only what is missing, so a drop costs one chunk, not the whole file.

**Signed upload link.** A web address that lets its holder upload one named file, for a short time, without logging in to the storage. The app server checks that the lecturer may upload, then signs the file's name, the allowed action, a size limit and an expiry time with a secret key it shares with the object storage. The storage checks the signature itself. If anyone changes the name or the time, the signature no longer matches and the upload is refused.

The app server therefore never carries the video. Suppose 200 lectures of 600 MB arrive in a day. Passed through the app server, that is 120 GB in and 120 GB out again to storage, 240 GB in all; with signed links it handles only small requests for links. At 4 Mbit/s a whole lecture takes 20 minutes to send, but a 5 MB chunk takes 10 s, so sign one link for each chunk just before it is sent, and let it expire after a few minutes. Anyone who copies a link can use it until then, but only for that one chunk. Check the finished file's size and type before processing it, because the link proves who asked, not what was sent.

**Adaptive bitrate.** The lecture is encoded as a ladder of renditions (here 240p at 0.4 Mbit/s up to 720p at 2.8 Mbit/s), each cut into short segments listed in a manifest. The player fetches one segment at a time and picks the rendition for each from the throughput it measured and how much video it has buffered. To reduce quality jumps it moves up only after several good segments in a row, which costs a little quality; it still moves down at once, to avoid a stall.

*Takeaway.* Find the critical path before adding workers, resume uploads from the server's offset, and move quality up slowly but down at once.

## 49.4 Worked example: Resuming sends about 610 MB for a 600 MB file; starting again sends about 8,040 MB

The connection drops on average every 150 MB, at random. How much must be sent to upload 600 MB? Table 49.1 works it out.

**Table 49.1.** Expected data sent for a 600 MB upload on a dropping link

| Approach | Expected data sent |
| --- | --- |
| Start again after each drop | 150 × (e^(600/150) − 1) ≈ 8,040 MB |
| Resume in 5 MB chunks: each chunk costs 150 × (e^(5/150) − 1) ≈ 5.08 MB | 120 chunks ≈ 610 MB |
| Resume in 50 MB chunks | 12 × 150 × (e^(50/150) − 1) ≈ 712 MB |

Starting again grows exponentially with file size: one 600 MB upload must survive four average gaps between drops in a row. The lab's seeded run is unlucky and sends 17,051 MB; the resumable runs land close to the formula (619 and 764 MB).

*Steps to check the table.*

1. Starting again after each drop: 150 × (e^(600/150) − 1) = 150 × (e⁴ − 1) ≈ 150 × 53.6 ≈ 8,040 MB.
2. In 5 MB chunks, each chunk costs 150 × (e^(5/150) − 1) ≈ 5.08 MB, and 120 chunks cost about 610 MB.
3. In 50 MB chunks, each costs about 59.3 MB, and 12 chunks cost about 712 MB.

*Try it with.* A 300 MB lecture is uploaded on the same link (a drop every 150 MB on average). How much is sent if the upload starts again after each drop, and how much in 5 MB chunks?

## 49.5 Trade-offs in practice: Chunk size, the rendition ladder, segment length and the upward rule each have a price

- *Chunk size.* Small chunks waste little on a drop but pay a request's overhead each; large chunks lose more per drop. Choose small chunks when the link drops often; choose large chunks when drops are rare and each request carries a cost.
- *Rendition ladder.* More renditions fit more connections but cost transcoding time and storage. Choose more renditions when viewers range from phones on mobile data to campus Wi-Fi; keep the ladder short when transcoding time or storage is tight.
- *Segment length.* Short segments let the player adapt quickly; long ones compress better and need fewer requests.
- *Adapting fast or smoothly.* Moving up at the first good segment raises quality but makes the picture jump; waiting for several good segments before moving up (hysteresis) is calmer.

## 49.6 Common mistakes: Four ways a lecture platform stalls, restarts or repeats work

- *Running processing as one script.* Independent tasks wait for each other, and one failure repeats everything.
- *Uploading in a single request.* On a poor connection a large file may never finish.
- *Choosing quality from screen size alone.* A large phone on weak data still stalls at 720p.
- *Non-idempotent tasks.* A retried transcode must overwrite its output, not add a second copy.

## 49.7 The lab: Process, upload and play a lecture

*Goal.* Schedule a lecture's processing graph on several workers; upload 600 MB over a dropping connection with and without resumable chunks; play a 29-minute lecture over a changing mobile connection at fixed qualities and with adaptive bitrate.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch49_lecture_video/video_lab.py` in the companion repository. Task times are fixed; drops and the bandwidth trace are random with a fixed seed.

The scheduler starts the longest ready task whenever a worker is free:

```python
def schedule(workers):
    """List scheduling: whenever a worker is free, start the longest ready task.
    Returns minutes until 'publish' finishes."""
    done_at, running, free, t = {}, [], workers, 0.0
    remaining = dict(TASKS)
    while remaining or running:
        ready = sorted((d, name) for name, (d, deps) in remaining.items()
                       if all(x in done_at and done_at[x] <= t for x in deps))
        while free and ready:
            d, name = ready.pop()
            heapq.heappush(running, (t + d, name))
            del remaining[name]
            free -= 1
        t, name = heapq.heappop(running)
        done_at[name] = t
        free += 1
    return done_at["publish"]
```

*Steps.*

1. Run `python -m labs.ch49_lecture_video.video_lab`.
2. Compare processing time with the critical path; compare data sent by the two uploads; compare stalls and average quality for the four players.
3. Use fewer workers and bigger chunks: `--workers 2 --chunk-mb 50`.

*Results to expect.* Table 49.2 gives the results (from the lab, default seeds).

**Table 49.2.** Lab results: process, upload and play a lecture

| Run | Result |
| --- | --- |
| Part A, one task after another | 74 minutes |
| Part A, 4 workers as a graph | 29 minutes, equal to the critical path |
| Part B, start again after a drop | 17,051 MB sent for a 600 MB file |
| Part B, resumable, 5 MB chunks | 619 MB sent |
| Part C, fixed 720p | stalled 1,246 s |
| Part C, fixed 480p | stalled 30 s; average 1.40 Mbit/s |
| Part C, fixed 240p | no stalls; average 0.40 Mbit/s |
| Part C, adaptive | no stalls; average 1.09 Mbit/s; 75 quality changes |
| `--workers 2 --chunk-mb 50` | 42 minutes; 764 MB sent |

The graph cuts processing from 74 to 29 minutes, resuming cuts the upload from 17,051 MB to 619 MB, and adaptive bitrate plays at 1.09 Mbit/s on average, against 0.40 for fixed 240p, without a single stall.

*When your result differs.* The drops and the bandwidth trace use fixed seeds, so Table 49.2 must match exactly, including the unlucky 17,051 MB. If it differs, check `--workers` and `--chunk-mb`; only your own changes to them should move the numbers.

*Limits of the lab.* Tasks, drops and bandwidth are simulated. The lab does not transcode real video, buffer a real player, handle several uploads at once or count the cost of the extra renditions.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can name the four tasks on the critical path.
- [ ] I can explain why starting again sends so much more than 600 MB.
- [ ] I can say why adaptive bitrate stalls less than fixed 480p yet averages less.

## 49.8 Exercises and review questions: Recall the three mechanisms, size an upload, extend the lab

The answers are under Chapter 49 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. How does a processing graph decide which tasks can run at the same time?
2. How does a resumable upload continue after the connection drops?
3. What do renditions, segments and a manifest each do in adaptive bitrate streaming?

*Apply*

4. A lecturer uploads 300 MB over a connection that drops on average every 150 MB. How much data is sent on average if the client starts again after each drop, and how much if it resumes in 5 MB chunks?

*Extend the lab*

5. Run the graph with 1, 2, 3, 4 and 8 workers. When do extra workers stop helping, and why?
6. Upload with 1, 5, 25 and 100 MB chunks, counting 50 KB of overhead per request. Which size sends least in total?
7. Make the player move up a quality only after 1, 3 and 6 good segments in a row. How do quality changes, stalls and average quality move, and can you reduce the jumps without causing stalls?

*Diagnose*

8. A team runs the processing graph on 16 workers and says that every added worker makes a lecture publish sooner. Find the error.

*Interview question*

9. "Design a lecture-video platform for universities: lecturers upload from campus, students watch on Wi-Fi and on mobile data."

*Write your own*

10. Find a large file that you or a colleague sends over a poor link. Note its size and roughly how many megabytes pass between drops. Work out the data sent if each drop restarts the upload, and with resumable 5 MB chunks. Is resuming worth building?

## 49.9 Design record: A decision record for the lecture platform

Why pay for four workers and not eight? Table 49.3 (template in Appendix A) keeps the answer: both publish the lecture after 29 minutes, because the critical path sets the limit. It also keeps the reason for 5 MB chunks, which sent 619 MB for a 600 MB file.

**Table 49.3.** Decision record for the lecture platform

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Processing | A task graph run by workers from a queue | 29 minutes with 4 workers against 74 minutes one task after another; 29 is the critical path (from the lab, default seed) | Tasks become so short that scheduling costs more than it saves |
| Workers | 4 | 1, 2, 3, 4 and 8 workers published after 74, 42, 31, 29 and 29 minutes; more than 4 does not help (from `solutions/ch49_lecture_video/extensions.py`) | A change shortens the critical path |
| Upload | A resumable upload in 5 MB chunks | 619 MB sent for a 600 MB file against 17,051 MB when starting again; with 50 KB overhead a request, 5 MB sends 625 MB and 1 MB sends 634 MB (from the lab and the answer-key extensions) | Connections drop much more or much less often |
| Playback | Adaptive bitrate over a ladder of renditions | No stalls at 1.09 Mbit/s on average; fixed 480p stalled 30 s and fixed 720p stalled 1,246 s (from the lab) | Every viewer is on a steady campus connection |
| Moving up a quality | Wait for 3 good segments in a row | 1, 3 and 6 good segments gave 75, 60 and 39 quality changes at 1.09, 1.06 and 1.01 Mbit/s, with no stalls (from the answer-key extensions) | Viewers complain of low quality more than of jumps |

Draw your own task graph and time each task first. A different longest chain gives a different number of workers worth paying for.

## 49.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Send uploads straight from the lecturer's browser to object storage, with signed links or a resumable protocol such as tus, and start processing from the completion event rather than from a poll. Run each task so that a retry overwrites its own output ([Chapter 44](ch:44)), and scale transcode workers on the depth of the queue ([Chapter 26](ch:26)). Set the ladder from the content: a lecture of slides needs far fewer bits than sport, and a phone on mobile data needs a low rung that still reads. Serve the segments from a delivery network ([Chapter 40](ch:40)). Captions, access rules, retention and deleting a recording are part of the product, not extras.

*Review checklist.*

- Does the task graph name every dependency, and is its critical path known?
- Is each task safe to retry?
- Does an upload resume from the server's offset?
- Is the chunk size chosen from the drop rate and request overhead?
- Does the ladder include a rung the weakest connection can hold?
- Does the player wait for several good segments before moving up?
- Are segments served from a cache near the viewer?

*Failure stories.* The upload that started again after every drop sent 17,051 MB for a 600 MB file, and playback fixed at 720p stalled for 1,246 s (from the lab, default seed).

*Further reading.* R. Pantos and W. May, RFC 8216, 2017, which defines streaming over the Hypertext Transfer Protocol (HTTP) under the title *HTTP Live Streaming* (renditions, segments and playlists). The tus resumable upload protocol, tus.io (offsets and resuming). Te-Yuan Huang, Ramesh Johari, Nick McKeown, Matthew Trunnell and Mark Watson, "A Buffer-Based Approach to Rate Adaptation: Evidence from a Large Video Streaming Service", SIGCOMM 2014.

## 49.11 Summary: A task graph, resumable chunks and adaptive bitrate each remove one failure, and each has a price to measure

- Model processing as a graph; the critical path is its floor.
- Resumable uploads turn a drop into the cost of one chunk.
- Adaptive bitrate trades a little quality for no stalls; hysteresis trades a little more for fewer jumps.
