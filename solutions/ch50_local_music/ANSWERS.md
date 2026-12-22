# Chapter 50 answer key: Streaming service for local music

## Lab steps

- **Step 2.** Recommending 10 songs to 2,000 listeners, "most popular" puts at least one of a listener's 5 hidden songs in the list for 46.5% of listeners; item-to-item similarity does so for 78.1%. A new release that nobody has played reaches 0 listeners: similarity is built from plays, so a song without plays is invisible (the cold-start problem). Starting the next song without prefetching takes 1.96 s on average and over 2 s for 31% of starts; prefetching the predicted next song cuts the average to 0.39 s and slow starts to 6% (the starts after a wrong guess). Prefetching whole songs wastes 7,258 MB; prefetching only the first 15 s wastes 454 MB for the same start times. Keeping every song in the cold tier costs 4,800 units a month, every song hot 16,000, and the 2,000 most played hot 2,398, with 67.6% of plays served from the hot tier.
- **Step 3.** With `--listeners 500 --hot-songs 10000`: hit rates 46.2% and 78.8% (fewer listeners, similar result); 10,000 hot songs cost 3,082 units a month, more than 2,000 hot, because the extra 8,000 songs are rarely played.

## Recall

1. Two songs are similar when the same listeners play both; a listener is recommended the songs most similar to what they have played. To measure it, hide each listener's last few plays, recommend from the rest and count the listeners for whom at least one hidden song is in the list (the hit rate); compare with the baseline of recommending the most popular songs to everyone (78.1% against 46.5% in the lab).
2. Fetching the likely next song (or its first seconds) during the current one, so playback can start at once.
3. A hot tier is fast and dear per GB stored; a cold tier is cheap to store but slower, and charges for reads. Popular songs go hot, the long tail cold.

## Apply

4. Song D: 40 / sqrt(400 x 100) = 40 / 200 = 0.20. Song E: 120 / sqrt(400 x 1,600) = 120 / 800 = 0.15. D is more similar to A, although E shares three times as many listeners with A: E is played by so many that sharing it says less about taste.

## Extend the lab

5. The cold-start problem: similarity comes from plays, so a song with none is never recommended; the way around it is a reserved slot for new releases. Measured with `python -m solutions.ch50_local_music.extensions`: giving the tenth slot to today's afrobeat release, for listeners whose most-played genre is afrobeat, reaches 419 listeners and lowers the hit rate only from 78.1% to 77.6%. Once those listeners play it, similarity takes over.
6. Measured: if the listener picks something else 10%, 20% or 50% of the time, prefetching whole songs wastes 3,621, 7,258 and 18,086 MB, and prefetching the first 15 s wastes 226, 454 and 1,130 MB; average start is 0.19, 0.39 and 0.97 s either way. Prefetch only the start: the rest streams while it plays.
7. Measured: 500, 1,000, 2,000, 2,200, 3,000, 5,000 and 10,000 hot songs cost 2,629, 2,475, 2,398, 2,397, 2,416, 2,551 and 3,082 units. The cheapest is about 2,200: a song belongs in the hot tier while its monthly cold reads cost more than its extra storage, which holds up to rank 2,176. Recompute monthly, since popularity changes.

## Diagnose

8. Prefetching is a guess, and every wrong guess is data the listener paid for. In the lab, whole-song prefetch wastes 7,258 MB against 454 MB for the first 15 s, for the same start times (Step 2). Prefetch only the start and let the rest stream while it plays (Extend 6).

## Interview question

9. Songs are stored once per bitrate in object storage, the popular ones also in a hot tier, and served through a CDN (Chapter 40). The app streams in segments, adapts bitrate (Chapter 49), prefetches the start of the next song and lets listeners download for offline play on Wi-Fi. Plays are logged as events (batched on poor networks) and feed a nightly job that computes item-to-item similarity; new releases get a slot by genre and artist until they have plays. Royalties are counted from the same play log, deduplicated by play id. Search uses an index of titles, artists and lyrics in several local languages.

## Write your own

10. A good answer contains: (a) the number of users of each item and the number shared by each pair; (b) two cosines, shared ÷ √(users of one × users of the other); (c) a recommendation that follows the higher cosine, with a remark on any item nearly everyone uses.

Sample: of 12 classmates, 4 listen to show A, 4 to show B and 11 to show C. A and B share 3 listeners: 3 ÷ √(4 × 4) = 0.75. A and C share 4: 4 ÷ √(4 × 11) ≈ 0.60. Recommend B to someone who likes A, although C shares more listeners with it.

The common mistake is to recommend the item with the most shared users. An item that everyone uses shares many users with every other item.
