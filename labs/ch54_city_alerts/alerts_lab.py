"""Chapter 54 lab: a city alerts and public-complaints board.

Residents post short reports (a burst pipe, rubbish not collected, a power
cut, flooding); the city and other residents search them and watch what is
trending. Part A searches with an inverted index. Part B counts words in the
stream with a Count-Min Sketch. Part C finds words that are suddenly common.
"""
import argparse
import random
import re
import zlib
from collections import Counter, defaultdict

COMMON = ["water", "road", "power", "rubbish", "pipe", "light", "market", "drain", "school", "taxi",
          "noise", "burst", "cut", "street", "collected", "potholes", "smell", "bridge", "transformer", "dark"]


def vocabulary(size=50_000):
    return COMMON + [f"w{i}" for i in range(size - len(COMMON))]


def stream(hours=48, per_hour=1000, words=6, burst_word="flood", burst_hour=40, burst_share=0.15, seed=54):
    """Posts hour by hour. Words follow Zipf's law over the vocabulary, with
    capitals and punctuation as people type them. In `burst_hour` a share of
    posts mention `burst_word`, which is otherwise rare."""
    rng = random.Random(seed)
    vocab = vocabulary()
    vocab.insert(300, burst_word)                      # a rare word in normal times
    cum, total = [], 0.0
    for r in range(1, len(vocab) + 1):
        total += 1 / r
        cum.append(total)
    posts = []
    for h in range(hours):
        for _ in range(per_hour):
            ws = rng.choices(vocab, cum_weights=cum, k=words)
            if h == burst_hour and rng.random() < burst_share:
                ws[rng.randrange(words)] = burst_word
            text = " ".join(w.capitalize() if rng.random() < 0.3 else w for w in ws)
            if rng.random() < 0.5:
                text += rng.choice([".", "!", ",", "?"])
            posts.append((h, text))
    return posts


def tokens(text, normalise=True):
    if not normalise:
        return text.split()
    return re.findall(r"[a-z0-9]+", text.lower())


def build_index(posts, normalise=True):
    index = defaultdict(set)
    for i, (_, text) in enumerate(posts):
        for t in tokens(text, normalise):
            index[t].add(i)
    return index


def search_scan(posts, query):
    terms = tokens(query)
    hits = [i for i, (_, text) in enumerate(posts) if all(t in tokens(text) for t in terms)]
    return hits, len(posts)


def search_index(index, query, normalise=True):
    """Intersect posting lists, smallest first. Returns (hits, postings read)."""
    lists = sorted((index.get(t, set()) for t in tokens(query, normalise)), key=len)
    if not lists:
        return [], 0
    hits, read = set(lists[0]), len(lists[0])
    for p in lists[1:]:
        read += len(p)
        hits &= p
    return sorted(hits), read


class CountMin:
    """d rows of w counters; a word adds 1 to one counter per row and its count is
    the smallest of its d counters, which can only be too high, never too low."""

    def __init__(self, width, depth):
        self.w, self.d = width, depth
        self.rows = [[0] * width for _ in range(depth)]

    def _cols(self, word):
        return [zlib.crc32(f"{r}:{word}".encode()) % self.w for r in range(self.d)]

    def add(self, word, n=1):
        for r, c in enumerate(self._cols(word)):
            self.rows[r][c] += n

    def count(self, word):
        return min(self.rows[r][c] for r, c in enumerate(self._cols(word)))


def sketch_errors(posts, width, depth):
    """Exact counts against the sketch, for the 10 most common words and the words
    seen 10 times or fewer. Returns (distinct words, counters, then for common and
    for rare words the average overcount and the average overcount as a share
    of the true count)."""
    exact = Counter(t for _, text in posts for t in tokens(text))
    cms = CountMin(width, depth)
    for word, n in exact.items():                      # the same as adding each occurrence
        cms.add(word, n)
    common = [w for w, _ in exact.most_common(10)]
    rare = [w for w, n in exact.items() if n <= 10]
    over = lambda ws: sum(cms.count(w) - exact[w] for w in ws) / len(ws)
    rel = lambda ws: sum((cms.count(w) - exact[w]) / exact[w] for w in ws) / len(ws)
    return len(exact), width * depth, over(common), rel(common), over(rare), rel(rare)


def trending(posts, hour, method, top=3, prior=5):
    """Words of `hour` ranked by count ('count') or by count against the
    average of the previous 24 hours ('ratio')."""
    per_hour = defaultdict(Counter)
    for h, text in posts:
        if hour - 24 <= h <= hour:
            per_hour[h].update(set(tokens(text)))
    now = per_hour[hour]
    if method == "count":
        return [w for w, _ in now.most_common(top)]
    def score(w):
        before = sum(per_hour[h][w] for h in range(hour - 24, hour)) / 24
        return (now[w] + 1) / (before + prior)
    return sorted(now, key=score, reverse=True)[:top]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 54 lab")
    ap.add_argument("--width", type=int, default=2000, help="Count-Min Sketch counters per row in Part B (default 2000)")
    ap.add_argument("--depth", type=int, default=4, help="Count-Min Sketch rows in Part B (default 4)")
    args = ap.parse_args()

    posts = stream()
    print(f"Part A: searching {len(posts):,} posts for 'burst pipe'")
    hits, read = search_scan(posts, "burst pipe")
    print(f"  scan every post            : {len(hits):,} found; {read:,} posts read")
    index = build_index(posts)
    hits_i, read_i = search_index(index, "burst pipe")
    print(f"  inverted index             : {len(hits_i):,} found; {read_i:,} postings read")
    raw = build_index(posts, normalise=False)
    hits_r, _ = search_index(raw, "burst pipe", normalise=False)
    print(f"  index without lower-casing : {len(hits_r):,} found")

    distinct, counters, common, common_rel, rare, rare_rel = sketch_errors(posts, args.width, args.depth)
    print(f"\nPart B: counting {distinct:,} distinct words; exact counts need {distinct:,} entries")
    print(f"  Count-Min Sketch {args.depth} x {args.width:,} = {counters:,} counters")
    print(f"  10 most common words: overcounted by {common:,.1f} on average ({common_rel:.2%} of their count)")
    print(f"  words seen 10 times or fewer: overcounted by {rare:,.1f} on average ({rare_rel:.0%} of their count)")

    print("\nPart C: what is trending in hour 40?")
    print(f"  most mentioned this hour   : {', '.join(trending(posts, 40, 'count'))}")
    print(f"  against the last 24 hours  : {', '.join(trending(posts, 40, 'ratio'))}")
    print(f"  the same, in quiet hour 30 : {', '.join(trending(posts, 30, 'ratio'))}")
