"""Chapter 50 answer key, exercises 5 to 7. Run: python -m solutions.ch50_local_music.extensions"""
from collections import Counter

from labs.ch50_local_music import music_lab as lab


def new_release_slot(genre=1):
    """ex5: keep 9 slots for similar songs and give the tenth to today's new
    release, but only for listeners whose most-played genre is the release's."""
    train, test = lab.listening()
    sim, count = lab.similarity(train)
    new = len(lab.GENRES) * lab.SONGS_PER_GENRE
    reach, hits = 0, 0
    for heard, hidden in zip(train, test):
        recs = lab.recommend(heard, sim, count, k=10)
        top_genre = Counter(lab.song_genre(s) for s in heard).most_common(1)[0][0]
        if top_genre == genre:
            recs = recs[:9] + [new]
            reach += 1
        hits += bool(set(recs) & hidden)
    return reach, hits / len(train), lab.hit_rate(train, test, sim, count, "similar")


def wrong_guesses(values=(0.1, 0.2, 0.5)):
    """ex6: how often the listener picks something else."""
    return [(p, lab.next_song(prefetch="whole", other_choice=p), lab.next_song(prefetch="start", other_choice=p))
            for p in values]


def best_hot_tier(values=(500, 1000, 2000, 2200, 3000, 5000, 10_000)):
    """ex7: the cheapest number of hot songs, and the rule behind it: a song
    belongs in the hot tier while its cold reads cost more than the extra storage."""
    rows = [(k, *lab.tier_cost(k)) for k in values]
    h_all = sum(1 / r for r in range(1, 100_001))
    read_cost_rank1 = 50_000_000 * 4 / 1000 * 0.02 / h_all        # cold reads of the top song
    extra_storage = 8 / 1000 * (20 - 1)
    return rows, int(read_cost_rank1 / extra_storage)


if __name__ == "__main__":
    reach, with_slot, without = new_release_slot()
    print(f"ex5 a slot for the new afrobeat release reaches {reach} listeners; hit rate {without:.1%} -> {with_slot:.1%}")
    for p, whole, start in wrong_guesses():
        print(f"ex6 listener picks something else {p:.0%} of the time: whole song wastes {whole[2]:,.0f} MB; "
              f"first 15 s wastes {start[2]:,.0f} MB; average start {start[0]:.2f} s")
    rows, cutoff = best_hot_tier()
    for k, cost, share in rows:
        print(f"ex7 {k:6,} songs hot: {cost:6,.0f} units, {share:.1%} of plays hot")
    print(f"ex7 rule: keep a song hot while its rank is below {cutoff:,}")
