"""Chapter 49 lab: a lecture-video platform for universities.

Lecturers upload recorded lectures; students watch them on campus Wi-Fi and
on mobile data. Part A schedules the processing of an upload as a graph of
tasks. Part B uploads a 600 MB lecture over a connection that keeps dropping,
with and without resumable chunks. Part C plays a lecture over a changing
mobile connection at a fixed quality and with adaptive bitrate.
"""
import argparse
import heapq
import random

# Part A: processing tasks (minutes on one worker) and what each needs first
TASKS = {
    "check upload": (1, []),
    "extract audio": (2, ["check upload"]),
    "transcode 240p": (6, ["check upload"]),
    "transcode 360p": (9, ["check upload"]),
    "transcode 480p": (14, ["check upload"]),
    "transcode 720p": (24, ["check upload"]),
    "thumbnails": (2, ["check upload"]),
    "captions": (12, ["extract audio"]),
    "package for streaming": (3, ["transcode 240p", "transcode 360p", "transcode 480p", "transcode 720p"]),
    "publish": (1, ["package for streaming", "thumbnails", "captions"]),
}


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


def critical_path():
    memo = {}

    def finish(name):
        if name not in memo:
            d, deps = TASKS[name]
            memo[name] = d + max((finish(x) for x in deps), default=0)
        return memo[name]
    return finish("publish")


def upload(size_mb=600, chunk_mb=None, mean_mb_between_drops=150, seed=49):
    """Send the file over a connection that drops after a random amount of
    data (on average every 150 MB). Without chunks, a drop restarts the upload;
    with chunks, only the chunk in flight is sent again. Returns MB sent."""
    rng = random.Random(seed)
    sent, done = 0.0, 0.0
    until_drop = rng.expovariate(1 / mean_mb_between_drops)
    while done < size_mb:
        piece = size_mb - done if chunk_mb is None else min(chunk_mb, size_mb - done)
        if until_drop >= piece:
            sent += piece
            until_drop -= piece
            done += piece
        else:
            sent += until_drop                     # sent until the connection dropped; that piece is lost
            until_drop = rng.expovariate(1 / mean_mb_between_drops)
            if chunk_mb is None:
                done = 0.0
        if sent > 100 * size_mb:
            return None                            # gave up
    return sent


RENDITIONS = [(240, 0.4), (360, 0.8), (480, 1.4), (720, 2.8)]   # (lines, Mbit/s)


def bandwidth_trace(seconds=1800, seed=490):
    """Mobile throughput in Mbit/s, wandering between 0.3 and 4."""
    rng = random.Random(seed)
    bw, out = 1.5, []
    for _ in range(seconds):
        bw = min(4.0, max(0.3, bw * rng.lognormvariate(0, 0.12)))
        out.append(bw)
    return out


def play(policy, trace, segment_s=4, up_after=1):
    """Play 4-second segments. 'fixed-N' always fetches the N-line rendition;
    'adaptive' picks the best rendition below 80% of the throughput measured
    on the last segment, and drops to the lowest when the buffer is nearly
    empty; it moves up only after `up_after` segments in a row allow it.
    Returns (seconds stalled, average Mbit/s watched, quality switches)."""
    t, buffer, stalled, played, bits, switches, last, measured = 0.0, 0.0, 0.0, 0, 0.0, 0, None, 1.0
    streak = 0
    total = len(trace) - 60
    while played < total:
        if policy == "adaptive":
            choice = RENDITIONS[0]
            for r in RENDITIONS:
                if r[1] <= 0.8 * measured:
                    choice = r
            if buffer < segment_s:
                choice = RENDITIONS[0]
            if last is not None and choice[1] > last[1]:
                streak += 1
                if streak < up_after:
                    choice = last                    # not yet: wait for more good segments
            else:
                streak = 0
        else:
            choice = next(r for r in RENDITIONS if r[0] == int(policy.split("-")[1]))
        if last is not None and choice != last:
            switches += 1
        last = choice
        megabits, fetch = choice[1] * segment_s, 0.0
        while megabits > 1e-9:                       # download second by second
            rate = trace[int(t + fetch) % len(trace)]    # a slow download runs past the trace: wrap round
            step = min(1.0, megabits / rate)
            megabits -= rate * step
            fetch += step
        measured = choice[1] * segment_s / fetch
        drained = min(buffer, fetch)
        if fetch > buffer and played > 0:
            stalled += fetch - buffer
        buffer = buffer - drained + segment_s
        t += fetch
        played += segment_s
        bits += choice[1] * segment_s
    return stalled, bits / played, switches


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 49 lab")
    ap.add_argument("--workers", type=int, default=4, help="processing workers in Part A (default 4)")
    ap.add_argument("--chunk-mb", type=float, default=5, help="chunk size for resumable uploads in Part B (default 5)")
    args = ap.parse_args()

    print("Part A: processing one lecture")
    print(f"  one task after another : {sum(d for d, _ in TASKS.values())} minutes")
    print(f"  {args.workers} workers, as a graph  : {schedule(args.workers):g} minutes (critical path {critical_path()} minutes)")

    print("\nPart B: uploading a 600 MB lecture; the connection drops every 150 MB on average")
    plain = upload()
    print(f"  start again after a drop: {'gave up after 60,000 MB' if plain is None else f'{plain:,.0f} MB sent'}")
    print(f"  resumable, {args.chunk_mb:g} MB chunks   : {upload(chunk_mb=args.chunk_mb):,.0f} MB sent")

    trace = bandwidth_trace()
    print("\nPart C: a 29-minute lecture on mobile data (0.3 to 4 Mbit/s)")
    for policy in ("fixed-720", "fixed-480", "fixed-240", "adaptive"):
        stalled, mbps, switches = play(policy, trace)
        print(f"  {policy:10}: stalled {stalled:6.0f} s; average {mbps:.2f} Mbit/s; {switches} quality changes")
