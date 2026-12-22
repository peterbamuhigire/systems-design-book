# Chapter 59 answer key: Publishing platform for community journalists

## Lab steps

- **Step 2.** Storing a full copy of each of 50 revisions of a 40-paragraph story takes 923,980 bytes; storing each revision as the difference from the one before, with a full copy every 10 revisions, takes 119,343 bytes, and rebuilding the latest revision applies 9 differences to the last full copy. Of six pieces of writer text, five of them attacks, the naive renderer (which passes HTML through) produces 5 pages with markup a browser would run; the safe renderer, which escapes every HTML character before adding its own few tags and allows links only to http and https, produces none, and still turns `**bold**` and a real link into markup. Finding the 5 most related stories for 200 of 2,000 short stories, counting shared words puts 52.7% on the same topic; TF-IDF cosine similarity, 82.0%.
- **Step 3.** With `--keyframe-every 25 --queries 50`: storage falls to 65,035 bytes, but rebuilding the latest revision applies 24 differences; for 50 stories, shared words find 43.6% on topic and TF-IDF 78.0%.

## Recall

1. Each revision is stored as the operations that turn the previous revision into it; a full copy every few revisions limits how many must be applied to rebuild one.
2. Escaping turns every <, >, & and quote in the writer's text into characters the browser shows instead of running; the platform then adds only its own tags, and only safe link addresses. Filtering out bad HTML is weaker because it must list every dangerous form (new tags, attributes, odd encodings) and one missed form is a hole; escaping everything has no list to get wrong.
3. A word's weight is how often it appears in this story times the log of how rare it is across all stories; stories are compared by the cosine of their weight vectors, so common words count for little.

## Apply

4. idf = ln(2,000 / 40) = ln(50) = 3.91. One mention is worth 3.91 / 0.45, about 8.7 times one mention of "council", so a topic word steers the match far more than a common one.

## Extend the lab

5. Measured with `python -m solutions.ch59_community_news.extensions`: a full copy every 1, 5, 10, 25 and 50 revisions takes 923,980, 207,875, 119,343, 65,035 and 47,242 bytes, and rebuilding the latest revision applies 0, 4, 9, 24 and 49 differences. Every 10 is a reasonable middle.
6. Measured: a link whose address tries to close the quote and add an onmouseover attribute, a data: link carrying a script, and an svg with onload inside bold text are all dangerous through the naive renderer and all harmless through the safe one: escaping first means the writer's text can never become markup.
7. Measured: one superfan clapping 5,000 times lifts the least-read story to number 3 of 50 by total claps; capping claps at 50 per reader puts it at 30; counting readers who clapped, at 33. Cap claps per reader, or rank by readers.

## Diagnose

8. Filtering needs a list of every dangerous form, and one missed form, such as an event attribute on an allowed tag, is a hole (Recall 2, Extend 6). Escape every HTML character first, then add only the platform's own tags and http or https links; there is no list to get wrong.

## Interview question

9. Writers edit in the browser; drafts autosave as differences with periodic full copies, so every revision can be restored and compared. Publishing renders a restricted markup on the server, escaping first and allowing a short list of tags and http(s) links, with a content security policy as a second line of defence; images go through the upload pipeline (Chapter 51). Published stories are served as cached pages through a CDN (Chapter 40). Related stories come from a nightly TF-IDF (or embedding) job; claps are capped per reader and counted with batched counters; editors review stories from new writers before they publish.

## Write your own

10. A good answer contains: (a) ten notices and three counts of notices, not of uses; (b) three idf values; (c) a pair of notices joined by a word with a high idf, and a remark on a word that shows nothing.

Sample: of ten clinic notices, all 10 contain "the", 5 contain "patients" and 2 contain "vaccine". The idf values are ln(10 ÷ 10) = 0, ln(10 ÷ 5) ≈ 0.69 and ln(10 ÷ 2) ≈ 1.61. The two vaccine notices belong together; sharing "the" says nothing.

The common mistake is to count how many times a word is used. The idf needs the number of notices that contain it, however often each one repeats it.
