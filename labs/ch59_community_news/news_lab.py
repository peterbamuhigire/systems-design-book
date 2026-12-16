"""Chapter 59 lab: a publishing platform for community journalists.

Local reporters write stories in a browser, edit them many times, and publish
to readers who clap for what they like. Part A stores a story's revisions as
full copies and as differences. Part B renders writers' text into web pages,
naively and safely. Part C finds related stories with TF-IDF.
"""
import argparse
import difflib
import html
import math
import random
import re
from collections import Counter
from html.parser import HTMLParser

# ---------------------------------------------------------------- Part A


def revisions(n=50, paragraphs=40, seed=59):
    """A story of 40 paragraphs edited 50 times; each edit changes, adds or
    removes one or two paragraphs."""
    rng = random.Random(seed)
    words = [f"word{i}" for i in range(2000)]
    para = lambda: " ".join(rng.choices(words, k=50))
    doc = [para() for _ in range(paragraphs)]
    out = [list(doc)]
    for _ in range(n - 1):
        for _ in range(rng.randint(1, 2)):
            r, i = rng.random(), rng.randrange(len(doc))
            if r < 0.6:
                doc[i] = para()
            elif r < 0.8:
                doc.insert(i, para())
            elif len(doc) > 1:
                del doc[i]
        out.append(list(doc))
    return out


def delta(a, b):
    """What it takes to turn paragraph list a into b: kept ranges by position,
    new paragraphs in full."""
    ops = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(a=a, b=b, autojunk=False).get_opcodes():
        ops.append(("keep", i1, i2) if tag == "equal" else ("new", b[j1:j2]))
    return ops


def apply(a, ops):
    out = []
    for op in ops:
        out.extend(a[op[1]:op[2]] if op[0] == "keep" else op[1])
    return out


def size(x):
    return len(repr(x).encode())


def store(revs, keyframe_every=None):
    """Bytes to store every revision: full copies (None), or a delta from the
    previous revision with a full copy every `keyframe_every` revisions.
    Returns (bytes, deltas applied to rebuild the last revision)."""
    total = 0
    for k, r in enumerate(revs):
        if keyframe_every is None or k % keyframe_every == 0:
            total += size(r)
        else:
            total += size(delta(revs[k - 1], r))
    last = len(revs) - 1
    steps = 0 if keyframe_every is None else last % keyframe_every
    return total, steps


# ---------------------------------------------------------------- Part B

ATTACKS = [
    "<script>steal(document.cookie)</script>",
    "<img src=x onerror=steal(document.cookie)>",
    "[click me](javascript:steal(document.cookie))",
    "<a href=\"https://example.org\" onclick=\"steal()\">link</a>",
    "<iframe src=\"https://example.org/fake-login\"></iframe>",
    "**bold** and [a real link](https://example.org/story)",
]


def render_naive(text):
    """Turn **bold** and [text](url) into HTML; pass everything else through."""
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    return re.sub(r"\[(.+?)\]\((.+?)\)", r'<a href="\2">\1</a>', text)


def render_safe(text):
    """Escape every HTML character first, then add only our own tags; links
    only to http and https addresses."""
    text = html.escape(text, quote=True)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)

    def link(m):
        label, url = m.group(1), m.group(2)
        if not re.match(r"https?://", url):
            return label
        return f'<a href="{url}" rel="nofollow noopener">{label}</a>'
    return re.sub(r"\[(.+?)\]\((.+?)\)", link, text)


class _Scan(HTMLParser):
    def __init__(self):
        super().__init__()
        self.bad = False

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "iframe", "object", "embed"):
            self.bad = True
        for name, value in attrs:
            url = (value or "").strip().lower()
            if name.startswith("on") or (name in ("href", "src") and url.startswith(("javascript:", "data:"))):
                self.bad = True


def dangerous(page):
    """Parse the page as a browser would and report any tag or attribute that
    would run script or load another page inside this one. Escaped text such
    as &lt;script&gt; is shown, not run, so it does not count."""
    scan = _Scan()
    scan.feed(page)
    return scan.bad


# ---------------------------------------------------------------- Part C

TOPICS = ["water", "schools", "health", "roads", "farming", "football", "markets", "power"]
COMMON = ["the", "and", "district", "people", "said", "council", "residents", "week", "new", "local"] + \
    [f"common{i}" for i in range(200)]


def articles(n=2000, words=60, p_common=0.6, p_topic=0.15, seed=590):
    """Short stories: 60% everyday words (a few very frequent), 15% words of the
    story's own topic, the rest topic words of any topic."""
    rng = random.Random(seed)
    vocab = {t: [f"{t}{i}" for i in range(40)] for t in TOPICS}
    common_w = [1 / (i + 1) for i in range(len(COMMON))]
    out = []
    for _ in range(n):
        t = rng.choice(TOPICS)
        ws = []
        for _ in range(words):
            r = rng.random()
            if r < p_common:
                ws.append(rng.choices(COMMON, weights=common_w)[0])
            elif r < p_common + p_topic:
                ws.append(rng.choice(vocab[t]))
            else:
                ws.append(rng.choice(vocab[rng.choice(TOPICS)]))
        out.append((t, ws))
    return out


def tfidf_vectors(docs):
    df = Counter(w for _, ws in docs for w in set(ws))
    n = len(docs)
    vecs = []
    for _, ws in docs:
        tf = Counter(ws)
        v = {w: (c / len(ws)) * math.log(n / df[w]) for w, c in tf.items()}
        norm = math.sqrt(sum(x * x for x in v.values())) or 1.0
        vecs.append({w: x / norm for w, x in v.items()})
    return vecs


def idf_example(docs, words=("the", "council", "water7")):
    """The worked example: in how many stories each word appears, and its idf."""
    n = len(docs)
    df = Counter(w for _, ws in docs for w in set(ws))
    return [(w, df[w], math.log(n / df[w])) for w in words]


def related(docs, method, queries=200, k=5):
    """For the first `queries` stories, the share of their k most related
    stories that are on the same topic."""
    if method == "tfidf":
        vecs = tfidf_vectors(docs)
        score = lambda a, b: sum(x * vecs[b].get(w, 0.0) for w, x in vecs[a].items())
    else:
        sets = [Counter(ws) for _, ws in docs]
        score = lambda a, b: sum(min(c, sets[b][w]) for w, c in sets[a].items())
    same = 0
    for q in range(queries):
        best = sorted((score(q, j), j) for j in range(len(docs)) if j != q)[-k:]
        same += sum(docs[j][0] == docs[q][0] for _, j in best)
    return same / (queries * k)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 59 lab")
    ap.add_argument("--keyframe-every", type=int, default=10, help="full copy every N revisions in Part A (default 10)")
    ap.add_argument("--queries", type=int, default=200, help="stories to find related stories for in Part C (default 200)")
    args = ap.parse_args()

    revs = revisions()
    full, _ = store(revs)
    deltas, steps = store(revs, args.keyframe_every)
    assert all(apply(revs[k - 1], delta(revs[k - 1], revs[k])) == revs[k] for k in range(1, len(revs)))
    print("Part A: 50 revisions of a 40-paragraph story")
    print(f"  full copy of every revision      : {full:9,} bytes")
    print(f"  deltas, full copy every {args.keyframe_every:<3}      : {deltas:9,} bytes; "
          f"rebuilding the latest applies {steps} deltas")

    print("\nPart B: six pieces of writer text, five of them attacks")
    for name, render in (("naive", render_naive), ("safe", render_safe)):
        bad = sum(dangerous(render(t)) for t in ATTACKS)
        print(f"  {name:5} renderer: {bad} of 6 pages carry markup the browser would run")
    print(f"  safe renderer keeps the real link: {render_safe(ATTACKS[-1])}")

    docs = articles()
    print(f"\nPart C: related stories for {args.queries} of 2,000 stories in 8 topics")
    for m in ("overlap", "tfidf"):
        print(f"  {'shared words' if m == 'overlap' else 'TF-IDF cosine':13}: {related(docs, m, args.queries):.1%} "
              f"of the top 5 are on the same topic")
