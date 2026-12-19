"""Chapter 50 lab: a streaming service for local music.

Part A recommends songs from what listeners have played (item-to-item
collaborative filtering) and compares it with "most popular". Part B starts
the next song instantly by fetching it early, and counts the data wasted when
the guess is wrong. Part C splits the catalogue between a fast, dear storage
tier and a slow, cheap one.
"""
import argparse
import math
import random
from collections import Counter, defaultdict

GENRES = ["gospel", "afrobeat", "kadongo kamu", "bongo flava", "hip hop"]
SONGS_PER_GENRE = 100


def song_genre(song):
    return song // SONGS_PER_GENRE


def listening(listeners=2000, plays=30, held_out=5, seed=50):
    """Each listener has one or two favourite genres and plays mostly popular
    songs from them. The last `held_out` distinct songs are hidden for testing.
    Returns (train, test): lists of sets, one per listener."""
    rng = random.Random(seed)
    ranks = list(range(1, SONGS_PER_GENRE + 1))
    weights = [1 / r for r in ranks]                       # within a genre, a few songs are hits
    cum = []
    total = 0.0
    for w in weights:
        total += w
        cum.append(total)
    train, test = [], []
    for _ in range(listeners):
        favs = rng.sample(range(len(GENRES)), rng.choice((1, 2)))
        heard = []
        while len(heard) < plays:
            g = rng.choice(favs) if rng.random() < 0.8 else rng.randrange(len(GENRES))
            s = g * SONGS_PER_GENRE + rng.choices(range(SONGS_PER_GENRE), cum_weights=cum)[0]
            if s not in heard:
                heard.append(s)
        train.append(set(heard[:-held_out]))
        test.append(set(heard[-held_out:]))
    return train, test


def similarity(train):
    """Cosine similarity between songs from how many listeners played both."""
    count, co = Counter(), defaultdict(Counter)
    for songs in train:
        count.update(songs)
        for a in songs:
            for b in songs:
                if a != b:
                    co[a][b] += 1
    sim = {a: {b: n / math.sqrt(count[a] * count[b]) for b, n in nbrs.items()}
           for a, nbrs in co.items()}
    return sim, count


def recommend(heard, sim, count, k=10, method="similar"):
    if method == "popular":
        return [s for s, _ in count.most_common() if s not in heard][:k]
    score = Counter()
    for a in heard:
        for b, w in sim.get(a, {}).items():
            if b not in heard:
                score[b] += w
    return [s for s, _ in score.most_common(k)]


def hit_rate(train, test, sim, count, method, k=10):
    """Share of listeners for whom at least one hidden song is in the top k."""
    hits = sum(bool(set(recommend(h, sim, count, k, method)) & t) for h, t in zip(train, test))
    return hits / len(train)


def next_song(sessions=500, songs=20, prefetch="none", seed=500, other_choice=0.2):
    """Song transitions on a phone. A song is 4 minutes at 128 kbit/s (3.84 MB).
    Playback needs 10 s buffered to start. With 'none' the next song is fetched
    when it is needed; 'whole' fetches all of the predicted next song during the
    current one; 'start' fetches only its first 15 s. In `other_choice` of
    transitions the listener picks something else, so the prefetch is wasted.
    Returns (average start delay in s, share of starts over 2 s, MB wasted)."""
    rng = random.Random(seed)
    song_mb, start_mbit = 3.84, 10 * 0.128
    delays, wasted = [], 0.0
    for _ in range(sessions):
        bw = rng.uniform(0.2, 2.0)                          # Mbit/s for this session
        for _ in range(songs - 1):
            guessed = rng.random() >= other_choice
            if prefetch != "none" and guessed:
                delays.append(0.0)
                continue
            if prefetch == "whole":
                wasted += song_mb
            elif prefetch == "start":
                wasted += 15 * 0.128 / 8
            delays.append(0.3 + start_mbit / bw)            # a round trip, then 10 s of audio
    return sum(delays) / len(delays), sum(d > 2 for d in delays) / len(delays), wasted


def tier_cost(hot_songs, catalogue=100_000, plays=50_000_000, stored_mb=8, played_mb=4,
              hot_gb=20.0, cold_gb=1.0, cold_read_gb=0.02):
    """Monthly cost in made-up units: hot storage 20 per GB, cold storage 1 per GB
    plus 0.02 per GB read. Plays follow Zipf's law over the catalogue; the most
    played `hot_songs` live in the hot tier. Returns (cost, share of plays hot)."""
    h_all = sum(1 / r for r in range(1, catalogue + 1))
    hot_share = sum(1 / r for r in range(1, hot_songs + 1)) / h_all
    storage = (hot_songs * hot_gb + (catalogue - hot_songs) * cold_gb) * stored_mb / 1000
    reads = (1 - hot_share) * plays * played_mb / 1000 * cold_read_gb
    return storage + reads, hot_share


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 50 lab")
    ap.add_argument("--listeners", type=int, default=2000, help="listeners in Part A (default 2000)")
    ap.add_argument("--hot-songs", type=int, default=2000, help="songs kept in the hot tier in Part C (default 2000)")
    args = ap.parse_args()

    train, test = listening(args.listeners)
    sim, count = similarity(train)
    print(f"Part A: recommending 10 songs to {args.listeners:,} listeners (500 songs, 5 genres)")
    print(f"  most popular        : hit rate {hit_rate(train, test, sim, count, 'popular'):.1%}")
    print(f"  similar songs       : hit rate {hit_rate(train, test, sim, count, 'similar'):.1%}")
    new_release = len(GENRES) * SONGS_PER_GENRE             # a song added today: nobody has played it
    reach = sum(new_release in recommend(h, sim, count) for h in train)
    print(f"  a new release nobody has played yet reaches {reach} listeners")

    print("\nPart B: starting the next song on mobile data (0.2 to 2 Mbit/s)")
    for mode in ("none", "whole", "start"):
        avg, slow, wasted = next_song(prefetch=mode)
        print(f"  prefetch {mode:5}: average start {avg:.2f} s; {slow:.0%} of starts over 2 s; {wasted:,.0f} MB wasted")

    print("\nPart C: storage tiers for 100,000 songs and 50 million plays a month")
    for k in (0, args.hot_songs, 100_000):
        cost, share = tier_cost(k)
        print(f"  {k:7,} songs hot: {share:6.1%} of plays from the hot tier; {cost:9,.0f} units a month")
