---
title: "File sync for clinics with poor connectivity"
description: "Sync files over a metered link: cut at content boundaries, store shared content once and inherit permissions, then measure the bytes in a lab."
chapter: 61
part: 6
needs: [21, 43, 49]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter 21](ch:21) (splitting data by key), [Chapter 43](ch:43) (who may do what) and [Chapter 49](ch:49) (resuming transfers). You will meet: content-defined chunking, chunk hash, inherited permission. Time: about 1.5 hours to read, 1 hour for the lab.*

![A health-centre clerk stands at the open side of a records room and hands a single orange page to a helmeted motorcycle rider outside. Behind the clerk, rows of thick registers stay on their shelf.](../images/ch61-opening.svg)

**Opening picture.** Only one page has changed, so only that page travels with the rider. All the thick registers can stay on the shelf.

## 61.1 The problem: Send little over a metered link, store shared content once and change access safely

Health centres in a district keep their registers, monthly reports and scanned forms in shared folders. Each centre's folders sync to the district office over a slow, metered link that drops several times a day. Records officers edit a 2 MB register by adding a few lines, and every centre holds a copy of the same national guidelines. Staff move between centres, and patients' files must be open only to the staff who care for them.

The sync service must send as little as possible after a small edit, store shared content once, and change who can open thousands of files reliably when one person's role changes. The question: how can a slow link carry only what changed, and a role change take effect on every file at once?

## 61.2 Learning goals: Cut at content boundaries, deduplicate by hash and inherit permissions

By the end of this chapter you will be able to:

- explain why fixed-size chunks upload almost everything after an insert;
- split files at content-defined boundaries with a rolling hash;
- deduplicate chunks across files and sites by their hashes;
- compare copying permissions onto files with inheriting them from folders;
- combine inherited allow rules with an explicit deny.

## 61.3 Core ideas: Chunk hashes, content-defined boundaries and permissions on folders

**Chunk hash.** A strong hash of one chunk of a file, used as the chunk's name. The client splits each file into chunks and hashes each one. It sends the list of hashes; the server answers with the hashes it lacks, and only those chunks travel.

**Content-defined chunking.** Ending a chunk wherever a rolling hash of the last few bytes matches a pattern, so that boundaries move with the content. If chunks are cut every 8 KB, inserting 100 bytes shifts every later chunk, and none of them match any more. With content-defined chunks, usually only the chunk that holds the insert changes (Figure 61.1).

![Four strips show the start of one file, about 57,000 bytes, cut into chunks and drawn to scale. With fixed 8 KB chunks, 100 bytes inserted at byte 10,000 fall in chunk 2, and chunk 2 and every chunk after it are new. With content-defined chunks the same insert falls in chunk 3, and only chunk 3 is new; the boundaries after it move with the content and the chunks match. Two bars give the upload for the whole file of 2,000,100 bytes: 1,991,908 with fixed chunks and 15,017 with content-defined chunks.](../images/ch61-figure-61-1.svg)

**Figure 61.1.** Inserting 100 bytes changes every later fixed chunk but only one content-defined chunk. The hatched chunks are the ones that must be uploaded. Source: section 61.3 and the lab in section 61.7.

**Inherited permission.** Access to a file taken from the nearest rule on a folder above it, instead of from a copy stored on the file. Rules live on folders (allow this group, deny that person); a file's access comes from the nearest rule on the way up. Changing a folder's rule changes access for everything below at once. Copying rules onto every file makes checks one lookup, but every change becomes a job over thousands of files, and a job that stops half way leaves access wrong.

A cut upload need not start again. The client asks the server which chunks it already holds and sends only the rest, as in a resumable upload. The server answers a chunk upload with `202 Accepted` until the last chunk arrives, and the status link then shows the whole file as complete ([Chapter 6](ch:6)).

*Takeaway.* Hash chunks and send only the ones the server lacks, cut chunks where the content says, and take access from the nearest folder rule.

## 61.4 Worked example: A 100-byte insert re-uploads 1,991,908 bytes with fixed chunks

Insert 100 bytes at offset 10,000 of a 2,000,000-byte file cut into fixed 8,192-byte chunks. Table 61.1 follows each chunk.

**Table 61.1.** An insert in a 2,000,000-byte file, chunk by chunk

| Chunk | Bytes before | After the insert |
| --- | --- | --- |
| 1 | 0 to 8,191 | unchanged: on the server |
| 2 | 8,192 to 16,383 | holds the insert: new |
| 3 onwards | 16,384 onwards | every byte 100 places later: none match |
| To upload |  | 2,000,100 − 8,192 = 1,991,908 bytes |

With content-defined chunks, the chunk holding the insert changes and the boundary after it is found again by the content: the lab uploads 15,017 bytes.

*Steps to check the table.*

1. Chunk 1 covers bytes 0 to 8,191, and the insert at offset 10,000 falls inside chunk 2, so chunk 1 is on the server already.
2. The insert pushes every later byte 100 places on, so no later fixed chunk matches one the server holds.
3. The upload is the new file size less the one chunk that matched: 2,000,100 − 8,192 = 1,991,908 bytes.

*Try it with.* Insert the same 100 bytes at offset 20,000 instead. Which chunks still match the server, and how many bytes must a fixed-chunk upload send?

## 61.5 Trade-offs in practice: Chunk size, deduplication, inherited or copied permissions and offline conflicts

- *Chunk size.* Smaller chunks send less after an edit but make longer chunk lists for every file and every sync. Choose smaller chunks when the link is metered and edits are small; choose larger chunks when the link is fast and files rarely change.
- *Deduplication.* Storing chunks once saves storage across sites; deleting a file means counting which chunks are still referenced.
- *Inherited or copied permissions.* Inheritance makes changes atomic and checks a short walk; copies make checks one lookup and changes a risky job. Choose inheritance when roles change often; choose copies only when checks are far more frequent than changes and a half-finished job can be detected and repaired.
- *Offline conflicts.* Two centres editing the same file offline produce two versions; merging spreadsheets automatically is rarely safe.

## 61.6 Common mistakes: Four ways a sync service wastes a slow link or leaves access open

- *Fixed offsets for chunks.* One insert re-uploads the file.
- *Whole-file sync on metered links.* A one-line edit costs the whole file.
- *Copying permissions onto files.* A failed update leaves former staff with access.
- *No deny rule.* A confidential folder inherits the clinic's allow.

## 61.7 The lab: Chunk a register and revoke a nurse's access

*Goal.* Insert 100 bytes into a 2 MB register and measure what fixed and content-defined chunks must upload; revoke a nurse's access to a clinic's 1,000 files with copied and with inherited permissions, when the copy job stops at 60%.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch61_clinic_sync/sync_lab.py` in the companion repository. Chunks are hashed with SHA-256; the rolling hash is a gear hash with a seeded table. The folder tree has 20 clinics, 5 departments, 50 patients and 4 files per patient. Part B makes 10,000 access checks.

The content-defined chunker:

```python
def cdc_chunks(data, mask_bits=13, min_size=2048, max_size=65536):
    """Content-defined chunking with a gear rolling hash: a chunk ends where the
    hash of the last bytes has its low `mask_bits` bits all zero (about every
    8 KB), so boundaries move with the content, not with offsets."""
    mask = (1 << mask_bits) - 1
    chunks, start, h = [], 0, 0
    for i, b in enumerate(data):
        h = ((h << 1) + GEAR[b]) & 0xFFFFFFFF
        length = i + 1 - start
        if (length >= min_size and h & mask == 0) or length >= max_size:
            chunks.append(data[start:i + 1])
            start, h = i + 1, 0
    if start < len(data):
        chunks.append(data[start:])
    return chunks
```

*Steps.*

1. Run `python -m labs.ch61_clinic_sync.sync_lab`.
2. Compare bytes to upload for the two chunkers; compare records changed, files still open and lookups for the two permission models.
3. Insert more and let the copy job get further: `--insert 5000 --failure-after 0.9`.

*Results to expect.* Table 61.2 gives the results (from the lab, default seed).

**Table 61.2.** Lab results: chunking and permission models

| Run | Result |
| --- | --- |
| Part A, fixed 8 KB chunks | upload 1,991,908 of 2,000,100 bytes |
| Part A, content-defined chunks | upload 15,017 bytes |
| Part B, copied permissions | 600 records changed; 400 files still open to the nurse; 10,000 lookups |
| Part B, inherited permissions | 1 record changed; 0 files still open; 50,000 lookups |
| `--insert 5000 --failure-after 0.9` | fixed 1,996,808 bytes; content-defined 19,917; copied: 100 files still open |

Content-defined chunks send less than 1% of what fixed chunks send after the same edit. Inheritance turns a thousand-file job that can fail half way into one change, for the price of up to five lookups per check: the file and the four folders above it.

*When your result differs.* The file content and the gear table use a fixed seed, so Table 61.2 must match exactly. If it differs, check that you left `--insert` and `--failure-after` at their defaults; only the last row changes them.

*Limits of the lab.* The register is random bytes, so real files with repeated text would chunk differently, and the lookups are counted, not timed. The job stops at 60% because the lab tells it to, so the 400 open files follow from that setting. Bytes are counted without a network, so dropped links and offline edits are not tested.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can work out the fixed-chunk upload by hand.
- [ ] I can say why content-defined boundaries survive an insert.
- [ ] I can say how the nurse keeps access to 400 files.

## 61.8 Exercises and review questions: Recall chunking, size an upload, extend the lab

The answers are under Chapter 61 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. How does content-defined chunking decide where a chunk ends?
2. How do chunk hashes save upload and storage?
3. How are inherited permissions evaluated, and what does a change cost?

*Apply*

4. A 3,000,000-byte file is cut into fixed 8,192-byte chunks and 100 bytes are inserted at offset 20,000. Which chunk holds the insert, how many bytes stay on the server, and how many bytes upload?

*Extend the lab*

5. Try average chunks of about 2, 8 and 32 KB. What does the edit cost, and how long are the chunk lists?
6. Twenty clinics hold the same 1 MB guideline with their own name stamped on the first page. How much does the district store as whole files, fixed chunks and content-defined chunks?
7. Add a deny rule for the nurse on one confidential patient folder in clinic 4, where the nurse is allowed. Which files can the nurse open?

*Diagnose*

8. A team cuts files into content-defined chunks but sends the whole chunk list every time and re-uploads every chunk the list names. A 100-byte insert still sends almost the whole file. Find the error.

*Interview question*

9. "Design file sync for health centres on slow, metered links, with patient files that only the right staff may open."

*Write your own*

10. Take a file that you edit often. Note its size and add 200 bytes near the start on paper. Work out the upload with fixed 8,192-byte chunks and with content-defined chunks, for a month of edits. Then name one folder that needs a deny rule.

## 61.9 Design record: A decision record for file sync

File sync needs two decisions on paper: what travels, and who may open it. The same small edit cost 15,017 bytes with content-defined chunks and 1,991,908 with fixed ones. Removing one nurse changed 1 record with inherited rules and 600 with copied ones, before the job stopped. Table 61.3 follows the Appendix A template.

**Table 61.3.** Decision record for clinic file sync

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Chunking | Content-defined chunks of about 8 KB | 15,017 bytes upload after a 100-byte insert, against 1,991,908 with fixed chunks (from the lab) | Files are mostly replaced whole, not edited |
| Chunk size | About 8 KB to 32 KB | Chunks of about 2, 8 and 32 KB upload 2,743, 15,017 and 14,623 bytes, with 776, 189 and 52 chunks to list (from the answer-key extensions) | The link gets much faster or slower |
| Deduplication | Store each chunk once, named by its hash | 20 clinics' copies of a 1 MB guideline take 20,000,663 bytes as whole files, 3,139,366 as fixed chunks and 1,126,652 as content-defined chunks (from the answer-key extensions) | Counting which chunks are still referenced, so that unused ones can be deleted, becomes slow or unreliable |
| Permissions | Rules on folders, inherited, with explicit deny | 1 record changed and 0 files still open, against 600 changed and 400 still open when copied and the job stops at 60%; 50,000 lookups against 10,000 (from the lab) | Checks are too slow even with a cache |
| Exceptions | The nearest rule wins, so a deny on one folder overrides the clinic's allow | The nurse opens 996 of the clinic's 1,000 files with one patient folder denied (from the answer-key extensions) | Many exceptions make the rules hard to read |

Repeat the chunking test on your own registers before fixing the chunk size, because the lab's file was random bytes.

## 61.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Sync the small metadata first (folder tree, versions, chunk lists) and the chunks after, resuming each upload where it dropped ([Chapter 49](ch:49)). Prefer night hours on metered links, and show staff what is waiting to send. Keep a reference count for each chunk so that deleting a file frees only chunks nothing else uses, and verify a chunk's hash on arrival. Cache the permission walk and clear the cache when a folder's rule changes. Log every change of access, because a record of who could open a patient's file is part of the clinic's duty of care. Keep both versions when two centres edit the same file offline, and ask a person to reconcile them.

*Review checklist.*

- Are chunk boundaries set by content and not by offset?
- Is only the list of hashes sent first, and then only the chunks the server lacks?
- Does deleting a file count the references to each chunk?
- Are permissions held on folders and inherited, with explicit deny?
- Is a change of access one record, not a job over thousands of files?
- Is every change of access logged?

*Failure stories.* The job that copied permissions onto files stopped at 60% and left 400 of 1,000 files open to a nurse who had left the clinic (from the lab, default seed).

*Further reading.* Athicha Muthitacharoen, Benjie Chen and David Mazières, "A Low-bandwidth Network File System", SOSP 2001. Wen Xia and others, "FastCDC: a Fast and Efficient Content-Defined Chunking Approach for Data Deduplication", USENIX ATC 2016. Chapter 49 covers resuming transfers.

## 61.11 Summary: Content-defined chunks, hashes and inherited rules send little and keep access right

- Cut chunks where the content says; upload only chunks the server lacks.
- Deduplicate by chunk hash across files and sites.
- Keep permissions on folders and inherit them, with explicit deny for exceptions.
