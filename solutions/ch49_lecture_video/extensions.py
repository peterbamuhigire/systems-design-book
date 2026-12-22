"""Chapter 49 answer key, exercises 5 to 7. Run: python -m solutions.ch49_lecture_video.extensions"""
import math

from labs.ch49_lecture_video import video_lab as lab


def worker_counts(values=(1, 2, 3, 4, 8)):
    """ex5: more workers against the critical path."""
    return [(w, lab.schedule(w)) for w in values]


def chunk_sizes(values=(1, 5, 25, 100), overhead_mb=0.05):
    """ex6: each chunk is one request costing about 50 KB of overhead (headers,
    a round trip, the server's acknowledgement)."""
    out = []
    for c in values:
        sent = lab.upload(chunk_mb=c)
        requests = math.ceil(sent / c)
        out.append((c, sent, requests, sent + requests * overhead_mb))
    return out


def smoothing(values=(1, 3, 6)):
    """ex7: move up a quality only after n good segments in a row."""
    trace = lab.bandwidth_trace()
    return [(n, *lab.play("adaptive", trace, up_after=n)) for n in values]


if __name__ == "__main__":
    for w, minutes in worker_counts():
        print(f"ex5 {w} worker{'s' if w > 1 else ''}: published after {minutes:g} minutes (critical path {lab.critical_path()})")
    for c, sent, reqs, total in chunk_sizes():
        print(f"ex6 {c:3} MB chunks: {sent:,.0f} MB of data in about {reqs:,} requests; {total:,.0f} MB with request overhead")
    for n, stalled, mbps, switches in smoothing():
        print(f"ex7 move up after {n} good segment{'s' if n > 1 else ''}: stalled {stalled:.0f} s, average {mbps:.2f} Mbit/s, "
              f"{switches} quality changes")
