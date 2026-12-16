"""Chapter 38 answer key, exercises 4 to 6. Run: python -m solutions.ch38_medicine_autocomplete.extensions"""
from labs.ch38_medicine_autocomplete import autocomplete_lab as lab


def built():
    names = lab.medicine_names()
    counts = dict.fromkeys(names, 0.0)
    for w in lab.query_stream(names, 20_000, 1):
        counts[w] += 1
    trie = lab.Trie()
    for w in names:
        trie.insert(w, counts[w])
    trie.build_top_k()
    return names, trie


def prefix_lengths(lengths=(1, 2, 3, 4, 5)):
    """ex4: how often the medicine looked up is in the top 5 after typing n letters."""
    names, trie = built()
    looked_up = lab.query_stream(names, 5000, 4)
    return [(n, sum(w in trie.complete_from_cache(w[:n]) for w in looked_up) / len(looked_up)) for n in lengths]


def memory():
    """ex5: nodes in the trie, and entries stored by the top-5 cache."""
    names, trie = built()
    nodes, entries, stack = 0, 0, [trie.root]
    while stack:
        n = stack.pop()
        nodes += 1
        entries += len(n.top)
        stack.extend(n.children.values())
    return len(names), sum(len(w) for w in names), nodes, entries


def debounce_sweep(delays=(0, 100, 200, 300, 500)):
    """ex6: requests per name typed, over 1,000 names, for each debounce delay."""
    names = lab.medicine_names()[:1000]
    return [(d, sum(lab.typing_requests(w, d, seed=i) for i, w in enumerate(names)) / len(names)) for d in delays]


if __name__ == "__main__":
    for n, share in prefix_lengths():
        print(f"ex4 after {n} letter{'s' if n > 1 else ''}: the medicine wanted is in the top 5 for {share:.1%} of lookups")
    n_names, letters, nodes, entries = memory()
    print(f"ex5 {n_names:,} names, {letters:,} letters; trie of {nodes:,} nodes; top-5 cache holds {entries:,} entries")
    for d, per in debounce_sweep():
        print(f"ex6 debounce {d:3} ms: {per:.1f} requests per name typed")
