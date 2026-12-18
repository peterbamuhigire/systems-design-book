"""Chapter 89 lab: inverted index, ranking, prefix search, toy vector search, recall.

Standard library only. The toy vectors are hashed character trigrams (crc32), so there is no model,
no download and no network. Output is deterministic; timings are not printed by default.
"""
import math
import re
import statistics
import time
import zlib

STOP_WORDS = {"the", "of", "for", "and", "a", "an", "in", "to", "with"}
DIMS = 64


def tokenise(text):
    return [t for t in re.findall(r"[a-z0-9]+", text.lower()) if t not in STOP_WORDS]


def build_catalogue():
    drugs = ["Paracetamol", "Ibuprofen", "Amoxicillin", "Metformin", "Omeprazole", "Cetirizine", "Aspirin",
             "Loratadine", "Diclofenac", "Ciprofloxacin", "Albendazole", "Salbutamol", "Artemether", "Zinc",
             "Folic acid", "Vitamin C", "Amlodipine", "Atenolol", "Doxycycline", "Fluconazole"]
    forms = ["tablets", "capsules", "syrup", "cream", "drops"]
    strengths = [50, 100, 125, 200, 250, 400, 500, 750, 1000, 5]
    out = []
    for d in drugs:                                # 20 x 5 x 10 = 1000, then a second pack size gives 2000
        for f in forms:
            for s in strengths:
                out.append(f"{d} {f} {s} mg")
    out += [f"{x} pack of 30" for x in out]
    return out[:2000]


CATALOGUE = build_catalogue()


class InvertedIndex:
    def __init__(self, docs):
        """docs: list or dict of id -> text. A list uses positions as ids."""
        self.docs = dict(enumerate(docs)) if not isinstance(docs, dict) else dict(docs)
        self.post, self.length = {}, {}
        for i, text in self.docs.items():
            toks = tokenise(text)
            self.length[i] = len(toks)
            for t in toks:
                self.post.setdefault(t, {}).setdefault(i, 0)
                self.post[t][i] += 1

    def postings(self, term):
        return dict(self.post.get(term, {}))

    def idf(self, term):
        n = len(self.post.get(term, {}))
        return math.log(1 + len(self.docs) / n) if n else 0.0

    def _terms(self, query, doc):
        return [(t, self.post.get(t, {}).get(doc, 0) * self.idf(t) / math.sqrt(self.length[doc] or 1))
                for t in tokenise(query)]

    def score(self, query, doc):
        return sum(s for _, s in self._terms(query, doc))

    def explain(self, query, doc):
        """The per-term parts of the score, so one can say why a result is first."""
        return self._terms(query, doc)

    def search(self, query, limit=None):
        cand = {d for t in tokenise(query) for d in self.post.get(t, {})}
        ranked = sorted(cand, key=lambda d: (-round(self.score(query, d), 9), d))
        return ranked[:limit] if limit else ranked


class Trie:
    def __init__(self, words=()):
        self.root = {}
        for w in words:
            node = self.root
            for ch in w:
                node = node.setdefault(ch, {})
            node["$"] = True

    def with_prefix(self, prefix):
        node = self.root
        for ch in prefix:
            if ch not in node:
                return []
            node = node[ch]
        out = []

        def walk(n, acc):
            if "$" in n:
                out.append(acc)
            for ch in sorted(k for k in n if k != "$"):
                walk(n[ch], acc + ch)
        walk(node, prefix)
        return out


def precision(returned, relevant):
    return len([r for r in returned if r in relevant]) / len(returned) if returned else 0.0


def recall(returned, relevant):
    return len(set(returned) & set(relevant)) / len(relevant) if relevant else 1.0


def vectorise(text):
    v = [0] * DIMS
    for word in tokenise(text):
        padded = f"^{word}$"
        for i in range(len(padded) - 2):
            v[zlib.crc32(padded[i:i + 3].encode()) % DIMS] += 1
    return v


def cosine(a, b):
    na, nb = math.sqrt(sum(x * x for x in a)), math.sqrt(sum(x * x for x in b))
    return sum(x * y for x, y in zip(a, b)) / (na * nb) if na and nb else 0.0


_VECTORS = [vectorise(t) for t in CATALOGUE]
_INDEX = InvertedIndex(CATALOGUE)


def vector_search(query, k=5):
    q = vectorise(query)
    ranked = sorted(range(len(CATALOGUE)), key=lambda i: (-round(cosine(q, _VECTORS[i]), 9), i))
    return ranked[:k]


def keyword_search(query, k=5):
    return _INDEX.search(query, k)


def hybrid_search(query, k=5):
    """Reciprocal rank fusion of the two lists: a result high in either list rises."""
    score = {}
    for lst in (keyword_search(query, k), vector_search(query, k)):
        for rank, d in enumerate(lst):
            score[d] = score.get(d, 0) + 1 / (60 + rank)
    return sorted(score, key=lambda d: (-round(score[d], 12), d))[:k]


def _find(text):
    return CATALOGUE.index(text)


# Labelled set: the query and the one product that is wanted. The first six are clean; the last six have typos.
LABELLED = [
    ("paracetamol 500", "Paracetamol tablets 500 mg"), ("ibuprofen syrup 200", "Ibuprofen syrup 200 mg"),
    ("amoxicillin capsules 250", "Amoxicillin capsules 250 mg"), ("metformin 500 tablets", "Metformin tablets 500 mg"),
    ("zinc tablets 50", "Zinc tablets 50 mg"), ("cetirizine drops 5", "Cetirizine drops 5 mg"),
    ("paracetmol 500", "Paracetamol tablets 500 mg"), ("ibuprofn syrup 200", "Ibuprofen syrup 200 mg"),
    ("amoxicilin capsules 250", "Amoxicillin capsules 250 mg"), ("metformn 500 tablets", "Metformin tablets 500 mg"),
    ("zinc tablet 50", "Zinc tablets 50 mg"), ("cetirizin drops 5", "Cetirizine drops 5 mg"),
]


def evaluate(k=5):
    out = {}
    for name, fn in (("keyword", keyword_search), ("vector", vector_search), ("hybrid", hybrid_search)):
        hits = sum(_find(want) in fn(q, k) for q, want in LABELLED)
        out[name] = {"recall": hits / len(LABELLED)}
    out["keyword"]["work"] = sum(sum(len(_INDEX.post.get(t, {})) for t in tokenise(q)) for q, _ in LABELLED)
    out["vector"]["work"] = len(CATALOGUE) * len(LABELLED)
    return out


def median_timings(repeats=7):
    """Median seconds for the index against a full scan of every product. Not printed by default."""
    q = "paracetamol 500"
    toks = tokenise(q)

    def scan():
        return [i for i, t in enumerate(CATALOGUE) if all(w in tokenise(t) for w in toks)]
    runs = {"index": [], "scan": []}
    for _ in range(repeats):
        for name, fn in (("index", lambda: _INDEX.search(q)), ("scan", scan)):
            t0 = time.perf_counter()
            fn()
            runs[name].append(time.perf_counter() - t0)
    return {k: statistics.median(v) for k, v in runs.items()}


def _show(method, query, k):
    fn = {"keyword": keyword_search, "vector": vector_search, "hybrid": hybrid_search}[method]
    print(f"{method} search for '{query}', top {k}:")
    for rank, d in enumerate(fn(query, k), 1):
        extra = f": score {_INDEX.score(query, d):.3f}" if method == "keyword" else ""
        print(f"  {rank}. {CATALOGUE[d]}{extra}")


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description="Chapter 89 lab: keyword, vector and hybrid search over 2,000 products.")
    ap.add_argument("--query", help="run one query and print the top results")
    ap.add_argument("--method", choices=("keyword", "vector", "hybrid"), default="keyword")
    ap.add_argument("--k", type=int, default=5, help="how many results to print (with --query)")
    ap.add_argument("--explain", action="store_true", help="with --query: show each term's part of the top score")
    ap.add_argument("--prefix", help="list index terms that start with this prefix")
    ap.add_argument("--timing", action="store_true", help="print median seconds for the index and a full scan (varies by run)")
    a = ap.parse_args(argv)
    if a.query is None and a.prefix is None and not a.timing:
        print(f"{len(CATALOGUE)} products, {len(_INDEX.post)} distinct terms")
        for i in _INDEX.search("paracetamol 500", 3):
            print(f"  {CATALOGUE[i]}: score {_INDEX.score('paracetamol 500', i):.3f}")
        print("terms starting 'para':", Trie(_INDEX.post).with_prefix("para"))
        r = evaluate()
        print("method | recall at 5 | work units (postings read or comparisons)")
        for m in ("keyword", "vector", "hybrid"):
            print(f"{m} | {r[m]['recall']:.2f} | {r[m].get('work', 'both')}")
        print("typo query 'paracetmol': keyword finds", len(_INDEX.search("paracetmol")),
              "| vector top:", CATALOGUE[vector_search("paracetmol", 1)[0]])
        return
    if a.prefix is not None:
        print(f"terms starting '{a.prefix}':", Trie(_INDEX.post).with_prefix(a.prefix))
    if a.query is not None:
        _show(a.method, a.query, a.k)
        if a.explain:
            top = _INDEX.search(a.query, 1)
            if top:
                print("top keyword result", CATALOGUE[top[0]], "- parts of the score:")
                for t, part in _INDEX.explain(a.query, top[0]):
                    print(f"  {t}: {part:.3f}")
            else:
                print("keyword search finds nothing, so there is no score to explain")
    if a.timing:
        t = median_timings()
        print(f"median seconds: index {t['index']:.6f} | full scan {t['scan']:.6f}")


if __name__ == "__main__":
    main()
