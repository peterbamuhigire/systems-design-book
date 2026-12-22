---
title: "A question-and-answer forum for farmers"
description: "Rank answers by merit, not luck, with a confidence bound and a decay with age, then store a long thread as paths and test it all in a lab."
chapter: 53
part: 6
needs: [22, 42]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-22
---

*Needs: [Chapter 22](ch:22) (an index turns a search into a lookup) and [Chapter 42](ch:42) (a cached answer can be a little old). You will meet: Wilson lower bound, gravity formula, materialised path. Time: about 1.5 hours to read, 1 hour for the lab.*

![Three farmers stand round a tall maize plant in a field. An extension officer with a notebook points at one of its lowest leaves, which has turned deep yellow while the upper leaves are green.](../images/ch53-opening.svg)

**Opening picture.** Everyone has an answer for the yellow leaf. A good forum puts the best-tested answer first, not the one that was lucky with one vote.

## 53.1 The problem: Rank answers and questions so that merit, not luck, comes first, and read a long thread cheaply

A forum lets farmers ask questions (why are the maize leaves yellow, which bean seed suits a short rainy season, where to sell tomatoes this week) and get answers from other farmers and from agricultural extension officers. Readers vote answers helpful or not, and comment under answers.

Three ranking and storage problems decide whether the forum is useful: which answer to show first when some have hundreds of votes and some only one; which questions to put on the front page so that it is not frozen with last month's favourites; and how to read a long comment thread without hundreds of database queries. The question: how do we rank an answer with one vote against one with a hundred, keep the front page fresh and read a thread in one query?

## 53.2 Learning goals: Rank by confidence, decay with age and store a comment tree as paths

By the end of this chapter you will be able to:

- explain why net votes and the plain helpful share both rank answers badly;
- rank by the Wilson lower bound or a Bayesian average;
- rank a front page with a time-decay (gravity) formula;
- store comment trees as materialised paths and read them in one query;
- compare the Wilson bound with a Bayesian average and say what each costs.

## 53.3 Core ideas: A lower bound on the helpful share, a gravity formula and a padded path

*Ranking answers.* Net votes (helpful minus not) favours answers that happen to be seen most. The helpful share (helpful divided by all votes) puts an answer with one helpful vote above one with 95 of 100.

**Wilson lower bound.** The lower end of a confidence interval for the share of helpful votes: it asks how low the true share could plausibly be, given the votes so far. Few votes give a wide interval and a low bound, so an answer must earn its place.

*Ranking the front page.* Total votes keep old questions on top forever.

**Gravity formula.** A score that divides a question's votes by a power of its age, so a question must keep earning votes to stay on top.

*Comment trees.* Storing only each comment's parent means one query per level, or per comment, to rebuild a thread.

**Materialised path.** Each comment stores its chain of ancestors as text; sorting by it returns the thread in display order with one query, provided every id is padded to the same width.

This is drawn in Figure 53.1.

![Left, five comments as the reader should see them: A, B replying to A, C replying to B, D replying to A and then E. Their ids are 1, 2, 3, 10 and 11. Middle, the same comments sorted by padded path, from 001, 001/002, 001/002/003 and 001/010 to 011: the order matches the page. Right, sorted by unpadded path, 1, 1/10, 1/2, 1/2/3 and 11: comment D, whose path is 1/10, jumps above B, because text is compared one character at a time.](../images/ch53-figure-53-1.svg)

**Figure 53.1.** Padded paths sort comments into the order of the page. Without padding, comment D jumps above B because text is compared one character at a time. Source: section 53.3.

*Takeaway.* Rank by a lower bound on the helpful share, decay votes with age, and pad every path id so one sorted query returns the thread.

## 53.4 Worked example: One helpful vote in one scores 0.21 and 95 in 100 scores 0.89, so the better-tested answer ranks first

The Wilson lower bound, with z = 1.96 for 95% confidence, is:

(p + z²/2n − z √(p(1 − p)/n + z²/4n²)) / (1 + z²/n)

Table 53.1 applies it to two answers.

**Table 53.1.** Ranking answers by the Wilson lower bound

| Answer | Votes | Helpful share p | Wilson lower bound |
| --- | --- | --- | --- |
| A | 1 of 1 | 1.00 | (1 + 1.92 − 1.96 × 0.98) / 4.84 = 0.21 |
| B | 95 of 100 | 0.95 | (0.95 + 0.019 − 1.96 × 0.0239) / 1.038 = 0.89 |

One helpful vote says little: the true share could be as low as 21%. B's hundred votes pin it near 89% or more, so B ranks first.

*Steps to check the table.*

1. For A, p = 1 and n = 1: z²/2n = 1.92, and the root term is 1.96 × 0.98 = 1.92, so the top is 1 + 1.92 − 1.92 = 1.00.
2. The bottom is 1 + z²/n = 1 + 3.84 = 4.84, so the bound is 1 ÷ 4.84 ≈ 0.21.
3. For B, p = 0.95 and n = 100, the same steps give 0.89 (Table 53.1).

*Try it with.* Answer C has 3 helpful votes out of 3. When p = 1 the top is always 1.00, so what is its Wilson lower bound, and does it rank above or below B?

## 53.5 Trade-offs in practice: Caution or exposure, gravity, paths or parents and exact or cached ranks

- *Caution or exposure.* Wilson buries new answers with no votes; a Bayesian average, which starts every answer at 2 helpful votes and 2 not (its prior), gives them a middle place. Choose a prior when new answers must be seen; choose the plain Wilson bound when the forum is busy enough that every answer soon collects votes.
- *Gravity.* Strong gravity keeps the page fresh; weak gravity keeps good questions longer. Questions about planting matter for weeks. Choose strong gravity when topics go stale in days; choose weak gravity for seasonal advice that stays useful for weeks.
- *Paths or parents.* Paths make reading a thread cheap and moving a comment expensive; parent ids make moves cheap and reads expensive.
- *Exact or cached ranks.* Recomputing on every vote is exact; recomputing every minute is cheaper and rarely noticed.

## 53.6 Common mistakes: Four ways a forum ranks the wrong answer or reads a thread slowly

- *Sorting by average rating.* One lucky vote beats a hundred good ones.
- *Ranking the front page by total votes.* Last month's questions never leave.
- *Querying for each comment's replies.* A thread of 200 comments takes 201 queries.
- *Unpadded paths.* "10" sorts before "2".

## 53.7 The lab: Rank answers and questions, read a thread

*Goal.* Rank 8 answers on each of 1,000 questions by net votes, helpful share and Wilson bound and check how often the truly best answer comes first; rank the front page by total votes and by gravity; read a 200-comment thread by parent id and by materialised path.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch53_farmers_forum/forum_lab.py` in the companion repository. Each answer has a true helpfulness; how many votes it gets depends on when it was posted, not on how good it is. Random choices use a fixed seed.

The ranking scores:

```python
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
```

*Steps.*

1. Run `python -m labs.ch53_farmers_forum.forum_lab`.
2. Compare how often each answer ranking puts the best answer first; compare the age of the front page; compare queries and order for the thread.
3. Use fewer questions and paths too narrow for the ids: `--questions 300 --path-width 2`.

*Results to expect.* Table 53.2 gives the results (from the lab, default seeds).

**Table 53.2.** Lab results: rank answers and questions, read a thread

| Run | Result |
| --- | --- |
| Part A, 1 of 1 against 95 of 100 | ratio 1.00 vs 0.95; Wilson 0.21 vs 0.89 |
| Part A, best answer first | net 35.1%; ratio 37.9%; Wilson 44.3% |
| Part A, top answers' true helpfulness | net 0.795; ratio 0.777; Wilson 0.818 |
| Part B, median age of the top 10 | by votes 25.3 hours; by gravity 4.6 hours |
| Part C, parent id only | 201 queries |
| Part C, path padded to 6 digits | 1 query; 0 comments out of place |
| Part C, path unpadded | 1 query; 199 comments out of place |
| `--questions 300 --path-width 2` | Wilson 45.3%; padded to 2 digits: 152 out of place |

Wilson puts the best answer first more often than either naive score; gravity keeps the front page about five times fresher; and a padded path reads the whole thread in one query.

*When your result differs.* The votes, ages and thread use fixed seeds, so Table 53.2 must match exactly. If it differs, check that you left `--questions` and `--path-width` at their defaults; the last row comes from the run in step 3.

*Limits of the lab.* The votes, true helpfulness and thread are made up, and queries are counted, not timed. The lab has no real database, no vote fraud, no edited or deleted answers and no moving of a comment to a new parent.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can compute a Wilson bound for 1 of 1 by hand.
- [ ] I can explain why ratio puts the best answer first more often than net, yet its top answers are less helpful on average.
- [ ] I can say how wide the padding must be for a thread.

## 53.8 Exercises and review questions: Recall the mechanisms, compute a bound, extend the lab

The answers are under Chapter 53 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What does the Wilson lower bound measure, and why does it help with few votes?
2. How does a gravity formula keep the front page fresh?
3. What is a materialised path, and what must be true of its ids?

*Apply*

4. An answer has 8 helpful votes out of 10. Using the method of Table 53.1, find its Wilson lower bound and say whether it ranks above the answer with 95 of 100.

*Extend the lab*

5. Rank answers by a Bayesian average with a prior of 2 helpful and 2 unhelpful votes. How does it compare with Wilson, and what happens to answers with no votes?
6. Try gravity 1.2, 1.8 and 2.5. How old is the front page?
7. How deep is the deepest comment, how long is its path, and how many rows change if the largest subtree is moved?

*Diagnose*

8. A forum ranks answers by the share of helpful votes, and an answer with 1 helpful vote out of 1 sits above one with 95 out of 100. The team says the ratio is the honest measure. Find the error.

*Interview question*

9. "Design a question-and-answer forum for farmers, with voting, ranked answers and threaded comments."

*Write your own*

10. Find two things near you that people have judged good or bad, one by a few people and one by many: a mechanic, a seed variety, a teacher. Work out the helpful share and the Wilson lower bound for each. Which ranks first by each method?

## 53.9 Design record: A decision record for the forum

The artefact here is a decision record (template in Appendix A). Table 53.3 fills one from the lab results and the answer-key extensions.

**Table 53.3.** Decision record for the forum

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Answer ranking | Bayesian average with a prior of 2 helpful and 2 unhelpful votes | Best answer first for 47.4% of questions, against 44.3% for the Wilson bound, 37.9% for the helpful share and 35.1% for net votes; the prior also gives the 508 of 8,000 answers with no votes a middle place (from the lab and `solutions/ch53_farmers_forum/extensions.py`) | Votes can be bought or coordinated, which needs a spam check before any score |
| Front page | Gravity formula with gravity 1.8, cached for a minute | Median age of the top 10 is 4.6 hours, against 25.3 hours by total votes; gravity 1.2 gives 5.8 hours and 2.5 gives 2.9 (from the lab and the answer-key extensions) | Questions follow the season, so test a slower fall in planting weeks |
| Comment thread | Materialised path, each id padded to 6 digits | One query and no comment out of place, against 201 queries by parent id; unpadded ids put 199 of 200 out of place; moving the largest subtree rewrites 53 rows (from the lab and the answer-key extensions) | Moving comments becomes common, or a thread outgrows 6 digits |
| Recomputing ranks | Recompute when votes change, show a cached order for a minute | A minute's delay is rarely noticed and saves a sort on every vote | A vote must show at once for the voter |

Now do the same for your own system.

## 53.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Record each vote once per user and answer under a unique key, and count with sharded or batched counters ([Chapter 51](ch:51)). Keep the path in an indexed text column and pad ids to a width that leaves room to grow. Rank per crop and region, so a maize question in one district does not compete with a coffee question in another, and cache each front page for a minute ([Chapter 42](ch:42)). Votes attract abuse: limit votes per person per hour, discount new accounts and queue suspicious bursts for review. Show a badge on extension officers' answers, and give farmers without smartphones a way to ask by short message service (SMS) or voice.

*Review checklist.*

- Is the score cautious about answers with few votes, by a bound or a prior?
- Does the front page lose votes with age?
- Are comment paths padded to a width that outlasts the largest thread?
- Is each user's vote recorded once under a unique key?
- Are ranks cached for a short time, not recomputed on every request?
- Can a moderator hide spam and harmful advice?

*Failure stories.* The lab's own naive ranking used the helpful share and put the best answer first for only 37.9% of questions (from the lab, default seed). By that measure, an answer with one lucky vote can beat one with many votes, most of them helpful. Source: the lab, not an outside incident.

*Further reading.* Edwin B. Wilson, "Probable Inference, the Law of Succession, and Statistical Inference", Journal of the American Statistical Association 22(158), 1927 (the interval). Evan Miller, "How Not To Sort By Average Rating", evanmiller.org, 2009 (why the lower bound ranks better).

## 53.11 Summary: A confidence bound, an age penalty and a padded path each remove one ranking or reading failure

- Rank by how confident you can be, not by the raw share: Wilson bound or a prior.
- Let age pull questions down so the front page moves.
- Store comment paths, padded, and read a thread with one sorted query.

Further reading: Edwin B. Wilson, "Probable Inference, the Law of Succession, and Statistical Inference", Journal of the American Statistical Association 22(158), 1927. Evan Miller, "How Not To Sort By Average Rating", evanmiller.org, 2009.
