"""Chapter 47 lab: a district community noticeboard feed.

Residents follow the accounts they care about: neighbours, their church or
mosque, the market association, the district office, a local radio station.
Opening the app shows the newest notices from everyone they follow. Part A
builds a follow graph in which a few accounts have most of the followers.
Part B compares building feeds when a notice is posted (push), when a feed is
opened (pull), and a hybrid that pushes for ordinary accounts and pulls for
popular ones, over a range of thresholds. Part C looks at the moment the most
popular account posts.
"""
import argparse
import collections
import random

USERS = 50_000


def follow_graph(users=USERS, follows=30, skew=1.1, seed=47):
    """Each user follows `follows` accounts, chosen with probability falling as
    1 / rank ** skew (a few accounts are followed by many)."""
    rng = random.Random(seed)
    cum, total = [], 0.0
    for r in range(users):
        total += 1 / (r + 1) ** skew
        cum.append(total)
    population = range(users)
    following = []
    for u in range(users):
        chosen = set()
        while len(chosen) < follows:
            chosen.update(rng.choices(population, cum_weights=cum, k=follows - len(chosen)))
        chosen.discard(u)
        following.append(chosen)
    followers = collections.Counter(a for f in following for a in f)
    return following, followers


def posts_per_day(account):
    """The most-followed accounts are organisations that post often."""
    return 10 if account < 50 else 0.3


def costs(following, followers, threshold, opens_per_day=5):
    """Daily work if accounts with at least `threshold` followers are pulled at
    read time and the rest pushed at write time. Returns (feed writes,
    accounts read at feed opens, most pulled accounts merged in one open)."""
    pulled = {a for a, n in followers.items() if n >= threshold}
    writes = sum(posts_per_day(a) * n for a, n in followers.items() if a not in pulled)
    per_open = [1 + len(f & pulled) for f in following]        # the pushed feed, plus each pulled account
    reads = sum(per_open) * opens_per_day
    return writes, reads, max(per_open)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 47 lab")
    ap.add_argument("--follows", type=int, default=30, help="accounts each resident follows (default 30)")
    ap.add_argument("--opens", type=int, default=5, help="times a day each resident opens the feed (default 5)")
    args = ap.parse_args()

    following, followers = follow_graph(follows=args.follows)
    top = followers.most_common(3)
    print(f"Part A: {USERS:,} residents, each following {args.follows} accounts")
    print(f"  most-followed accounts: {top[0][1]:,}, {top[1][1]:,} and {top[2][1]:,} followers; "
          f"median account {sorted(followers.values())[len(followers) // 2]} followers")

    print(f"\nPart B: daily work; each resident opens the feed {args.opens} times a day")
    print("  pull accounts with at least   feed writes   accounts read   total     most merged in one open")
    rows = [("nobody (all push)", 10**9), ("10,000 followers", 10_000), ("1,000 followers", 1_000),
            ("100 followers", 100), ("10 followers", 10), ("everybody (all pull)", 0)]
    for label, t in rows:
        w, r, m = costs(following, followers, t, args.opens)
        print(f"  {label:28} {w:12,.0f} {r:15,} {w + r:10,.0f} {m:12}")

    n = top[0][1]
    print("\nPart C: the most-followed account posts a notice")
    print(f"  push: {n:,} feed writes at once; at 10,000 writes a second, the last follower sees it after {n / 10_000:.1f} s")
    print(f"  pull: no writes; each of its {n:,} followers reads it at the next open")
