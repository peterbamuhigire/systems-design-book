# Part 9: Further designs: systems today's builders are asked for

Parts 1 to 8 teach the building blocks, the worked designs and the habits of professional practice. This part covers three kinds of system that builders are asked for today and that the earlier parts touch only at the edges: a business flow that takes many steps and may stop half way, search that finds what a person meant, and a product that calls a language model.

Each chapter follows the same shape as the rest of the book and ends in a lab you run on your own machine and a design record you fill in for your own system. The labs use only the Python standard library and no network, and the chapter on language models runs without calling any model. The chapters can be read in any order, but each names what it needs from earlier chapters.

## Chapter 88: Long-running workflows and sagas

*Needs: Chapter 6 (an idempotency key makes a retry safe), Chapter 11 (a retry needs a limit) and Chapter 27 (a saga is a business action in local steps with an undo for each). You will meet: long-running workflow, visible status, step key, unknown outcome, attempt limit, reversing entry. Time: about 2 hours to read, 1 hour for the lab.*

### 88.1 The problem: The loan is paid out and the customer is told it failed

A lender pays out small loans by phone. One request checks the customer, reserves money in the pool, sends the money, records the loan and sends a notice. The sending step times out. The program cannot tell whether the money went. It shows "Failed", and the customer applies again. The money had gone, so the customer now holds two loans and the lender has paid twice. The question this chapter answers is: how do you run a flow of many steps, over seconds or days, so that every failure ends in a state you can explain?

### 88.2 Learning goals: Name the steps, keep the status true, undo by reversal, set the limits

By the end of this chapter you will be able to:

- split a business flow into steps, each with a key, an effect and an undo;
- show the user a status that is true at every moment, including "pending";
- undo a step by adding a reversing entry and never by deleting the old one;
- set an attempt limit and decide what happens when it runs out;
- choose between a conductor (orchestration) and events only (choreography).

### 88.3 Core ideas: Every step can be done again, and every step can be undone

Think of a courier delivering a parcel through three depots. At each depot the parcel is scanned. If a depot loses it, the earlier scans stay, because they are true, and a new scan records that the parcel went back. Nothing is rubbed out, and anyone can ask where the parcel is.

**Long-running workflow.** A business flow made of several steps that takes longer than one request, so that it can be stopped half way by a failure, a restart or a wait. It cannot be one database transaction, because a transaction cannot span a bank, a provider and a phone. Chapter 27 called the pattern a saga. This chapter adds what the user sees, what a retry may do and when to stop.

**Step key.** A value that names one effect of one flow, such as `L1:send` for the send step of loan L1. The step checks the key before it acts, so doing the step twice changes nothing. It is an idempotency key (Chapter 6) kept for each step, not for each request, because a retry may come from the program as well as from the client.

**Unknown outcome.** What a caller knows after a timeout: the work may have been done, may not, or may be half done. The step cannot be treated as failed or as done. The safe response is to ask again with the same step key, which reports the result without repeating the effect, and to undo only if the answer is a refusal.

**Attempt limit.** The number of tries a step gets before the flow gives up and undoes what it did. Without a limit a failing step retries for ever and holds the customer's money. The limit is a choice of cost: a higher one absorbs more short faults and holds money longer.

**Reversing entry.** A new record that cancels an earlier one, such as a posting of equal size in the opposite direction. The old record stays, because it is true history, and the pair shows both what happened and what was undone (Chapter 81). This is how a step is compensated.

**Visible status.** A line the user can read at any moment that says what is happening and is true. It must include the awkward states, such as "pending" and "cancelled, money returned". A status that says "Failed" while the money is on its way is worse than none.

Two shapes can run the flow, set out in Table 88.1.

**Table 88.1.** Orchestration and choreography compared

| Point | Orchestration | Choreography |
| --- | --- | --- |
| Who knows the whole flow | One conductor | Nobody; each service knows its trigger and its output |
| Reading the flow | One place | Follow events across services |
| Adding a step | Change the conductor | Add a service and change the one before it |
| Failure handling | The conductor calls each undo in reverse order | Each service must listen for a failure event |
| Fits | Four steps or more, or one team | Three steps or fewer, across three teams or more |

*Diagram: A loan flow of five steps, each with an effect and an undo, and the status the user sees beside each step (diagram · what undoes each step?)*

A last point before the example. An undo must be safe to run when the effect never happened and safe to run twice, because the program often cannot tell which case it is in.

### 88.4 Worked example: Five steps, one timeout and a true status

The lender's flow has five steps and the pool holds 1,000,000, with all money in whole minor units. A loan is 500,000.

1. *Check eligibility.* No money moves, so there is no undo.
2. *Reserve funds.* Move 500,000 from the pool to a reserved account, under the key `L1:reserve`. The undo moves it back.
3. *Send the money.* Move it from reserved to outbound and ask the provider to send it, under the key `L1:send`. The undo adds a reversing entry.
4. *Record the loan.* Mark loan L1 active. The undo marks it void.
5. *Send the notice.* One notice, under the key `L1:notice`. There is no undo, because the money is out. If it fails, the status is "Loan paid out, notice will follow".

Now the send step times out once. The flow cannot tell whether the money went, so it tries again with the same key. The key shows the effect was done, so nothing is repeated, and the flow goes on. Suppose instead that the send step fails on every try. After the attempt limit the flow undoes the failed send and then the reserve, in reverse order, and the user sees "Loan cancelled, money returned". Table 88.2 lists what the user sees at each point.

**Table 88.2.** Status shown to the user at each step

| Point in the flow | Status text |
| --- | --- |
| Checking the customer | Checking eligibility |
| Money set aside | Reserving funds |
| Money going out | Sending money |
| Loan entered in the book | Recording the loan |
| Notice going out | Sending your notice |
| All steps done | Loan paid out |
| A step failed for good and was undone | Loan cancelled, money returned |
| Only the notice failed | Loan paid out, notice will follow |

The undo runs for the step that failed as well as for the steps before it. A timeout or a failure after the effect may have done the work, and an undo that has nothing to undo is harmless.

### 88.5 Trade-offs in practice: More retries absorb faults and hold money longer

- *Attempt limit.* A high limit absorbs short faults and holds the customer's money and the pool's reserve for longer. A low limit cancels sooner and cancels loans that would have worked.
- *Undo or forward repair.* Undoing is simple to reason about. Pushing on with a repair is better when the step before cannot be undone, such as a message already sent.
- *Orchestration or choreography.* One conductor is easy to read and is one more thing to run and to keep up. Events only has no centre and no single picture of the flow.
- *Status detail.* A detailed status helps the customer and the support desk and commits you to keeping it true.
- *Step keys kept for how long.* A key that is kept for a short time lets a late retry repeat the effect. A key kept for ever fills storage. Keep it longer than the longest retry.

### 88.6 Common mistakes: Five ways a flow ends in a state nobody can explain

- *Treating a timeout as a failure.* The work may have been done. Ask again with the same key.
- *Undoing by deleting.* A deleted entry leaves no history, and a second undo may delete something it should not.
- *No undo for the failing step.* The step that timed out may have done its work, so it needs an undo too.
- *A status that lies.* "Failed" for a loan that is on its way brings a second application.
- *Retrying without a limit.* The flow holds money for ever and hides the fault.

### 88.7 The lab: Inject a failure at every step and check the end state

*Goal.* Run the five-step flow with a failure injected at every step, in three ways and for two lengths of time, and prove that every run ends consistent.

*Setup.* Python 3.11 or later, standard library only. The lab is `labs/ch88_sagas/sagas.py`; run it from the repository root with `python -m labs.ch88_sagas.sagas`. It makes no network call and prints the same output on every run.

*Options.* `--step send --mode timeout --permanent` injects a failure at one step. The modes are `before`, `after` and `timeout`, and `--permanent` makes the failure repeat on every attempt. `--retries 0` removes retries. `--steps 3 --teams 5` asks which style fits. With no option the lab prints all 30 cases.

*Steps.*

1. Run the command above and read the 30 cases and the line that counts inconsistent end states.
2. Run it with `--step send --mode timeout --permanent` and read the status, the undo order and the accounts.
3. Run it with `--step notify --mode after --permanent` and read why the money stays out.
4. Run it with `--step reserve --retries 0` and count the attempts.
5. Run it with `--steps 3 --teams 5` and then with `--steps 5 --teams 1`.

*Results to expect (from the lab).*

```text
30 injected failures, 0 inconsistent end states
choreography: {'pool': 500000, 'reserved': 0, 'outbound': 500000} | places that know the flow: 5 | orchestration: 1
style for 5 steps, 1 team: orchestration | for 3 steps, 5 teams: choreography
status: cancelled | attempts at send: 3 | compensated: send,reserve
accounts: {'pool': 1000000, 'reserved': 0, 'outbound': 0} | problems: none
```

The 30 cases are summed up by step in Table 88.3.

**Table 88.3.** Injected failures and final states

| Step | Failure once | Failure on every attempt | Undo order | Money |
| --- | --- | --- | --- | --- |
| Eligibility | Done after 2 attempts | Cancelled | None | Pool back to 1,000,000 |
| Reserve | Done after 2 attempts | Cancelled | reserve | Pool back to 1,000,000 |
| Send | Done after 2 attempts | Cancelled | send, reserve | Pool back to 1,000,000 |
| Record | Done after 2 attempts | Cancelled | record, send, reserve | Pool back to 1,000,000 |
| Notify | Done after 2 attempts | Paid out, notice pending | None | 500,000 stays out |

A failure once is absorbed by one retry and sends the money once, because every effect carries a key. A permanent failure before the notice cancels the loan and returns the money. A permanent failure at the notice leaves the money out, which is right, because the loan is paid. The lab's flow has five steps and no real network, so it shows the method and does not show real timing or a real provider's behaviour.

### 88.8 Exercises and review questions: Recall the terms, trace the flow, run the lab

The answers are in `labs/ch88_sagas/ANSWERS.md`.

*Recall*

1. What is an unknown outcome, and why is it not a failure?
2. Why does an undo add a new entry and not delete an old one?
3. What does a step key protect against?

*Apply*

4. The record step fails for good. Which undos run, and in which order?
5. The notice step fails for good. Why is the loan not cancelled?
6. A flow has three steps across five teams. Which style fits, and what would change at six steps and one team?

*Extend the lab*

7. Run `python -m labs.ch88_sagas.sagas --step send --mode timeout --permanent`. What does the user see last?
8. Run it with `--step reserve --retries 0`. How many attempts are made?
9. Run it with `--steps 5 --teams 1`. Which style is chosen?

*Interview question*

10. "A payment step timed out and we do not know if it went. What do you do next?"

### 88.9 Design record: A workflow record for a flow you design

The artefact here is a workflow record: the steps with their keys, effects and undos, the attempt limit, the status for each state, the style chosen and what is not known (template in Appendix A). Table 88.4 fills one for the loan flow.

**Table 88.4.** Workflow record for the loan flow

| Part | Entry | Check |
| --- | --- | --- |
| Steps | Eligibility, reserve, send, record, notify | Each has a key, an effect and an undo or a stated reason for none |
| Attempt limit | 3 attempts per step (the lab's default) | Lab: attempts equal retries plus 1 |
| Undo rule | Reversing entries in reverse order, including the failing step | Lab: 0 inconsistent end states in 30 cases |
| Status | Eight texts, including cancelled and notice pending | Table 88.2 |
| Style | Orchestration (five steps, one team) | Lab's style function |
| Not known | Real provider timing, daily retry volume | Listed, not hidden |

The entries are choices for this example, not rules.

### 88.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* A real flow runs for minutes or days, so its state lives in a store, and a restart must pick it up where it stopped. A provider may answer late or twice, and may offer a way to ask whether a payment went. Retries need delays that grow and a spread of timing (Chapter 11). Money flows need a ledger that stays balanced (Chapter 81). Some steps cannot be undone, such as a message sent, and for those the design uses a forward repair and an honest status. Support staff need a screen that shows each flow and its state.

*Review checklist.*

- Does every step have a key, and is it checked before the effect?
- Is every undo safe to run twice and safe when nothing happened?
- Does the flow treat a timeout as an unknown outcome?
- Is there an attempt limit, and what happens when it runs out?
- Is every status text true, including pending and cancelled?
- Can support see where each flow stands?

*Failure stories.* In the lab, a timeout at the send step is the case that would pay twice without a step key, and the lab's keys make the retry safe (from the lab; the lab, not an outside incident).

*Further reading.* Bellemare on sagas, orchestration and choreography, and on duplicate handling in event-driven systems, treated as ideas only.

### 88.11 Summary: Key every step, undo by reversal, show the truth, stop retrying

- Split the flow into steps and give each a key, an effect and an undo.
- Treat a timeout as an unknown outcome and ask again with the same key.
- Undo by adding reversing entries, in reverse order, including the failing step.
- Set an attempt limit and say what happens when it runs out.
- Keep the status true at every moment and record what was not known.

## Chapter 89: Search and retrieval

*Needs: Chapter 22 (an index trades space for speed), Chapter 38 (a trie answers prefix questions) and Chapter F10 (arithmetic and estimates). You will meet: ranking, stop word, recall at k, precision at k, vector search, hybrid search. Time: about 2 hours to read, 1 hour for the lab.*

### 89.1 The problem: The pharmacist types the name and the product is not found

A pharmacy keeps a catalogue of 2,000 products. A pharmacist types "paracetamol 500" and expects "Paracetamol tablets 500 mg" at the top. A slow search reads all 2,000 names for every query. A bare search that matches letters shows 290 products and leaves the right one among them. Another pharmacist makes a typo, "paracetmol", and the search shows nothing, so the pharmacist thinks the product is out of stock. The question this chapter answers is: how do you find what a person meant, fast, and how do you measure that you did?

### 89.2 Learning goals: Index, rank, measure and choose a search method

By the end of this chapter you will be able to:

- build an inverted index and answer a keyword query from it;
- rank results with a simple score and say why one result is first;
- answer a prefix query for a search box;
- explain meaning-based search in plain words and build a toy one;
- measure recall at k and the work done, and choose between keyword, vector and hybrid search.

### 89.3 Core ideas: Look the word up instead of reading every page

Think of the index at the back of a book. To find "paracetamol" you do not read every page. You look the word up and get a list of pages. An inverted index does the same for a catalogue: it maps each word to the products that hold it. Chapter 22 introduced this index and Chapter 54 used it for posts. Figure 89.1 shows it for three products.

*Diagram: An inverted index built from three product names, with each word pointing to the products that hold it (diagram · how does a search avoid reading every product?)*

A query is cut into words. For each word the index gives a list, and the lists are merged. The cost depends on the lists read and not on the 2,000 products.

Before the index is built, the text is cut into words and made lower case.

**Stop word.** A common word, such as "the" or "of", that is dropped because it appears in almost every name and tells the search nothing.

**Ranking.** Putting the matching products in order, best first, by a score. The lab's score for one product adds up, for each query word, the number of times the word appears in the product times a weight for how rare the word is, and divides by the square root of the product's length in words. A rare word counts for more, and a short name beats a long one that has the same words. The score can be taken apart, so you can say why a result is first.

**Recall at k.** The share of the wanted products that appear in the top k results. If each query has one wanted product, recall at 5 is the share of queries where that product is in the top five.

**Precision at k.** The share of the top k results that are wanted. With one wanted product per query and k of 5, precision cannot be above 0.20, so this chapter reports recall and reads precision as a check against showing everything.

Keyword search fails when the words differ from the index, as in a typo or a synonym.

**Vector search.** Turning each text into a list of numbers and returning the products whose numbers are nearest to the query's. Texts that look alike, or mean alike, land close together. The lab's toy turns each word into counts of three-letter pieces, which handles spelling but not meaning. A real model also handles synonyms, and this lab does not claim that.

**Hybrid search.** Running both methods and merging the two lists, so that a product high in either list rises.

The three methods are set out in Table 89.1.

**Table 89.1.** Keyword, vector and hybrid search compared

| Point | Keyword | Vector | Hybrid |
| --- | --- | --- | --- |
| Finds | Products that contain the query's words | Products near the query in the number space | Products high in either list |
| Handles a typo | No | Yes, for the toy trigram vectors | Yes |
| Explains a result | Yes, by the score parts | Hardly | Partly |
| Work for a query | Postings of the query words | Compare with every product | Both |
| Extra to keep | The index | The vectors | Both and the merge rule |

### 89.4 Worked example: Why this product is first

The catalogue holds 2,000 names built from 20 medicines, 5 forms and 10 strengths, and then a second set with "pack of 30" added. The query "paracetamol 500" has two words. The word "paracetamol" is in 100 products and "500" is in 200. The rarer word has the larger weight, 3.045 against 2.398. For "Paracetamol tablets 500 mg" the name has four words, so the length divisor is 2. The score is (3.045 + 2.398) / 2, which is 2.721. Table 89.2 shows the results by score.

**Table 89.2.** Ranked results for "paracetamol 500"

| Position | Product | Score | Why |
| --- | --- | --- | --- |
| 1 to 3 | Paracetamol tablets, capsules and syrup, 500 mg | 2.721 each | Both words and a short name |
| After the 500 mg names | Paracetamol tablets 500 mg pack of 30 | 2.222 | Both words, but a longer name |
| Next | Paracetamol tablets 50 mg | 1.522 | Only "paracetamol" |
| Then | Ibuprofen tablets 500 mg | 1.199 | Only "500" |

The first three tie, so the lab breaks the tie by the lower product number, and the order is the same on every run. The search returns 290 products in all. The pharmacist reads the first few and does not meet the rest, so the order matters more than the count.

For a search box the trie of Chapter 38 answers a prefix. In the lab the prefix "para" gives the single index term "paracetamol", and the prefix "ib" gives "ibuprofen".

### 89.5 Trade-offs in practice: Each method wins on some queries

- *Keyword or vector.* Keyword search is exact and explainable and misses typos. Vector search forgives typos and is harder to explain.
- *Recall or time.* Reading more lists or comparing more products finds more and costs more. Set the target recall first and then choose the cheapest method that meets it.
- *Hybrid.* It keeps the best recall of the two and costs the work of both and a merge rule to maintain.
- *Stop words.* Dropping them shrinks the index and fails a query made only of stop words.
- *Keeping the index fresh.* A new product must reach the index. A late update hides it and an early one shows a product that is not ready.

### 89.6 Common mistakes: Five ways a search finds the wrong thing

- *Scanning every record.* It works at 2,000 products and fails at 20 million. Build the index before the scale arrives.
- *Judging search by looking at one query.* Measure recall on a labelled set of queries, including typos.
- *Ranking by count alone.* A common word then outranks a rare, useful one.
- *Hiding a tie rule.* Without one, the order of equal scores can change between runs and the same query gives two answers.
- *Calling a trigram toy a meaning model.* The lab's vectors handle spelling only. Say so.

### 89.7 The lab: Compare keyword, vector and hybrid search on typo queries

*Goal.* Build the index, rank a query, answer a prefix, and measure recall at 5 and work for three methods on 12 labelled queries, six clean and six with a typo.

*Setup.* Python 3.11 or later, standard library only. The lab is `labs/ch89_search/search.py`; run it from the repository root with `python -m labs.ch89_search.search`. It makes no network call and prints the same output on every run, because timings are not printed unless asked.

*Options.* `--query "paracetamol 500"` runs one query, with `--method keyword`, `vector` or `hybrid` and `--k 3` for how many results. `--explain` shows each word's part of the top score. `--prefix para` lists index terms that start with a prefix. `--timing` prints the median seconds for the index and for a full scan, which vary from run to run.

*Steps.*

1. Run the command above and read the recall and work lines.
2. Run it with `--query "paracetamol 500" --explain` and read the two parts of the score.
3. Run it with `--query paracetmol --method keyword` and then with `--method vector`.
4. Run it with `--query "paracetmol 500" --method hybrid --k 3`.
5. Run it with `--prefix ib` and then with `--timing`.

*Results to expect (from the lab).*

```text
2000 products, 40 distinct terms
method | recall at 5 | work units (postings read or comparisons)
keyword | 0.92 | 6700
vector | 1.00 | 24000
hybrid | 1.00 | both
typo query 'paracetmol': keyword finds 0 | vector top: Paracetamol syrup 250 mg
```

The three methods are set side by side in Table 89.3.

**Table 89.3.** Recall at 5 and work for 12 labelled queries

| Method | Recall at 5 | Work | Misses |
| --- | --- | --- | --- |
| Keyword | 0.92 | 6,700 postings read | "cetirizin drops 5" |
| Vector | 1.00 | 24,000 comparisons | None |
| Hybrid | 1.00 | Both lists and a merge | None |

Keyword search missed one query of 12, because the misspelling "cetirizin" is not in the index and the word "5" alone is too common to put the product in the top five. Vector search found all 12 for a cost of 2,000 comparisons for each query. Keyword search read 6,700 postings for the same queries, about a quarter of the work. On the author's machine one query took about four times longer by full scan than by index; the lab's test only needs the index to be faster. The typo "paracetmol" alone shows the limit: keyword finds nothing, and the vector search returns a Paracetamol product that is not the right strength. The lab shows the method on a toy catalogue and does not show how a real model or a real catalogue behaves.

### 89.8 Exercises and review questions: Recall the terms, score a query, run the lab

The answers are in `labs/ch89_search/ANSWERS.md`.

*Recall*

1. What does an inverted index store?
2. What is a stop word, and why is it dropped?
3. What is the difference between recall at k and precision at k?

*Apply*

4. A word is in 100 of 2,000 products and another in 200. Which counts for more in the score, and why?
5. Two products have the same score. How does the lab decide which is first, and why does it matter?
6. A search returns 290 products. Why is the order more important than the count?

*Extend the lab*

7. Run `python -m labs.ch89_search.search --query "paracetamol 500" --explain`. What are the two parts of the score?
8. Run it with `--query paracetmol --method keyword`. How many products come back?
9. Run it with `--prefix ib`. Which term is listed?

*Interview question*

10. "Our search finds nothing when users make a typo. What do you change, and how do you know it worked?"

### 89.9 Design record: A search record for a catalogue you search

The artefact here is a search record: what is indexed, how a query is cut into words, how results are scored and ordered, the methods used, the recall target with the query set that measures it, and what is not known (template in Appendix A). Table 89.4 fills one for the pharmacy catalogue.

**Table 89.4.** Search record for the pharmacy catalogue

| Part | Entry | Check |
| --- | --- | --- |
| Indexed | 2,000 product names, 40 distinct terms | Lab first line |
| Cutting rule | Lower case, letters and digits, nine stop words dropped | Lab tokeniser |
| Score and ties | Count times rarity over square root of length; ties by lower product number | Table 89.2 |
| Methods | Keyword first, hybrid for typos | Recall table in 89.7 |
| Recall target | At least 0.90 at 5 on a labelled set that includes typos | Lab: keyword 0.92, hybrid 1.00 |
| Not known | Real queries, real synonyms, real catalogue growth | Listed, not hidden |

The entries are choices for this example, not rules.

### 89.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* A real catalogue changes all day, so the index is updated as products change and is rebuilt from scratch now and then. A real search engine adds spelling correction, synonyms, filters, and a per-field weight for name against description. Real meaning-based search uses a trained model to make the vectors and a special index to find near neighbours without comparing every product. Query sets for measuring recall should come from real searches, with the right answers marked by the people who know the catalogue. Slow queries and queries that return nothing should be logged and read.

*Review checklist.*

- Is the recall target written down and measured on queries that include typos?
- Is the tie rule fixed, so that one query gives one order?
- Does a new or changed product reach the index, and how late?
- Can you say why a result is first?
- Is the search tested on an empty query and a query of stop words only?
- Is the vector method described honestly for what it handles?

*Failure stories.* In the lab, keyword search finds nothing for a typo, and a pharmacist reads that as no stock (from the lab; the lab, not an outside incident).

*Further reading.* Taulli and colleagues on retrieval and meaning-based search, and Rawat and Pathak on embeddings and retrieval in plain words, treated as ideas only.

### 89.11 Summary: Index first, rank with a score you can explain, measure recall

- Look words up in an inverted index and do not read every record.
- Rank with a score you can take apart, and fix the tie rule.
- Keyword search misses typos; vector search forgives them and is harder to explain.
- Hybrid search keeps the better recall at the cost of both methods' work.
- Measure recall at k on labelled queries, typos included, and write the target down.
