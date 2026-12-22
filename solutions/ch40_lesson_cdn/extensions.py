"""Chapter 40 answer key, exercises 5 to 7. Run: python -m solutions.ch40_lesson_cdn.extensions"""
from labs.ch40_lesson_cdn import cdn_lab as lab

LESSON_MB, NOT_MODIFIED_KB = 300, 1


def conditional_requests():
    """ex5: an origin fetch for a stale copy can ask 'changed since?' (If-None-Match)
    and get a 1 KB 304 reply when it has not changed, instead of the 300 MB lesson."""
    r = lab.run(lab.week_of_requests(), True, ttl=3600, swr=True)
    full = r["origin"] - r["origin_revalidations"]
    plain_gb = r["origin"] * LESSON_MB / 1000
    conditional_gb = (full * LESSON_MB + r["origin_revalidations"] * NOT_MODIFIED_KB / 1000) / 1000
    return r["origin"], r["origin_revalidations"], plain_gb, conditional_gb


def edge_sizes(sizes=(50, 100, 200, 400, 800)):
    """ex6: edge hit ratio and origin fetches (with the shield) as edges grow."""
    reqs = lab.week_of_requests()
    return [(n, lab.run(reqs, True, edge_size=n)["edge_hit"] / len(reqs), lab.run(reqs, True, edge_size=n)["origin"])
            for n in sizes]


def fetch_times(times=(0.5, 2.0, 5.0)):
    """ex7: origin fetches without coalescing, for slower and faster origins."""
    return [(t, lab.release_burst(False, fetch_s=t), lab.release_burst(True, fetch_s=t)) for t in times]


if __name__ == "__main__":
    total, reval, plain, cond = conditional_requests()
    print(f"ex5 {total:,} origin requests in the week, {reval:,} of them re-checks of a stale copy: "
          f"{plain:,.0f} GB if each downloads the lesson, {cond:,.0f} GB with 304 Not Modified replies")
    for n, hit, origin in edge_sizes():
        print(f"ex6 edges of {n:3} lessons: edge hit ratio {hit:.1%}; origin fetches {origin:,}")
    for t, plain, coalesced in fetch_times():
        print(f"ex7 origin fetch takes {t:g} s: {plain} origin fetches without coalescing, {coalesced} with")
