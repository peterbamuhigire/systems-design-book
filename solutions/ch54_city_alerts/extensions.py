"""Chapter 54 answer key, exercises 4 to 6. Run: python -m solutions.ch54_city_alerts.extensions"""
from collections import Counter, defaultdict

from labs.ch54_city_alerts import alerts_lab as lab


def sketch_sizes(shapes=((4, 500), (4, 2000), (4, 8000), (1, 8000))):
    """ex4: overcount on the 10 most common words, and on rare words, for several shapes."""
    posts = lab.stream()
    return [(d, w, *lab.sketch_errors(posts, w, d)[2:]) for d, w in shapes]


def with_minimum(hours=(40, 30), minimum=30, top=3, prior=5):
    """ex5: only words mentioned at least `minimum` times this hour can trend."""
    posts = lab.stream()
    out = []
    for hour in hours:
        per_hour = defaultdict(Counter)
        for h, text in posts:
            if hour - 24 <= h <= hour:
                per_hour[h].update(set(lab.tokens(text)))
        now = per_hour[hour]

        def score(w):
            before = sum(per_hour[h][w] for h in range(hour - 24, hour)) / 24
            return (now[w] + 1) / (before + prior)
        ranked = sorted((w for w in now if now[w] >= minimum), key=score, reverse=True)
        out.append((hour, [w for w in ranked[:top] if score(w) >= 2]))   # and at least twice the usual
    return out


def query_costs(queries=("burst pipe", "water road", "flood bridge")):
    """ex6: postings read for queries of common and rare words, and the index's size."""
    posts = lab.stream()
    index = lab.build_index(posts)
    rows = []
    for q in queries:
        hits, read = lab.search_index(index, q)
        rows.append((q, len(hits), read))
    return rows, sum(len(p) for p in index.values()), len(index)


if __name__ == "__main__":
    for d, w, common, common_rel, rare, rare_rel in sketch_sizes():
        print(f"ex4 {d} x {w:,}: common words +{common_rel:.2%}; rare words +{rare:,.1f} ({rare_rel:.0%})")
    for hour, words in with_minimum():
        print(f"ex5 hour {hour}: trending with at least 30 mentions and twice the usual: {', '.join(words) or 'nothing'}")
    rows, postings, terms = query_costs()
    for q, hits, read in rows:
        print(f"ex6 '{q}': {hits:,} found; {read:,} postings read")
    print(f"ex6 the index holds {postings:,} postings for {terms:,} words")
