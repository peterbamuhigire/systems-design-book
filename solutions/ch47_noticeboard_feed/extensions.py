"""Chapter 47 answer key, exercises 5 to 7. Run: python -m solutions.ch47_noticeboard_feed.extensions"""
import random

from labs.ch47_noticeboard_feed import feed_lab as lab


def finer_thresholds(values=(2_000, 5_000, 10_000, 20_000, 40_000)):
    """ex5: total daily work around the best threshold."""
    following, followers = lab.follow_graph()
    return [(t, *lab.costs(following, followers, t)) for t in values]


def inactive_share(active=0.4, seed=475):
    """ex6: with all-push, how many feed writes go to residents who open the
    app less than once a week (60% of them)?"""
    following, followers = lab.follow_graph()
    rng = random.Random(seed)
    inactive = {u for u in range(lab.USERS) if rng.random() >= active}
    total = wasted = 0.0
    for u, f in enumerate(following):
        for a in f:
            total += lab.posts_per_day(a)
            if u in inactive:
                wasted += lab.posts_per_day(a)
    return total, wasted


def storage(cap=200, days=30):
    """ex7: notices stored in pushed feeds after 30 days, with each feed capped."""
    following, followers = lab.follow_graph()
    per_feed = [min(cap, sum(lab.posts_per_day(a) for a in f) * days) for f in following]
    uncapped = sum(sum(lab.posts_per_day(a) for a in f) * days for f in following)
    return uncapped, sum(per_feed)


if __name__ == "__main__":
    for t, w, r, m in finer_thresholds():
        print(f"ex5 pull accounts with at least {t:6,} followers: {w + r:,.0f} operations a day; up to {m} merged")
    total, wasted = inactive_share()
    print(f"ex6 all push: {total:,.0f} feed writes a day, {wasted:,.0f} ({wasted / total:.0%}) to residents who rarely open the app")
    uncapped, capped = storage()
    print(f"ex7 30 days of pushed notices: {uncapped:,.0f} entries; with feeds capped at 200, {capped:,.0f}")
