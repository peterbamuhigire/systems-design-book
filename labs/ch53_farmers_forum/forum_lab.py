"""Chapter 53 lab: a question-and-answer forum for farmers.

Farmers ask about pests, seed and prices; extension officers and other farmers
answer; readers vote answers helpful or not. Part A ranks answers. Part B ranks
the questions on the front page. Part C stores and reads comment threads.
"""
import argparse
import math
import random


def wilson(up, n, z=1.96):
    """Lower bound of the 95% Wilson interval for the share of helpful votes."""
    if n == 0:
        return 0.0
    p = up / n
    spread = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (p + z * z / (2 * n) - spread) / (1 + z * z / n)


def score(up, down, method):
    n = up + down
    if method == "net":
        return up - down
    if method == "ratio":
        return up / n if n else 0.0
    return wilson(up, n)


def answers(questions=1000, per_question=8, seed=53):
    """Each answer has a true helpfulness (the share of readers who would vote it
    helpful) and a number of votes that depends on when it was posted, not on
    how good it is. Returns a list of questions, each a list of (q, up, down)."""
    rng = random.Random(seed)
    out = []
    for _ in range(questions):
        qs = []
        for _ in range(per_question):
            q = rng.uniform(0.3, 0.95)
            n = int(rng.expovariate(1 / 15))           # many answers get a few votes, some get many
            up = sum(rng.random() < q for _ in range(n))
            qs.append((q, up, n - up))
        out.append(qs)
    return out


def rank_answers(data, method):
    """Share of questions whose top-ranked answer is the truly best one, and the
    average true helpfulness of the top-ranked answers."""
    best = total = 0
    for qs in data:
        top = max(qs, key=lambda a: score(a[1], a[2], method))
        best += top[0] == max(a[0] for a in qs)
        total += top[0]
    return best / len(data), total / len(data)


def hot(votes, age_h, method, gravity=1.8):
    """'votes': total votes. 'gravity': (votes) / (age + 2)^1.8, so an old
    question must keep earning votes to stay on top."""
    if method == "votes":
        return votes
    return votes / (age_h + 2) ** gravity


def front_page(hours=48, per_hour=20, method="gravity", seed=530, gravity=1.8):
    """Questions arrive for 48 hours; each gets votes at a rate that decays with
    age. Returns the median age in hours of the top 10 at the end."""
    rng = random.Random(seed)
    posts = []                                          # (posted at, appeal)
    for h in range(hours):
        for _ in range(per_hour):
            posts.append((h + rng.random(), rng.lognormvariate(0, 1)))
    now = float(hours)
    ranked = []
    for t, appeal in posts:
        age = now - t
        votes = appeal * 10 * (1 - math.exp(-age / 6))    # most of a question's votes come in its first day
        ranked.append((hot(votes, age, method, gravity), age))
    ranked.sort(reverse=True)
    ages = sorted(a for _, a in ranked[:10])
    return (ages[4] + ages[5]) / 2


def thread(comments=200, seed=531):
    """A comment thread: each comment replies to the question (parent None) or to
    an earlier comment. Returns a list of (id, parent)."""
    rng = random.Random(seed)
    out = []
    for i in range(1, comments + 1):
        parent = None if i == 1 or rng.random() < 0.3 else rng.randrange(1, i)
        out.append((i, parent))
    return out


def read_by_parent(rows):
    """Adjacency list: one query for the top-level comments, then one per comment
    to fetch its replies. Returns (queries, display order)."""
    children = {}
    for i, p in rows:
        children.setdefault(p, []).append(i)
    queries, order = 0, []

    def walk(parent):
        nonlocal queries
        queries += 1                                    # SELECT ... WHERE parent = ?
        for c in children.get(parent, []):
            order.append(c)
            walk(c)
    walk(None)
    return queries, order


def paths(rows, width):
    """Materialised path: each comment stores its ancestors' ids joined by '/'.
    With width 0 the ids are written as they are; otherwise zero-padded."""
    path = {}
    for i, p in rows:
        me = str(i).zfill(width) if width else str(i)
        path[i] = me if p is None else path[p] + "/" + me
    return path


def read_by_path(rows, width):
    """One query, ORDER BY path. Returns (queries, display order)."""
    path = paths(rows, width)
    return 1, sorted(path, key=lambda i: path[i])


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 53 lab")
    ap.add_argument("--questions", type=int, default=1000, help="questions in Part A (default 1000)")
    ap.add_argument("--path-width", type=int, default=6, help="digits per id in Part C's paths (default 6)")
    args = ap.parse_args()

    data = answers(args.questions)
    print(f"Part A: ranking 8 answers on each of {args.questions:,} questions")
    print(f"  one answer with 1 helpful vote vs one with 95 of 100: ratio {score(1, 0, 'ratio'):.2f} vs "
          f"{score(95, 5, 'ratio'):.2f}; Wilson {score(1, 0, 'wilson'):.2f} vs {score(95, 5, 'wilson'):.2f}")
    for m in ("net", "ratio", "wilson"):
        right, q = rank_answers(data, m)
        print(f"  by {m:6}: best answer on top for {right:.1%} of questions; top answers' helpfulness {q:.3f}")

    print("\nPart B: the front page after 48 hours (20 questions an hour)")
    for m in ("votes", "gravity"):
        print(f"  by {m:7}: median age of the top 10 is {front_page(method=m):.1f} hours")

    rows = thread()
    q_parent, right_order = read_by_parent(rows)
    print("\nPart C: reading a thread of 200 comments in display order")
    print(f"  parent id only            : {q_parent} queries")
    q_path, order = read_by_path(rows, args.path_width)
    label = f"path, ids padded to {args.path_width}" if args.path_width else "path, ids unpadded"
    wrong = sum(a != b for a, b in zip(order, right_order))
    print(f"  {label:26}: {q_path} query; {wrong} comments out of place")
    _, raw = read_by_path(rows, 0)
    print(f"  path, ids unpadded        : 1 query; {sum(a != b for a, b in zip(raw, right_order))} comments out of place")
