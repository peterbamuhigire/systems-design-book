# Chapter 61 answer key: File sync for clinics with poor connectivity

## Lab steps

- **Step 2.** After 100 bytes are inserted near the start of a 2 MB register, fixed 8 KB chunks force an upload of 1,991,908 of the file's 2,000,100 bytes, because every chunk after the insert has shifted; content-defined chunks (a gear rolling hash, about 8 KB on average) upload 15,017 bytes, the chunks around the edit. When a nurse leaves clinic 3, permissions copied onto each of its 1,000 files need a job that changes every copy; stopping after 60% leaves 400 files the nurse can still open. Inherited permissions change one record and leave none open; the price is 50,000 lookups for 10,000 access checks (five levels walked) against 10,000.
- **Step 3.** With `--insert 5000 --failure-after 0.9`: fixed chunks still upload 1,996,808 bytes and content-defined chunks 19,917; the copy job changes 900 records and still leaves 100 files open.

## Recall

1. A chunk ends where a rolling hash of the last few bytes matches a pattern, so boundaries depend on content; an insert moves only the boundaries near it, and every later chunk is unchanged and already on the server.
2. Each file has a strong hash per chunk; the client sends the list of hashes and uploads only the chunks the server does not have, which also deduplicates identical content across files and clinics.
3. A file's access is decided by walking up its folders to the nearest rule; changing a folder's rule changes access for everything below at once, with nothing to copy.

## Apply

4. Chunk 3 holds the insert (offset 20,000 lies between 16,384 and 24,575). Only chunks 1 and 2 stay on the server, 2 x 8,192 = 16,384 bytes, so 3,000,100 - 16,384 = 2,983,716 bytes upload, almost the whole file.

## Extend the lab

5. Measured with `python -m solutions.ch61_clinic_sync.extensions`: average chunks of about 2, 8 and 32 KB upload 2,743, 15,017 and 14,623 bytes after the edit, with 776, 189 and 52 chunks to list. Small chunks usually send less after an edit but make longer chunk lists for every file. Here 32 KB chunks sent slightly less than 8 KB ones, because of where the boundaries fell; 8 KB to 32 KB is a common middle.
6. Measured: 20 clinics' copies of the same 1 MB guideline, each with its own name stamped on the first page, take 20,000,663 bytes as whole files, 3,139,366 bytes with fixed 8 KB chunks (the stamps come in three lengths, so three alignments), and 1,126,652 bytes with content-defined chunks.
7. Measured: with an allow rule on clinic 4 and a deny rule on one patient's folder, the nearest rule wins: the nurse can open 996 of the clinic's 1,000 files and none of clinic 5's.

## Diagnose

8. Content-defined boundaries only save bytes if the client first asks the server which chunk hashes it already holds and uploads only the missing ones (answer 2). Without that check, the chunks are the same but all are sent again. Send the hash list, then upload only the chunks the server lacks.

## Interview question

9. Each clinic runs a sync client that splits files into content-defined chunks, hashes them, and uploads only chunks the district lacks, resuming after drops (Chapter 49) and preferring night hours on metered links. Metadata (folder tree, versions, chunk lists) syncs first and is small; conflicting edits made offline become two versions for a person to reconcile. Permissions are rules on folders with inheritance and explicit deny, evaluated on the server and cached per user; patient files are encrypted at rest and in transit, and every open is logged for audit. Old versions are kept for a retention period, and deduplicated chunks are garbage-collected when no version refers to them.

## Write your own

10. A good answer contains: (a) the file size, the place of the insert and the edits in a month; (b) the fixed-chunk upload (new size less the whole chunks before the insert) and an estimate of one or two chunks for content-defined; (c) a folder, the group denied and the reason.

Sample: a shop's stock file is 3,000,000 bytes, and 200 bytes are inserted at offset 20,000 on 26 days a month. Two chunks (16,384 bytes) still match, so a fixed-chunk upload is 3,000,200 − 16,384 = 2,983,816 bytes, or about 78 MB a month. Content-defined chunks send one or two chunks, say 16,000 bytes, each time, about 0.4 MB a month. The payroll folder denies sales staff, who can open the rest of the shop's files.

The common mistake is to assume that fixed chunks send only the chunk that was edited. An insert moves every later byte, so every later chunk changes.
