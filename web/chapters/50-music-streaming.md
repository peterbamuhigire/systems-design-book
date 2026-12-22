---
title: "A streaming service for local music"
description: "Recommend from plays, find a way in for new songs, prefetch and split storage. A worked example, plain explanations and a lab to run yourself."
chapter: 50
part: 6
needs: [40, 49]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter 40](ch:40) (a delivery network serves files near the listener) and [Chapter 49](ch:49) (media is cut into segments and the player adapts its quality). You will meet: item-to-item similarity, prefetch, storage tiers. Time: about 1.5 hours to read, 1 hour for the lab.*

![A young woman with earphones sits by a bus window and holds a phone. In the glass ahead of her a singer with a microphone and a man playing a drum appear as a faint reflection. Trees and shops pass outside.](../images/ch50-opening.svg)

**Opening picture.** She has just started one song. The service must already have the next one ready, and it may be by someone she has never heard.

## 50.1 The problem: A listener expects the next song at once, and the service must recommend, prefetch and store sensibly

A new service streams music by local artists: gospel, afrobeat, kadongo kamu, bongo flava, hip hop. Listeners use phones on mobile data and want the next song to start at once. The catalogue grows every week, a handful of songs get most of the plays, and the service must suggest songs listeners will like, including new releases nobody has heard yet.

The service must choose what to recommend, what to fetch before it is asked for, and where to store 100,000 songs so that storage does not eat the margin. The question: how do we recommend songs listeners will like, including new releases, and fetch the next song before it is asked for?

## 50.2 Learning goals: Recommend from plays, find a way in for new songs, prefetch and split storage

By the end of this chapter you will be able to:

- compute item-to-item similarity from plays and use it to recommend;
- measure a recommender against a simple baseline with held-out plays;
- explain the cold-start problem and one way around it;
- prefetch to hide start-up delay without wasting data;
- split a catalogue between storage tiers by cost.

## 50.3 Core ideas: Similarity from plays, a route for new songs, prefetch and two storage tiers

**Item-to-item similarity.** Two songs are similar when the same listeners play both. Cosine similarity divides the number of shared listeners by the square root of the product of each song's listeners, so a hit played by everyone is not similar to everything. A listener's recommendations are the songs with the highest total similarity to what they have played.

*Cold start.* Similarity comes from plays, so a song nobody has played is never recommended. New songs need another route in: a slot for new releases by genre or artist, until they collect plays.

**Prefetch.** While a song plays, the app fetches the start of the song most likely to come next, so it can begin at once. A wrong guess wastes the data fetched.

**Storage tiers.** A hot tier is fast and dear to store; a cold tier is cheap to store but slower and charges per read. Plays follow Zipf's law, so a few thousand songs carry most of the plays (Figure 50.1).

![A phone plays a song and has already fetched the first 15 seconds of the likely next song. Songs come from two storage tiers: a hot tier, fast and dear to store, which serves most plays, and a cold tier, slower and cheap to store with a charge for each read, which serves the rest. Every play is recorded. A nightly job finds similar songs from the plays and sends suggestions back to the phone. New songs, which nobody has played, join the suggestions through a reserved slot, not through the job. Of the listeners given 10 suggestions, 78.1% found at least one song they went on to play when the choice was by similarity, against 46.5% with the most popular songs.](../images/ch50-figure-50-1.svg)

**Figure 50.1.** Two storage tiers hold the songs, and a nightly job chooses what to suggest. While one song plays, the phone fetches the start of the likely next one. Source: section 50.3 and the lab in section 50.7.

*Takeaway.* Score songs by shared listeners, give new songs a route in, prefetch only the likely next song, and keep a song hot only while its reads cost more than its storage.

## 50.4 Worked example: A national hit shares 100 listeners with song A yet scores 0.16, against 0.30 for a local song

How similar is a local gospel song A, played by 400 listeners, to two others? Table 50.1 works it out.

**Table 50.1.** Cosine similarity of two songs by shared listeners

| Pair | Shared listeners | Cosine similarity |
| --- | --- | --- |
| A and B (100 listeners) | 60 | 60 / √(400 × 100) = 0.30 |
| A and C, a national hit (1,000 listeners) | 100 | 100 / √(400 × 1,000) ≈ 0.16 |

C shares more listeners with A but is less similar: almost everyone plays C, so sharing it says little about taste.

*Steps to check the table.*

1. Song A has 400 listeners and song B has 100; they share 60, so the cosine is 60 ÷ √(400 × 100) = 60 ÷ 200 = 0.30.
2. Song C has 1,000 listeners and shares 100 with A, so 100 ÷ √(400 × 1,000) ≈ 100 ÷ 632 ≈ 0.16.
3. C shares more listeners with A but scores lower, because nearly everyone plays C.

*Try it with.* Song D has 225 listeners and shares 90 of them with song A (400 listeners). What is the cosine similarity of A and D, and is D closer to A than B is?

## 50.5 Trade-offs in practice: Popular or personal, exploring or exploiting, prefetch depth and hot tier size

- *Popular or personal.* Popularity is simple and works for new listeners; similarity is better once a listener has history. Choose popularity when the listener is new; choose similarity once there is history to compare.
- *Exploring or exploiting.* Slots for new releases cost a little accuracy today and give new artists a chance.
- *Prefetch depth.* Whole songs waste data on wrong guesses; the first seconds hide the delay as well. Prefetch only the first seconds when data is metered; prefetch whole songs only when data is cheap and wrong guesses are rare.
- *Hot tier size.* Too small pays for slow, metered reads; too large pays for storing songs nobody plays.

## 50.6 Common mistakes: Four ways a music service recommends the wrong songs or wastes data

- *Raw co-play counts.* Hits dominate every list; normalise by popularity.
- *Testing on the plays you trained on.* Hide some plays and test on those.
- *Prefetching on metered data without a cap.* Listeners pay for songs they never hear.
- *Placing songs in tiers once.* Popularity changes; move songs between tiers on a schedule.

## 50.7 The lab: Recommend, prefetch and tier

*Goal.* Recommend 10 songs to 2,000 listeners by popularity and by similarity, scored on hidden plays; start the next song with and without prefetching; price three ways of splitting the catalogue between tiers.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch50_local_music/music_lab.py` in the companion repository. Listeners have one or two favourite genres and mostly play popular songs from them; the last 5 songs each listener played are hidden for testing. Random choices use a fixed seed.

Similarity and recommendation:

```python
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
```

*Steps.*

1. Run `python -m labs.ch50_local_music.music_lab`.
2. Compare the hit rates, check how many listeners the new release reaches, compare the three ways of starting the next song, and the three tier splits.
3. Try fewer listeners and a bigger hot tier: `--listeners 500 --hot-songs 10000`.

*Results to expect.* Table 50.2 gives the results (from the lab, default seeds).

**Table 50.2.** Lab results: recommend, prefetch and tier

| Run | Result |
| --- | --- |
| Part A, most popular | hit rate 46.5% |
| Part A, similar songs | hit rate 78.1% |
| Part A, a new release nobody has played | reaches 0 listeners |
| Part B, no prefetch | average start 1.96 s; 31% of starts over 2 s |
| Part B, prefetch whole songs | average start 0.39 s; 7,258 MB wasted |
| Part B, prefetch first 15 s | average start 0.39 s; 454 MB wasted |
| Part C, every song cold / 2,000 hot / every song hot | 4,800 / 2,398 / 16,000 units a month |
| `--listeners 500 --hot-songs 10000` | hit rates 46.2% and 78.8%; 3,082 units a month |

Similarity beats popularity by about 32 points but cannot see a song without plays; prefetching the first 15 s gives the fast start of whole-song prefetch for a sixteenth of the waste; and a hot tier of 2,000 songs halves the bill.

*When your result differs.* The listening history is generated with a fixed seed, so Table 50.2 must match exactly. If it differs, check `--listeners` and `--hot-songs`; the second run in the table changes both on purpose.

*Limits of the lab.* The plays are made up and the storage cost is in units, not money. There is no real audio, no licensing or royalties, no skipped songs and no listener who changes taste during the run. A right guess always starts at once, because the lab assumes the prefetch finished in time.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can say why the new release reaches nobody.
- [ ] I can explain why both prefetch modes start equally fast.
- [ ] I can say why 10,000 hot songs cost more than 2,000.

## 50.8 Exercises and review questions: Recall the mechanisms, work one similarity, extend the lab

The answers are under Chapter 50 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. How does item-to-item collaborative filtering choose what to recommend, and how do you measure it against a simple baseline with held-out plays?
2. What does prefetching hide, and what does it cost?
3. What makes a hot tier and a cold tier different, and which songs belong in each?

*Apply*

4. Song A has 400 listeners. Song D has 100 listeners, 40 of whom also play A. Song E has 1,600 listeners, 120 of whom also play A. Which is more similar to A by cosine similarity?

*Extend the lab*

5. Explain the cold-start problem, then give the tenth recommendation slot to today's afrobeat release, for listeners whose most-played genre is afrobeat. How many does it reach, and what happens to the hit rate?
6. Let the listener pick something else 10%, 20% and 50% of the time. How much do the two prefetch modes waste?
7. Price 500 to 10,000 hot songs to split the catalogue between storage tiers by cost. Which is cheapest, and what rule predicts it?

*Diagnose*

8. A team prefetches the whole next song while the current one plays and says the start delay is solved at no cost. Find the error.

*Interview question*

9. "Design a music streaming service for local artists whose listeners are mostly on mobile data."

*Write your own*

10. Ask ten or more people which of three things they use: songs, radio shows or dishes on a menu. Compute the cosine similarity of the first with each of the others. Which one would you recommend to someone who likes the first, and why?

## 50.9 Design record: A decision record for the music service

Storage is the only monthly bill the lab prices, so start the record there: 2,398 units with the 2,000 most played songs hot, 4,800 with every song cold and 16,000 with every song hot. Table 50.3 adds the choices for suggestions, new releases and prefetch, in the Appendix A template.

**Table 50.3.** Decision record for the music service

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Recommendations | Item-to-item similarity from plays | Hit rate 78.1% against 46.5% for the most popular songs (from the lab, default seed) | Plays are too few for similarity to beat popularity |
| New releases | One slot by genre for songs with no plays | Without it a new release reaches 0 listeners; giving the tenth slot to afrobeat reaches 419 listeners and lowers the hit rate from 78.1% to 77.6% (from the lab and `solutions/ch50_local_music/extensions.py`) | New songs gather enough plays to be seen by similarity |
| Prefetch | The first 15 s of the likely next song | Average start 0.39 s against 1.96 s with none; waste 454 MB against 7,258 MB for whole songs (from the lab) | Listeners pick something else half the time: waste rises to 1,130 MB and the start to 0.97 s |
| Hot tier | The 2,000 to 2,200 most played songs | 2,398 units a month against 4,800 with every song cold and 16,000 with every song hot; 10,000 hot songs cost 3,082 (from the lab and the answer-key extensions) | Each month, as popularity moves |

Count your own plays for a month before fixing the size of the hot tier. The number of songs worth keeping there depends on how your plays are spread, so work it out again from your own counts.

## 50.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Compute similarity offline each night and serve the lists from a cache ([Chapter 14](ch:14)), not from the plays table. Reserve slots for new releases by genre or artist, and say in the interface that they are new. Prefetch only on Wi-Fi or under a data cap the listener can see and switch off. Serve segments from a delivery network ([Chapter 40](ch:40)) and adapt the bitrate ([Chapter 49](ch:49)). Move songs between tiers on a schedule from their recent plays. Count plays for royalties from the same log, deduplicated by play id, and keep the lyrics and artist names searchable in the local languages.

*Review checklist.*

- Are similarity scores normalised by each song's popularity?
- Is the recommender tested on plays it was not trained on?
- Does a new song have a route to listeners that needs no plays?
- Does prefetch fetch only the start of the next song, under a data cap?
- Are songs moved between tiers as their plays change?
- Are royalties counted once per play?

*Failure stories.* Prefetching whole songs wasted 7,258 MB on the seeded run and started the next song no sooner than prefetching 15 s of it. Recommending the most popular songs to everyone found a hidden play for only 46.5% of listeners (from the lab, default seed).

*Further reading.* Badrul Sarwar, George Karypis, Joseph Konstan and John Riedl, "Item-based Collaborative Filtering Recommendation Algorithms", WWW 2001. Greg Linden, Brent Smith and Jeremy York, "Amazon.com Recommendations: Item-to-Item Collaborative Filtering", IEEE Internet Computing 7(1), 2003.

## 50.11 Summary: Similarity from plays, a route for new songs, a short prefetch and two tiers each fix one cost

- Item-to-item similarity from plays beats popularity, once there are plays.
- New songs need a route in that does not depend on plays.
- Prefetch the start of the likely next song, not all of it.
- Put a song in the hot tier while its reads cost more than its storage, and recheck as tastes change.
