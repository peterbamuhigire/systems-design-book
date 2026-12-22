# Chapter 53 answer key: Question-and-answer forum for farmers

## Lab steps

- **Step 2.** An answer with 1 helpful vote out of 1 has a ratio of 1.00 and beats one with 95 of 100 (0.95); the Wilson lower bounds are 0.21 and 0.89, so the well-tested answer wins. Over 1,000 questions of 8 answers each, the truly best answer is ranked first for 35.1% of questions by net votes, 37.9% by ratio and 44.3% by Wilson lower bound; the top answers' average true helpfulness is 0.795, 0.777 and 0.818. On the front page after 48 hours, ranking by total votes leaves a top 10 with median age 25.3 hours; the gravity formula gives 4.6 hours. Reading a 200-comment thread by parent id takes 201 queries; a materialised path with ids padded to 6 digits takes 1 query and puts every comment in place; unpadded ids put 199 of 200 out of place, because "10" sorts before "2".
- **Step 3.** With `--questions 300 --path-width 2`: Wilson still ranks best (45.3% against 36.0% and 39.7%), and padding to 2 digits is too narrow for ids up to 200, leaving 152 comments out of place.

## Recall

1. The lower end of a confidence interval for the share of helpful votes: few votes give a wide interval and a low bound, so an answer must earn confidence, not one lucky vote.
2. Divide votes by a power of age (gravity), so a question has to keep earning votes to stay on top and new ones get a chance.
3. A materialised path stores each comment's chain of ancestors as text; sorting by it gives display order in one query, provided each id is padded to a fixed width.

## Apply

4. With p = 0.8, n = 10 and z = 1.96: the top is 0.8 + 3.8416/20 − 1.96 × √(0.016 + 0.0096) = 0.8 + 0.1921 − 0.3136 = 0.6785 and the bottom is 1 + 3.8416/10 = 1.3842, so the bound is 0.49. The answer with 95 of 100 scores 0.89, so it ranks above the 8 of 10 answer: ten votes leave a wide interval.

## Extend the lab

5. Measured with `python -m solutions.ch53_farmers_forum.extensions`: a Bayesian average with a prior of 2 helpful and 2 unhelpful votes puts the best answer first for 47.4% of questions (helpfulness 0.826), slightly better than Wilson's 44.3% (0.818) here. Costs: Wilson needs a z-value and a square root per answer and gives unvoted answers 0, so they are never seen; the Bayesian average is cheaper and gives new answers a chance, but its prior must be chosen and can be wrong. 508 of 8,000 answers have no votes at all; Wilson ranks those at 0, the prior at 0.5, which gives new answers some exposure.
6. Measured: gravity 1.2, 1.8 and 2.5 give a top 10 with median age 5.8, 4.6 and 2.9 hours. Higher gravity favours fresh questions; for farmers, whose questions follow the season, a slower fall may suit better.
7. Measured: the deepest comment is 8 levels down and its padded path is 55 characters; moving the comment with the largest subtree rewrites 53 rows. Paths make reads cheap and moves expensive; most forums never move comments, so this is a good trade.

## Diagnose

8. A ratio ignores how little evidence a few votes give: 1 of 1 may be luck. The Wilson lower bound scores the two at 0.21 and 0.89, so the well-tested answer wins (Lab step 2). Rank by a lower bound, or a Bayesian average with a prior (Extend 5), not the raw ratio.

## Interview question

9. Questions, answers and comments are rows keyed by time-ordered ids; comments carry a materialised path. Votes are recorded once per user per item (a unique key) and counted with sharded or batched counters (Chapter 51); answer order uses the Wilson bound or a prior, recomputed when votes change. The front page ranks by a gravity formula per crop and region, cached for a minute (Chapter 42). Search uses an inverted index over questions in several languages (Chapter 54), and questions can arrive by SMS or voice for farmers without smartphones; extension officers' answers get a badge. Moderation queues handle spam and harmful advice.

## Write your own

10. A good answer contains: (a) the good votes and all votes for both items; (b) both shares and both Wilson bounds, with z = 1.96; (c) the two orders and the reason if they differ.

Sample: 3 of 3 neighbours recommend mechanic A, and 18 of 20 recommend mechanic B. By share, A leads with 1.00 against 0.90. The Wilson bounds are 0.44 for A and 0.70 for B, so B leads. Three votes cannot rule out that A pleases fewer than half of the customers.

The common mistake is to read the bound as the item's true share. It is a cautious lower figure, and A may turn out better than B once more people have voted.
