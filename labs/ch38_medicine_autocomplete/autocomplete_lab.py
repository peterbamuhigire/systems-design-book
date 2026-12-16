"""Chapter 38 lab: medicine-name autocomplete for pharmacies.

Pharmacists type the first letters of a medicine and expect the five most
likely names at once, on slow connections. Part A compares three ways to
answer a prefix; Part B shows why popularity counts must decay; Part C counts
the requests a phone sends while someone types, with and without debouncing.
The names are made up from common drug-name syllables.
"""
import argparse
import heapq
import random

STARTS = ["amo", "amp", "art", "ato", "azi", "cef", "cip", "clo", "co", "dox", "eso", "flu", "gli", "hyd",
          "ibu", "lev", "lor", "met", "mic", "nif", "ome", "par", "pro", "qui", "ran", "sal", "ser", "sul", "tet", "val"]
MIDDLES = ["xi", "pi", "te", "ro", "va", "ce", "lo", "na", "mi", "fe", "ta", "zo", "ri", "do", "le"]
ENDS = ["cillin", "mether", "statin", "mycin", "floxacin", "zole", "pril", "sartan", "dine", "fen", "mol", "tine", "pam", "lone"]


def medicine_names(n=3000, seed=38):
    possible = len(STARTS) * 2 * len(MIDDLES) * len(ENDS)
    if n > possible // 2:
        raise SystemExit(f"at most {possible // 2:,} names can be made from these syllables")
    rng = random.Random(seed)
    names = set()
    while len(names) < n:
        names.add(rng.choice(STARTS) + rng.choice(MIDDLES) * rng.randint(1, 2) + rng.choice(ENDS))
    return sorted(names)


class Node:
    __slots__ = ("children", "count", "top")

    def __init__(self):
        self.children, self.count, self.top = {}, 0.0, []


class Trie:
    def __init__(self, k=5):
        self.root, self.k = Node(), k
        self.visited = 0                                   # nodes touched, the cost we compare

    def insert(self, word, count=0.0):
        node = self.root
        for ch in word:
            node = node.children.setdefault(ch, Node())
        node.count = count

    def _find(self, prefix):
        node = self.root
        for ch in prefix:
            self.visited += 1
            node = node.children.get(ch)
            if node is None:
                return None
        return node

    def complete_by_walking(self, prefix):
        """Visit every word under the prefix, keep the k most popular."""
        node = self._find(prefix)
        if node is None:
            return []
        found, stack = [], [(node, prefix)]
        while stack:
            n, word = stack.pop()
            self.visited += 1
            if n.count:
                found.append((n.count, word))
            stack.extend((c, word + ch) for ch, c in n.children.items())
        return [w for _, w in heapq.nlargest(self.k, found)]

    def build_top_k(self):
        """Store the k most popular completions at every node, computed bottom-up."""
        def fill(node, word):
            cands = [(node.count, word)] if node.count else []
            for ch, child in node.children.items():
                cands += fill(child, word + ch)
            node.top = heapq.nlargest(self.k, cands)
            return node.top
        fill(self.root, "")

    def complete_from_cache(self, prefix):
        node = self._find(prefix)
        return [w for _, w in node.top] if node else []


def scan_list(names, counts, prefix, k=5):
    """No index: look at every name."""
    return [w for _, w in heapq.nlargest(k, ((counts[w], w) for w in names if w.startswith(prefix) and counts[w]))]


def query_stream(names, n, seed, favourites=None, boost=0.0):
    """Which medicine each pharmacist is looking up, by Zipf popularity. With
    `favourites`, those names take an extra `boost` share (a season's outbreak)."""
    order = names[:]
    random.Random(0).shuffle(order)                 # popularity order: the same in every stream
    rng = random.Random(seed)
    weights = [1 / (i + 1) for i in range(len(order))]
    out = rng.choices(order, weights=weights, k=n)
    if favourites:
        out = [rng.choice(favourites) if rng.random() < boost else w for w in out]
    return out


def decay_experiment(names, half_life_days=None, seed=380):
    """60 days of lookups. For 50 days popularity is steady; then a malaria
    season makes 20 artemether-type names take 30% of lookups. Counts either
    add up for ever or decay with a half-life. Score: in the last 10 days,
    how often the medicine looked up is in the top 5 for its first 3 letters,
    for the season's medicines and for all lookups."""
    season = [w for w in names if w.endswith("mether")][:20]
    counts = dict.fromkeys(names, 0.0)
    hits = total = season_hits = season_total = 0
    for day in range(60):
        if half_life_days:
            f = 0.5 ** (1 / half_life_days)
            for w in counts:
                counts[w] *= f
        lookups = query_stream(names, 2000, seed + day, season if day >= 50 else None, 0.3)
        if day >= 50:
            by_prefix = {}
            for w in lookups:
                p = w[:3]
                if p not in by_prefix:
                    by_prefix[p] = scan_list(names, counts, p)
                hits += w in by_prefix[p]
                total += 1
                if w in season:
                    season_hits += w in by_prefix[p]
                    season_total += 1
        for w in lookups:
            counts[w] += 1
    return season_hits / season_total, hits / total


def typing_requests(word, debounce_ms, seed=381):
    """Keystroke gaps 80-250 ms, with a pause of 600 ms half-way. Without
    debouncing every keystroke sends a request; with it, a request goes only
    after the typist has paused for debounce_ms."""
    rng = random.Random(seed)
    gaps = [rng.uniform(80, 250) for _ in word]
    gaps[len(word) // 2] = 600
    if debounce_ms == 0:
        return len(word)
    return sum(1 for g in gaps[1:] if g >= debounce_ms) + 1      # plus the last keystroke


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 38 lab")
    ap.add_argument("--names", type=int, default=3000, help="medicine names in the list (default 3,000)")
    ap.add_argument("--half-life", type=float, default=7, help="half-life of popularity in days for Part B (default 7)")
    args = ap.parse_args()

    names = medicine_names(args.names)
    lookups = query_stream(names, 20_000, 1)
    counts = dict.fromkeys(names, 0.0)
    for w in lookups:
        counts[w] += 1
    trie = Trie()
    for w in names:
        trie.insert(w, counts[w])
    prefixes = [w[:3] for w in query_stream(names, 2000, 2)]

    print(f"Part A: {len(names):,} names; 2,000 lookups of 3-letter prefixes, top 5 each")
    scanned = sum(len(names) for _ in prefixes)
    print(f"  scan the whole list      : {scanned / len(prefixes):8,.0f} names examined per lookup")
    trie.visited = 0
    walk = [trie.complete_by_walking(p) for p in prefixes]
    print(f"  walk the trie below it   : {trie.visited / len(prefixes):8,.0f} nodes visited per lookup")
    trie.build_top_k()
    trie.visited = 0
    cached = [trie.complete_from_cache(p) for p in prefixes]
    print(f"  top 5 stored at each node: {trie.visited / len(prefixes):8,.0f} nodes visited per lookup")
    same = sum(a == b == scan_list(names, counts, p) for a, b, p in zip(walk, cached, prefixes))
    print(f"  all three give the same answer for {same:,} of {len(prefixes):,} lookups")

    print("\nPart B: a malaria season from day 50; is the medicine looked up in the top 5 for its first 3 letters?")
    for label, hl in (("counts kept for ever", None), (f"counts with a {args.half_life:g}-day half-life", args.half_life)):
        season, everything = decay_experiment(names, hl)
        print(f"  {label:29}: season's medicines {season:.1%}; all lookups {everything:.1%} (days 50-59)")

    word = "artexixemether"
    print(f"\nPart C: typing '{word}' ({len(word)} keystrokes)")
    for d in (0, 100, 300):
        label = "no debouncing" if d == 0 else f"debounce {d} ms"
        print(f"  {label:15}: {typing_requests(word, d)} requests")
