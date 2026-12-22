---
title: "A shared editor for district planning documents"
description: "Let officers edit one plan together, including offline, and end with the same text. Transform edits, order characters by id and decide when tombstones go."
chapter: 60
part: 6
needs: [19, 24, 48]
read_minutes: 120
lab_minutes: 60
updated: 2026-12-22
---

*Needs: [Chapter 19](ch:19) (replication and conflicts), [Chapter 24](ch:24) (pushing updates to clients) and [Chapter 48](ch:48) (ordering messages from several senders). You will meet: operational transformation, sequence conflict-free replicated data type (CRDT), tombstone. Time: about 2 hours to read, 1 hour for the lab.*

![Two offices with the walls cut away and a path and trees between them. On the left three officers write on one large orange plan on a table. On the right, in a small office far off, a fourth officer writes on a copy of the same plan.](../images/ch60-opening.svg)

**Opening picture.** Three officers change the plan here and a fourth changes a copy far away. In the end, both must say the same thing.

## 60.1 The problem: Let officers edit one plan together, including offline, and end with the same text

A district's five-year development plan is written by officers from health, education, works and planning, in the district headquarters and in sub-county offices with patchy internet. They edit the same document at the same time, and some work offline for an afternoon and sync when the connection returns.

The editor must show every officer the same document once all edits have arrived, without locking sections, without losing anyone's work, and without a central server deciding every keystroke for officers who are offline. The question: how do copies that edit at the same time, some offline, end with the same text?

## 60.2 Learning goals: Transform edits, order characters by id and decide when tombstones go

By the end of this chapter you will be able to:

- show why applying concurrent edits by position makes copies diverge;
- transform one edit against another so copies converge (OT);
- build a sequence CRDT where characters carry ids and ties are broken by id;
- explain tombstones and why they accumulate;
- choose between OT with a server and a CRDT for offline work.

## 60.3 Core ideas: Positions move, so transform edits or give every character an id

*Positions move.* An edit says "insert X at 1" or "delete at 3". If another officer edited earlier in the text at the same time, those positions now point at different characters. Applying the remote edit as sent damages the text, and differently on each side.

**Operational transformation.** Rewriting a remote edit against each local edit it did not know about, so that every copy ends with the same text. An edit shifts right past an earlier insert and left past an earlier delete; two deletes of the same character become one; two inserts at the same place are ordered by site. With a server that orders all edits, operational transformation (OT) is the classic design for live editing.

This is drawn in Figure 60.1.

![Two columns hold officer 1's and officer 2's copies of the word PLAN, one letter to a box, with positions counted from 0. Each first makes their own edit: officer 1 inserts X at 1 and has PXLAN, officer 2 deletes at 3 and has PLA. Then each applies the other's edit. As sent, officer 1 deletes at 3, which removes the A, and has PXLN while officer 2 has PXLA: the copies differ. Transformed first, officer 1 deletes at 4 instead and officer 2's insert stays at 1: both have PXLA. In the lab 853 of 1,000 pairs of edits end different as sent and 0 when transformed.](../images/ch60-figure-60-1.svg)

**Figure 60.1.** Two officers edit PLAN at the same moment. Applied as sent, the edits leave two different texts; transformed first, they leave the same one. Source: section 60.3, the worked example in section 60.4 and the lab in section 60.7.

**Sequence CRDT.** A text structure in which every character has a unique id (a counter and the site) and records which character it was inserted after. When several characters are inserted after the same one, the larger id goes first. Every replica that has seen the same edits builds the same sequence, in whatever order the edits arrived, as long as every edit arrives after the ones it refers to: an insert after a character must follow the insert of that character.

**Tombstone.** A deleted character kept as a marker, because later edits from other replicas may still refer to it. Deleting in a sequence CRDT only marks the character. Tombstones accumulate: every delete adds one, and none can be dropped until every replica has seen that delete.

*Takeaway.* Transform a remote edit against the edits it did not see, or give every character an id and keep tombstones, so every copy ends with the same text.

## 60.4 Worked example: Applied as sent PLAN splits into two texts; transformed, both copies read PXLA

The text is PLAN. Officer 1 inserts X at position 1; at the same moment officer 2 deletes position 3 (the N). Table 60.1 follows each copy.

**Table 60.1.** Two concurrent edits to PLAN, as sent and transformed

| Step | Officer 1's copy | Officer 2's copy |
| --- | --- | --- |
| Own edit | insert X at 1: PXLAN | delete at 3: PLA |
| Other's edit, as sent | delete at 3: PXLN (removes A) | insert X at 1: PXLA |
| Other's edit, transformed | the insert at 1 came first, so delete at 4: PXLA | the delete was after 1, so unchanged: PXLA |

Applied as sent, the copies end PXLN and PXLA; transformed, both PXLA.

*Steps to check the table.*

1. Officer 1 inserts X at 1, so PLAN becomes PXLAN; officer 2 deletes position 3 (the N), so PLAN becomes PLA.
2. Sent as it stands, "delete at 3" on PXLAN removes A, giving PXLN, while the insert on PLA gives PXLA, so the copies differ.
3. The insert came first and moved the N from 3 to 4, so the delete is transformed to position 4 and PXLAN becomes PXLA. Officer 2's copy needs no change, so both read PXLA.

*Try it with.* Start again from PLAN. Officer 1 inserts X at position 2 and officer 2 deletes position 1 (the L). Which position does each officer's edit take when it reaches the other copy, and what do both copies read?

## 60.5 Trade-offs in practice: OT or CRDT, tombstones, granularity and intent

- *OT or CRDT.* OT keeps operations small and suits a central server; a CRDT merges anywhere, offline included, at the cost of ids and tombstones. Choose OT when a server orders every edit; choose a CRDT when officers work offline and sync peer to peer.
- *Tombstones.* They make merging safe and grow without bound; removing them needs every replica to have seen the delete.
- *Granularity.* Character-level edits merge precisely; paragraph-level edits are cheaper and conflict more. Merge by character when officers edit the same paragraph; choose paragraphs when they mostly edit different ones and storage is tight.
- *Intent.* Both methods converge, but convergence is not always what both officers meant; comments and highlighted changes help people notice.

## 60.6 Common mistakes: Four ways a shared editor loses work or never agrees

- *Applying remote edits by position.* Copies diverge.
- *Locking whole sections.* An offline officer blocks everyone.
- *Ties broken by arrival order.* Replicas that heard edits in different orders disagree forever.
- *Never collecting tombstones.* The document grows with every delete.

## 60.7 The lab: Merge concurrent edits by transformation and by a sequence CRDT

*Goal.* Apply 1,000 pairs of concurrent edits as sent and transformed; run three replicas of a sequence CRDT for 200 rounds with and without the id rule for ties.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch60_shared_editor/editor_lab.py` in the companion repository. Part A edits single characters; Part B has each replica make 5 edits a round and receive the others' edits interleaved, each site's in its own order. Random choices use a fixed seed.

The transformation:

```python
def transform(a, b):
    """Rewrite op a so that it has the same effect after op b has been applied."""
    if a is None:
        return None
    if a[0] == "ins":
        _, pa, ch, sa = a
        if b[0] == "ins":
            _, pb, _, sb = b
            if pb < pa or (pb == pa and sb < sa):  # b went in before a: shift right
                return ("ins", pa + 1, ch, sa)
            return a
        _, pb = b[:2]
        return ("ins", pa - 1, ch, sa) if pb < pa else a
    _, pa = a[:2]
    if b[0] == "ins":
        _, pb, _, _ = b
        return ("del", pa + 1) if pb <= pa else a
    _, pb = b[:2]
    if pb == pa:
        return None                                    # both deleted the same character
    return ("del", pa - 1) if pb < pa else a
```

*Steps.*

1. Run `python -m labs.ch60_shared_editor.editor_lab`.
2. Compare the pairs that end different with and without transformation; compare the rounds that end in disagreement with and without the id rule.
3. Fewer pairs, more replicas: `--pairs 300 --replicas 5`.

*Results to expect.* Table 60.2 gives the results (from the lab, default seed).

**Table 60.2.** Lab results: transformation and tie rules

| Run | Result |
| --- | --- |
| Part A, apply as sent | 853 of 1,000 pairs end with different text |
| Part A, transform first | 0 |
| Part B, new character straight after its neighbour | replicas disagree after all 200 rounds |
| Part B, siblings ordered by id | replicas agree after every round |
| Part B, the document | 1,242 visible characters; 876 tombstones; 2,118 ids kept |
| `--pairs 300 --replicas 5` | 250 of 300 differ as sent, 0 transformed; 5 replicas agree; 2,031 visible, 1,479 tombstones |

Most concurrent pairs (853 of 1,000) need transforming, and a CRDT without a deterministic rule for ties never converges. With the rule, any number of replicas agree, carrying about seven tombstones for every ten visible characters.

*When your result differs.* The edits use a fixed seed, so Table 60.2 must match exactly. If it differs, check that you left `--pairs` and `--replicas` at their defaults; only the last row changes them.

*Limits of the lab.* The edits are single characters made up at random, and each replica receives the others' edits interleaved in its own order. The lab has no network, no real offline gaps, no rich text and no undo.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can work the PLAN example by hand.
- [ ] I can say why arrival order cannot break ties.
- [ ] I can say why tombstones cannot be deleted at will.

## 60.8 Exercises and review questions: Recall the two methods, transform an edit, extend the lab

The answers are under Chapter 60 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. How does OT rewrite a remote insert or delete?
2. How does a sequence CRDT place a character so that every replica agrees?
3. What is a tombstone, and why is it kept?

*Apply*

4. The text is PLAN. Officer 1 deletes position 0 (the P) while officer 2 inserts X at position 3. Using the lab's `transform`, what is officer 2's edit after officer 1's delete, and what text do both copies end with?

*Extend the lab*

5. Which kinds of concurrent pair (insert/insert, insert/delete, delete/delete) diverge without transformation, and how often?
6. After 200 rounds, compare visible characters and tombstones when 30% and 50% of edits are deletes.
7. Take one replica offline for 50 rounds while all three keep editing. Do they agree after it reconnects, and how many edits does it exchange?

*Diagnose*

8. Three replicas apply the same edits, each placing a new character after its left neighbour and breaking ties by arrival order. After 200 rounds they disagree. Find the error.

*Interview question*

9. "Design a collaborative editor for planning documents used by officers who are sometimes offline for hours."

*Write your own*

10. Take a four-letter word from your own work. Let one person insert a letter while another deletes a different one. Trace both copies with the edits applied as sent, then transformed. Do they agree, and how many tombstones would a CRDT keep?

## 60.9 Design record: A decision record for the shared editor

The artefact here is a decision record (template in Appendix A). Table 60.3 fills one from the lab results and the answer-key extensions.

**Table 60.3.** Decision record for the shared editor

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Merging | Operational transformation through a server for live work; a sequence CRDT for long offline work | 853 of 1,000 pairs end with different text when applied as sent, and 0 when transformed (from the lab) | Most officers work offline, or the server cannot be kept: then a CRDT for all work |
| Ties | Break by character id, never by arrival order | Replicas disagree after all 200 rounds without the rule, and agree after every round with it (from the lab) | Never; arrival order differs by replica |
| Deletes | Keep tombstones; remove them only when every replica has seen the delete | 876 tombstones beside 1,242 visible characters; at 50% deletes, 1,421 tombstones beside 93 visible (from the lab and the answer-key extensions) | Tombstones outnumber the text |
| Offline | A replica may stay offline and merge on return | A replica offline for 50 rounds sends 250 edits and receives 500, and all three then show the same text (from the answer-key extensions) | Two officers' edits to the same sentence need a person to decide |

Now do the same for your own system.

## 60.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Store each document as a snapshot plus the operations since, and take a new snapshot often, so a device that joins does not replay the whole history. Compact tombstones only once every replica is known to have passed the delete, and give a long-offline device a way to rebuild from a snapshot instead. Send operations in batches with the last version the client has seen. Show who changed what, with comments and highlighted changes, because convergence is not the same as agreement. Keep an undo that reverses a person's own edits, not the last edit anyone made.

*Review checklist.*

- Is a remote edit ever applied by position without transformation or ids?
- Are ties broken by id and never by arrival order?
- Is there a rule for when tombstones are removed?
- Can a device join from a snapshot rather than the whole history?
- Can officers see who changed what?
- Does undo reverse a person's own edits?

*Failure stories.* The lab's own first design placed each new character straight after its neighbour, and the three replicas disagreed after all 200 rounds (from the lab, default seed). Source: the lab, not an outside incident.

*Further reading.* C. A. Ellis and S. J. Gibbs, "Concurrency Control in Groupware Systems", SIGMOD 1989. Hyun-Gul Roh, Myeongjae Jeon, Jin-Soo Kim and Joonwon Lee, "Replicated Abstract Data Types: Building Blocks for Collaborative Applications", Journal of Parallel and Distributed Computing 71(3), 2011. [Chapter 19](ch:19) covers conflicts between replicas.

*Last checked.* December 2026. The authors, titles and dates of the cited papers were checked, but the papers themselves were not opened, so check them before quoting a page.

## 60.11 Summary: Transformed edits, ids for ties and careful tombstones keep every officer's copy the same

- Concurrent edits by position must be transformed, or carry ids.
- OT suits live editing through a server; a CRDT merges anywhere, including after a long time offline.
- Break ties by id, never by arrival order; collect tombstones only when every replica has seen them.

Further reading: C. A. Ellis and S. J. Gibbs, "Concurrency Control in Groupware Systems", SIGMOD 1989 (operational transformation). Hyun-Gul Roh, Myeongjae Jeon, Jin-Soo Kim and Joonwon Lee, "Replicated Abstract Data Types: Building Blocks for Collaborative Applications", Journal of Parallel and Distributed Computing 71(3), 2011 (the replicated growable array (RGA), whose ordering rule the lab uses). Marc Shapiro, Nuno Preguiça, Carlos Baquero and Marek Zawirski, "Conflict-free Replicated Data Types", SSS 2011.
