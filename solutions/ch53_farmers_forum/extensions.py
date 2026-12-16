"""Chapter 53 answer key, exercises 4 to 6. Run: python -m solutions.ch53_farmers_forum.extensions"""
from labs.ch53_farmers_forum import forum_lab as lab


def prior(a=2, b=2):
    """ex4: a Bayesian average, (up + a) / (votes + a + b): every answer starts
    as if it had a helpful and b unhelpful votes. Compared with Wilson."""
    data = lab.answers()
    right = total = 0
    for qs in data:
        top = max(qs, key=lambda x: (x[1] + a) / (x[1] + x[2] + a + b))
        right += top[0] == max(x[0] for x in qs)
        total += top[0]
    zero = sum(x[1] + x[2] == 0 for qs in data for x in qs)
    return right / len(data), total / len(data), lab.rank_answers(data, "wilson"), zero


def gravities(values=(1.2, 1.8, 2.5)):
    """ex5: the gravity exponent sets how fast questions fall."""
    return [(g, lab.front_page(gravity=g)) for g in values]


def path_costs(width=6):
    """ex6: depth and length of the longest path, and how many rows change if
    the comment with the largest subtree is moved under another parent."""
    rows = lab.thread()
    path = lab.paths(rows, width)
    deepest = max(p.count("/") + 1 for p in path.values())
    longest = max(len(p) for p in path.values())
    subtree = {i: sum(1 for p in path.values() if p.startswith(path[i] + "/")) + 1 for i, _ in rows}
    return deepest, longest, max(subtree.values())


if __name__ == "__main__":
    right, q, (w_right, w_q), zero = prior()
    print(f"ex4 Bayesian average (2, 2): best on top {right:.1%}, helpfulness {q:.3f}; "
          f"Wilson {w_right:.1%}, {w_q:.3f}; answers with no votes: {zero}")
    for g, age in gravities():
        print(f"ex5 gravity {g}: median age of the top 10 is {age:.1f} hours")
    deepest, longest, moved = path_costs()
    print(f"ex6 deepest comment {deepest} levels; longest path {longest} characters; "
          f"moving the largest subtree rewrites {moved} rows")
