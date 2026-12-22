---
title: "A publishing platform for community journalists"
description: "Keep every revision, publish safely and suggest related stories. Store differences, escape first, weigh rare words and cap applause, then test it in a lab."
chapter: 59
part: 6
needs: [40, 51, 54]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-22
---

*Needs: [Chapter 40](ch:40) (caching and stale copies), [Chapter 51](ch:51) (user uploads) and [Chapter 54](ch:54) (a ranking built from many small counts). You will meet: revision keyframe, escape-first rendering, TF-IDF, capped applause. Time: about 1.5 hours to read, 1 hour for the lab.*

![On a freshly mended road a community reporter writes in an orange notebook while a road worker, one hand on a shovel, points at the smooth new surface. Beyond them a minibus comes along the road past houses and trees.](../images/ch59-opening.svg)

**Opening picture.** One worker, one mended road, one page of notes. The story will change many times before it is published, and each version matters.

## 59.1 The problem: Keep every revision, publish safely and suggest related stories

A platform helps community reporters (teachers, health workers, youth groups) publish local news: a road finally repaired, a clinic's new opening hours, a school's exam results. Writers draft in the browser and edit their stories many times; editors compare versions before publishing; readers clap for stories they value and get suggestions for related ones.

The platform must keep every revision without storing the whole story each time, must turn writers' text into web pages without letting anyone plant code in readers' browsers, must suggest stories that are actually related, and must stop one enthusiastic reader from deciding what is popular. The question: how does the platform store history cheaply, show writers' text safely and suggest stories that are truly related?

## 59.2 Learning goals: Store differences, escape first, weigh rare words and cap applause

By the end of this chapter you will be able to:

- store revisions as differences with periodic full copies;
- render user-written text safely by escaping first and allowing a short list of markup;
- explain why filtering out bad HTML is weaker than escaping everything;
- find related stories with TF-IDF and cosine similarity;
- cap reactions so one reader cannot dominate a ranking.

## 59.3 Core ideas: Differences between keyframes, escaped text, rare-word weights and capped applause

**Revision keyframe.** A full copy of a story kept every few revisions, so that rebuilding any revision applies only the differences since the nearest earlier keyframe. Most edits change a paragraph or two, so a revision stored as the operations that turn the previous one into it (keep these paragraphs, insert those) is small. Without keyframes, rebuilding a late revision would mean applying many of them.

This is drawn in Figure 59.1.

![A bar for each of revisions 0 to 20 gives the bytes stored for it, on a scale that starts at zero. Revisions 0, 10 and 20 are full copies of about 17,000 to 19,200 bytes; every other revision is only the differences from the one before, 47 to 930 bytes, a sliver beside a full copy. Below, revision 15 is rebuilt: start from the full copy of revision 10 and apply five differences, 11 to 15. Two bars compare all 50 revisions: 923,980 bytes as full copies and 119,343 with a full copy every 10.](../images/ch59-figure-59-1.svg)

**Figure 59.1.** A full copy every 10 revisions, with only the differences between, saves most of the space. Rebuilding revision 15 needs one copy and five differences. Source: section 59.3 and the lab in section 59.7.

**Escape-first rendering.** Turning every <, >, & and quote in a writer's text into characters the browser shows instead of runs, before the renderer adds any markup of its own. A writer's text is untrusted. If the renderer passes HTML through, a story can carry a script that runs in every reader's browser (stored cross-site scripting). Filtering out bad HTML is weaker than escaping everything, because one trick the filter misses gets through. Once escaped, any HTML in the text shows as text; the renderer then adds only its own tags, and only http and https links.

**TF-IDF.** A word's weight in a story is how often it appears there times the logarithm of how rare it is across all stories (its inverse document frequency). Words in every story weigh nothing; words specific to a topic weigh a lot. Two stories are related when the cosine of their weight vectors is high.

**Capped applause.** A limit on how much one reader's claps count towards a story's ranking, or a count of readers who clapped instead of claps. Letting a reader clap many times expresses enthusiasm; the cap keeps one person from deciding the ranking.

*Takeaway.* Store a full copy every few revisions and differences between, escape writers' text before rendering, weigh words by rarity, and cap each reader's claps.

## 59.4 Worked example: A word in nearly every story weighs nothing, a topic word weighs a lot

The inverse document frequency of three words in the lab's 2,000 stories (idf = ln(2,000 / stories containing the word)) is in Table 59.1.

**Table 59.1.** Rare words carry the weight in TF-IDF

| Word | Stories containing it | idf |
| --- | --- | --- |
| the | 1,993 | 0.00 |
| council | 1,273 | 0.45 |
| water7 (a water-topic word) | 127 | 2.76 |

A story that says "the" ten times and "water7" once still gets almost all its weight from "water7": counting shared words would match it with every story that says "the".

*Steps to check the table.*

1. For "the", 2,000 ÷ 1,993 ≈ 1.004, and ln 1.004 ≈ 0.00.
2. For "council", 2,000 ÷ 1,273 ≈ 1.571, and ln 1.571 ≈ 0.45.
3. For water7, 2,000 ÷ 127 ≈ 15.75, and ln 15.75 ≈ 2.76, so one water7 outweighs six "council"s.

*Try it with.* A word appears in 20 of the 2,000 stories. Work out its idf and say whether it weighs more or less than water7.

## 59.5 Trade-offs in practice: Keyframe interval, markup language, TF-IDF or embeddings, claps or readers

- *Keyframe interval.* More full copies cost storage; fewer make old revisions slower to rebuild.
- *Markup language.* A small markup (bold, links, headings) is easy to render safely; accepting HTML means writing or trusting a sanitiser.
- *TF-IDF or embeddings.* TF-IDF is cheap and explainable; learned embeddings also match synonyms and other languages. Choose TF-IDF when stories share their words and you must explain why one is suggested; choose embeddings when stories use several languages or many synonyms and you can run a model.
- *Claps or readers.* Claps show depth of feeling; readers resist manipulation. Count readers, or cap claps for each reader, when one reader could sway the ranking; choose raw claps when you trust the audience and want to show strength of feeling.

## 59.6 Common mistakes: Four ways a publishing platform lets in code, bloats history or crowns the wrong story

- *Removing "\<script>" and calling it safe.* Event attributes, javascript: and data: links remain.
- *Escaping after adding markup.* Your own tags are escaped too, or the writer's are not.
- *Comparing stories by shared words.* Common words decide the match.
- *Uncapped claps.* One account can lift any story to the top.

## 59.7 The lab: Store revisions, render attacks safely and find related stories

*Goal.* Store 50 revisions of a story in full and as differences; render six pieces of writer text, five of them attacks, naively and safely; find related stories for 200 of 2,000 stories by shared words and by TF-IDF.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch59_community_news/news_lab.py` in the companion repository. Differences come from `difflib`; the danger check parses each page with `html.parser`, as a browser would, so escaped text does not count. Stories are short and 60% everyday words. Random choices use a fixed seed.

The safe renderer:

```python
def render_safe(text):
    """Escape every HTML character first, then add only our own tags; links
    only to http and https addresses."""
    text = html.escape(text, quote=True)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)

    def link(m):
        label, url = m.group(1), m.group(2)
        if not re.match(r"https?://", url):
            return label
        return f'<a href="{url}" rel="nofollow noopener">{label}</a>'
    return re.sub(r"\[(.+?)\]\((.+?)\)", link, text)
```

*Steps.*

1. Run `python -m labs.ch59_community_news.news_lab`.
2. Compare the storage of the two ways of keeping revisions; count dangerous pages from each renderer; compare the two ways of finding related stories.
3. Use fewer full copies and fewer queries: `--keyframe-every 25 --queries 50`.

*Results to expect.* Table 59.2 gives the results (from the lab, default seed).

**Table 59.2.** Lab results: revisions, safe pages and related stories

| Run | Result |
| --- | --- |
| Part A, full copy of every revision | 923,980 bytes |
| Part A, differences with a full copy every 10 | 119,343 bytes; 9 differences to rebuild the latest |
| Part B, naive renderer | 5 of 6 pages carry markup the browser would run |
| Part B, safe renderer | 0 of 6; bold and the real link still rendered |
| Part C, shared words | 52.7% of the top 5 on the same topic |
| Part C, TF-IDF cosine | 82.0% |
| `--keyframe-every 25 --queries 50` | 65,035 bytes, 24 differences; 43.6% and 78.0% on topic |

Differences store the history in an eighth of the space; escaping first stops all five attacks while keeping legitimate formatting; and TF-IDF finds related stories far more reliably than counting shared words.

*When your result differs.* The revisions, texts and stories use a fixed seed, so Table 59.2 must match exactly. If it differs, check that you left `--keyframe-every` and `--queries` at their defaults; only the last row changes them.

*Limits of the lab.* The stories are made-up text, 60% everyday words, with one topic each, and the attacks are five fixed texts. The lab has no real writers, no images or links to check, no other languages and no reader trying to game the claps.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can say which of the six texts the naive renderer let through, and why.
- [ ] I can explain why "the" contributes almost nothing in TF-IDF.
- [ ] I can say what the keyframe interval trades.

## 59.8 Exercises and review questions: Recall the three ideas, size a word's weight, extend the lab

The answers are under Chapter 59 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. How are revisions stored as differences, and why keep occasional full copies?
2. Why must a renderer escape writers' text before adding its own markup, and why is filtering out bad HTML weaker than escaping everything?
3. What do the term frequency (TF) and the inverse document frequency (IDF) in TF-IDF each measure?

*Apply*

4. A word appears in 40 of the 2,000 stories. What is its idf (idf = ln(2,000 / stories containing the word)), and how many times heavier is one mention of it than one mention of "council" (idf 0.45 in Table 59.1)?

*Extend the lab*

5. Store a full copy every 1, 5, 10, 25 and 50 revisions. How do storage and rebuild cost move?
6. Try three attacks aimed at the safe renderer's own markup: a link that tries to close its quote, a data: link and an svg inside bold text.
7. A superfan claps 5,000 times for the least-read story. Where does it rank by total claps, by claps capped at 50 per reader, and by readers who clapped?

*Diagnose*

8. A team removes the text `<script` from writer text and calls the page safe. A writer posts an image with an onerror attribute. Find the error.

*Interview question*

9. "Design a publishing platform for community journalists with revision history, safe rich text, related stories and reader applause."

*Write your own*

10. Collect ten short notices or messages from your school, clinic or trade. Choose three words, count the notices that contain each, and compute idf = ln(10 / count). Then name two notices that belong together and the word that shows it.

## 59.9 Design record: A decision record for the publishing platform

The artefact here is a decision record (template in Appendix A). Table 59.3 fills one from the lab results and the answer-key extensions.

**Table 59.3.** Decision record for the publishing platform

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Revisions | Differences between revisions, with a full copy every 10 | 119,343 bytes against 923,980 for full copies, and 9 differences to rebuild the latest revision (from the lab) | Rebuilding is slow, or storage is cheap enough to copy every revision |
| Rendering | Escape first, then add only the platform's own tags and http or https links | 5 of 6 test pages carry markup the browser would run with the naive renderer, and 0 of 6 with the safe one (from the lab) | Writers need markup the short list lacks |
| Related stories | TF-IDF weights compared by cosine | 82.0% of the top 5 on topic, against 52.7% for shared words (from the lab) | Stories come in several languages, or synonyms matter |
| Reactions | Cap claps per reader, or count readers | One superfan's 5,000 claps lift the least-read story to number 3 of 50 by total claps, number 30 capped at 50 and number 33 by readers (from the answer-key extensions) | One person can open many accounts |

Now do the same for your own system.

## 59.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Send a content security policy with every page as a second line of defence behind escaping, and sanitise on output rather than only on input. Keep the full text of the published revision, so readers do not wait for a rebuild, and keep differences for the drafts. Run images through the upload pipeline ([Chapter 51](ch:51)). Recompute related stories on a schedule rather than on every request, and keep the weights beside the story so a new story does not force a rebuild of the rest. Rank by readers who reacted, and keep the raw claps for the writer's own page. Cache published pages ([Chapter 40](ch:40)) and clear a story's page when it is edited.

*Review checklist.*

- Is every piece of writer text escaped before the renderer adds markup?
- Are links limited to http and https?
- Is there a content security policy as a second line of defence?
- Can any revision be rebuilt in a bounded number of steps?
- Does one reader's reactions count only up to a cap?
- Is the related-stories job run on a schedule, not on every request?

*Failure stories.* The lab's own naive renderer let 5 of 6 test pages carry markup the browser would run, and the lab's safe renderer stopped all five attacks while keeping bold text and the real link (from the lab, default seed). Source: the lab, not an outside incident.

*Further reading.* OWASP, "Cross Site Scripting Prevention Cheat Sheet", cheatsheetseries.owasp.org. Gerard Salton and Christopher Buckley, "Term-weighting Approaches in Automatic Text Retrieval", Information Processing & Management 24(5), 1988. Chapter 40 covers caching and Chapter 51 uploads.

## 59.11 Summary: Differences, escaped text, rare-word weights and capped claps keep the platform small, safe and fair

- Keep revisions as differences with a full copy every few.
- Escape everything the writer typed, then add only your own markup and safe links.
- Weight words by rarity before comparing stories.
- Cap reactions per reader.

Further reading: OWASP, "Cross Site Scripting Prevention Cheat Sheet", cheatsheetseries.owasp.org (output encoding and safe sinks). Gerard Salton and Christopher Buckley, "Term-weighting Approaches in Automatic Text Retrieval", Information Processing & Management 24(5), 1988.
