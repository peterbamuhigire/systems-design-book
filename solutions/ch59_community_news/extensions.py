"""Chapter 59 answer key, exercises 4 to 6. Run: python -m solutions.ch59_community_news.extensions"""
import random
from collections import Counter

from labs.ch59_community_news import news_lab as lab

MORE_ATTACKS = [
    '[x](https://example.org" onmouseover="steal())',
    "[x](data:text/html,<script>steal()</script>)",
    "**<svg onload=steal()>**",
]


def keyframes(values=(1, 5, 10, 25, 50)):
    """ex4: storage and rebuild cost for different keyframe intervals."""
    revs = lab.revisions()
    return [(k, *lab.store(revs, k)) for k in values]


def more_attacks():
    """ex5: three attacks aimed at the safe renderer's own markup."""
    return [(a, lab.dangerous(lab.render_naive(a)), lab.dangerous(lab.render_safe(a))) for a in MORE_ATTACKS]


def applause(stories=50, readers=1000, cap=50, seed=591):
    """ex6: readers clap for stories; one superfan claps 5,000 times for a
    friend's story (story 49, the least read). Where does it rank?"""
    rng = random.Random(seed)
    claps = Counter()                                   # (reader, story) -> claps
    appeal = [1 / (s + 1) for s in range(stories)]
    for r in range(readers):
        for s in rng.choices(range(stories), weights=appeal, k=5):
            claps[(r, s)] += rng.randint(1, 20)
    claps[("superfan", 49)] = 5000
    rank = {}
    for name, value in (("total claps", lambda n: n), ("capped at 50 a reader", lambda n: min(n, cap)),
                        ("readers who clapped", lambda n: 1)):
        score = Counter()
        for (_, s), n in claps.items():
            score[s] += value(n)
        rank[name] = [s for s, _ in score.most_common()].index(49) + 1
    return rank


if __name__ == "__main__":
    for k, size, steps in keyframes():
        print(f"ex4 full copy every {k:2}: {size:9,} bytes; latest revision rebuilt with {steps} deltas")
    for a, naive, safe in more_attacks():
        print(f"ex5 {a!r}: naive renderer dangerous {naive}; safe renderer dangerous {safe}")
    for name, r in applause().items():
        print(f"ex6 ranked by {name}: the superfan's story is number {r} of 50")
