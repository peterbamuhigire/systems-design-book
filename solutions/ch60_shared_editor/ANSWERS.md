# Chapter 60 answer key: Shared editor for district planning documents

## Lab steps

- **Step 2.** Of 1,000 pairs of concurrent single-character edits, applying the other officer's edit exactly as sent leaves the two copies different in 853 pairs; transforming it first against the local edit (operational transformation) leaves none different. With three replicas editing for 200 rounds, five edits each per round, and other sites' edits arriving interleaved, inserting each new character straight after its left neighbour leaves the replicas disagreeing after all 200 rounds; ordering characters inserted after the same neighbour by their ids (the rule of the replicated growable array, RGA) leaves them agreeing after every round. The document ends with 1,242 visible characters, 876 tombstones and 2,118 ids kept.
- **Step 3.** With `--pairs 300 --replicas 5`: 250 of 300 pairs diverge without transformation and none with it; with five replicas the RGA rule still keeps every round in agreement, and the document keeps 1,479 tombstones beside 2,031 visible characters.

## Recall

1. Before applying a remote edit, rewrite its position to account for the local edits it did not know about: an insert before it shifts it right, a delete before it shifts it left, and two deletes of the same character become one.
2. Every character gets a unique id and is placed relative to its neighbour's id, with a fixed rule for ties, so replicas that apply the same set of edits build the same sequence. The edits may arrive in any order in which each one comes after the edits it refers to.
3. A tombstone is a deleted character kept as a marker, because later edits from other replicas may still refer to it.

## Apply

4. Officer 2's insert at position 3 comes after the deleted position 0, so `transform` shifts it left to an insert of X at position 2. Officer 1's delete at 0 is unchanged by an insert at 3. Officer 1's copy is LAN, and applying the transformed insert gives LAXN; officer 2's copy is PLAXN, and the delete gives LAXN. Both end LAXN.

## Extend the lab

5. Measured with `python -m solutions.ch60_shared_editor.extensions`: of the lab's 1,000 pairs, 359 of 370 insert/insert pairs, 370 of 462 insert/delete pairs and 124 of 168 delete/delete pairs diverge without transformation. Every kind of conflict needs a rule. Of the delete/delete pairs, 35 delete the same character: as sent, both copies end with the same text, but in 22 of the 35 each copy has also lost the next character by mistake.
6. Measured: after 200 rounds, with 30% of edits deletes the document has 1,201 visible characters and 897 tombstones; with 50% deletes, 93 visible and 1,421 tombstones. Tombstones can outnumber the text; they are removed only once every replica is known to have seen the delete.
7. Measured: while replica 2 is offline for 50 rounds the replicas show 2 different texts; when it reconnects it sends its 250 edits and receives 500, and all three show the same text. A CRDT needs no server to merge, only every edit delivered, each after the edits it refers to.

## Diagnose

8. Arrival order differs by replica, so two characters inserted after the same neighbour land in different orders on different replicas (Lab step 2). Break ties by character id, which every replica sees the same, and the replicas agree after every round.

## Interview question

9. A central service keeps each document's authoritative history; clients edit locally, send operations with their last-seen version, and receive others' operations transformed or merged. For long offline work (field officers in sub-counties), a sequence CRDT lets each device merge the others' edits and sync when connected; snapshots plus compaction remove tombstones that every replica has seen. Presence (who is editing where) and comments travel on a separate, lossy channel (Chapter 24); access control is per document and section, and every change is attributed for the plan's audit trail.

## Write your own

10. A good answer contains: (a) the word, both edits and their positions counted from 0; (b) both copies as sent and both transformed; (c) the same final word on both copies and one tombstone for the deleted letter.

Sample: the word is RICE. A inserts S at 2 and gets RISCE; B deletes position 0 and gets ICE. As sent, A deletes position 0 and reads ISCE, while B inserts S at 2 and reads ICSE, so they differ. Transformed, the insert moves to position 1 on B's copy and both read ISCE. A CRDT keeps one tombstone, for the R.

The common mistake is to shift both edits every time. Only an edit that falls after the other one moves; here the delete at 0 stays where it is.
