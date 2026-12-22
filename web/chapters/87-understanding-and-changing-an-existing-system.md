---
title: "Understanding and changing an existing system"
description: "Nobody knows who reads the results table. Map it, pin it, move it in steps, get the data out, then test it in a lab you run yourself."
chapter: 87
part: 8
needs: [44, 78, 84]
read_minutes: 120
lab_minutes: 60
updated: 2026-12-22
---

*Needs: [Chapter 44](ch:44) (an outbox saves a row and its message in one transaction), [Chapter 78](ch:78) (a diagram answers one question) and [Chapter 84](ch:84) (a test needs an expected value that does not come from the code). You will meet: legacy system, coupling map, hidden dependency, characterisation test, staged migration, strangler approach, change data capture, parallel run. Time: about 2 hours to read, 1 hour for the lab.*

![In a school office two people are about to lift a table that carries a computer. One sits on a wooden box and points at an orange cable tied to the table leg. Three cables with blank tags run to sockets; the orange one runs through a doorway to the bursar in the next room.](../images/ch87-opening.svg)

**Opening picture.** Three cables were on the list. The fourth, which nobody wrote down, runs to the bursar next door, like the fees report.

## 87.1 The problem: Nobody knows who reads the results table

A school runs marks entry, report cards and transcripts on one shared table of results. Its owner wants to move that table to a new store. The documents say that one program writes to it and two read it. A week before the move, someone finds that the fees report reads it too, to hold back pupils who failed, and nobody wrote that down. The move would have broken the fees report on the first day. The question this chapter answers is: how do you change a system you did not build, without breaking what you cannot see?

## 87.2 Learning goals: Map it, pin it, move it in steps, get the data out

By the end of this chapter you will be able to:

- draw a coupling map from what the code does, not from what the documents say;
- record the current behaviour as a set of checks before you change anything;
- plan a move in stages, each small enough to test and to undo;
- choose a way to get data out of an old system: polling, change capture or an outbox;
- choose between a parallel run, a big bang, a phased move and a pilot.

## 87.3 Core ideas: Pin the old behaviour, then move one piece

Think of moving the pipes in an old house. You do not know where every pipe runs, and the plan on file is out of date. You trace the real pipes, photograph what works now, and move one run at a time, checking the taps after each.

**Legacy system.** A system that is in use and that matters, but that its current team did not build and does not fully understand. It is called legacy because of what the team knows about it, not because of its age. It earns money or serves pupils today, so it cannot simply be stopped.

**Coupling map.** A drawing of which programs read and write which shared data, built from what the code does. The documents say what was meant. The code says what happens. The map is built from the code. Figure 87.1 draws the school's map.

![Data flows left to right. On the left marks_entry writes the results table. Arrows run from results to three programs on the right: report_cards and transcripts, whose reads are in the documents, and fees_report, whose read is drawn as a thick dashed orange line because the documents do not mention it. The fees table, below results, is also read by fees_report, and that read is documented.](../images/ch87-figure-87-1.svg)

**Figure 87.1.** Shared data is the strongest coupling and the hardest to see. The dashed orange line is the read that no document mentions, so a change to the results table would break it without warning. Source: section 87.3.

**Hidden dependency.** A read or write that the code makes and the documents do not mention. In the lab it is the fees report reading `results`. A hidden dependency is found by comparing what the documents declare with what the code touches, and the lab does exactly that.

**Characterisation test.** A check that records what a system does now, right or wrong, so that you can see when a change alters it. You do not decide what is correct. You write down today's answers, from the data and by hand, and keep them as the standard. A characterisation test is the safety net for a change you do not fully understand.

**Staged migration.** A move made in small steps, each of which leaves the system working and can be undone. First an interface goes in front of the data. Then each program is moved onto the interface, one at a time. Last the data is moved behind it. At every stage the characterisation tests must pass.

The three ways to get data out of an old system are set out in Table 87.1.

**Table 87.1.** Ways to get data out of a legacy system

| Method | How it works | Strength | Weakness |
| --- | --- | --- | --- |
| Polling | Ask the table now and then for the latest rows | Simple, and needs no change to the old system | Misses the earlier of two changes to a row between polls |
| Change data capture | Read the database's own log of changes | Sees every change, in order | Needs access to the log and a reader to run |
| Outbox | The old program writes the row and an event in one transaction ([Chapter 44](ch:44)) | Never loses an event | Needs a change to the old program, and consumers must ignore repeats |

**Change data capture.** Reading the log in which a database records each change, so that every change is seen, including each of two changes made to the same row between polls. It needs no change to the old programs, but it does need access to the log.

**Parallel run.** Running the old and new systems together on the same input and comparing their answers, before anyone relies on the new one. It is the safest way to move and the costliest, and it is possible only when both can run at once.

**Strangler approach.** A staged migration in which a thin layer in front of the old system sends each piece of work to the old or the new code. Pieces move to the new code one at a time, and the old code shrinks until nothing is sent to it and it is switched off. The name comes from a vine that grows around a tree. In the school's case, one results interface routes reads of the old table or the new store, and the fees report moves last.

A last point before the example. A migration that goes wrong usually goes wrong at the edge of what was known. The tools above exist to shrink that edge.

*Takeaway.* Map the system from what the code does, record today's answers before you change anything, move in stages that can be undone, and choose the way to get data out by what you can change.

## 87.4 Worked example: Move the results table in three stages

The school has four programs: marks entry, report cards, transcripts and the fees report. Walk through the move.

1. *Build the coupling map from the code.* `results` is written by marks entry and read by report cards, transcripts and the fees report. The documents list only the first two readers. The difference is the hidden dependency. Table 87.2 records it.
2. *Record the behaviour.* Before any change, work out by hand five answers from the six rows of data: three report-card averages (70, 45 and 90), one transcript for pupil s2, and the list of pupils cleared by the fees report (s1 and s3). These five checks are the characterisation.
3. *Stage 0, the starting point.* Three programs read the table directly. All five checks pass.
4. *Stage 1, an interface.* Put a results interface in front of the table. Move report cards and transcripts onto it. The fees report still reads the table, so one direct reader remains. All five checks pass.
5. *Stage 2, the new store.* Move the fees report onto the interface too, because the map showed it must be moved. Replace the table with a new store behind the interface. No program reads the table. All five checks pass.

Had the map missed the fees report, stage 2 would have broken it, and the fees check would have failed at once, which is why the checks come first.

*Steps to check stage 1.*

1. Start with three direct readers of the table: report cards, transcripts and the fees report.
2. Move report cards and transcripts onto the interface: 3 − 2 = 1 direct reader remains.
3. Run the five checks; all pass, so stage 1 is safe.

*Try it with.* A fifth program, the library report, also reads `results` but is missing from the documents. Say what Table 87.2 would show for it, and how many direct readers stage 0 would then have.

**Table 87.2.** Declared and actual reads of the results table

| Program | Documents say it reads | Code shows it reads | Gap |
| --- | --- | --- | --- |
| Report cards | results | results | none |
| Transcripts | results | results | none |
| Fees report | fees | fees and results | hidden read of results |

The stages of the move are set out in Table 87.3.

**Table 87.3.** The three stages: current picture, target picture and the checks at each step

| Stage | Who reads the table directly | Recorded behaviours kept | Undo by |
| --- | --- | --- | --- |
| 0, current | Report cards, transcripts, fees report | 5 of 5 | Nothing to undo |
| 1, interface | Fees report | 5 of 5 | Point the two programs back at the table |
| 2, target | Nobody | 5 of 5 | Keep the table until the new store has run for a period, then retire it |

## 87.5 Trade-offs in practice: Safe moves cost time, fast ones cost nerve

- *Parallel run or big bang.* A parallel run catches differences before users do and costs two systems at once. A big bang is cheap and puts every user at risk at once. Use it only for a small, low-risk change. Choose a parallel run when a wrong answer would reach users or money; choose a big bang only for a change you can reverse in minutes.
- *Poll or capture.* Polling is simple and is enough when a late or merged view does not matter. Capture is exact and needs the log.
- *Change the old program or leave it alone.* An outbox needs a change to code you do not trust. Capture reads from outside.
- *Few big stages or many small ones.* Small stages are easier to test and undo and take longer. Choose the size you can undo. Choose small stages when the data is shared by many programs; choose one stage only for a table with a single reader.
- *Record behaviour first or fix first.* A bug you find while recording is tempting to fix at once. Record it, and fix it as a separate change, so that a failing check always means that something moved.

## 87.6 Common mistakes: Five ways to break what you could not see

- *Trusting the documents.* They say what was meant. The code says what happens.
- *Changing before recording.* Without a recorded behaviour, nobody can say what the change altered.
- *Moving everything at once.* A failure then has no obvious cause and no way back.
- *Recording the answers from the new code.* The expected values must come from the old data and by hand, or the test proves nothing ([Chapter 84](ch:84)).
- *Forgetting the quiet readers.* A monthly job that reads the table is found only by reading the code, or on the day it fails. A partner querying the tables directly is one; give it an API instead ([Chapter 6](ch:6)).

## 87.7 The lab: Map, record, move, and send events safely

*Goal.* Build the coupling map, find the hidden dependency, check the five recorded behaviours at each of three stages, deliver events through an outbox despite failures, and compare polling with change capture.

*Setup.* Python 3.11 or later, standard library only. The lab is `labs/ch87_legacy_change/legacy_change.py`; run it from the repository root with `python -m labs.ch87_legacy_change.legacy_change`. It makes no network call and prints the same output on every run.

*Options.* `--stage 1` checks the five behaviours at one stage (0, 1 or 2). `--events 3 --fail 2` sends three events through the outbox with the first send of event 2 failing, and `--no-duplicates` stops the network repeating deliveries. `--changes 3` makes one row change three times and compares polling with capture. `--both no --risk low --users 20` asks for a move strategy. With no option the lab prints the full comparison.

*Steps.*

1. Run the command above and read the coupling map, the hidden dependency and the three stages.
2. Run it with `--stage 1` and read which program still reads the table directly.
3. Run it with `--changes 3` and compare what polling and capture see.
4. Run it with `--both no --risk low --users 20` and read the strategy.
5. Answer the exercises, then draw the coupling map of a system you know.

*Results to expect (from the lab).*

```text
results: read by fees_report, report_cards, transcripts; written by marks_entry
hidden dependencies: [('fees_report', 'results')]
0 | 5/5 | 3
1 | 5/5 | 1
2 | 5/5 | 0
outbox with two failed sends and duplicate deliveries: {'delivered': [1, 2, 3, 4, 5], 'pending': 0}
polling sees: [('a', 2)] | change capture sees: [('a', 1), ('a', 2)]
strategy for a school of 30 users, high risk, cannot run both: pilot
```

Every stage keeps all five recorded behaviours, as Table 87.4 shows.

**Table 87.4.** Test results at each stage of the migration

| Stage | Behaviours kept | Direct readers of the table |
| --- | --- | --- |
| 0 | 5 of 5 | 3 |
| 1 | 5 of 5 | 1 |
| 2 | 5 of 5 | 0 |

The outbox delivers each of five events once, although two sends fail and the network repeats deliveries, because a failed event stays pending and the consumer ignores a repeat. A row and its event are saved together or not at all. The lab's data is six rows and four programs, so it shows the method and does not show how long a real move takes.

*When your result differs.* The lab has no random part, so the output must match exactly. If it differs, check that you ran it from the repository root; if only the outbox line differs, check that `--events`, `--fail` and `--no-duplicates` are as in the example.

*Limits of the lab.* The system is six rows and four programs held in memory. A real legacy system has years of data, programs nobody remembers and no recorded behaviour.

## 87.8 Exercises and review questions: Recall the terms, map the reads, run the lab

The answers are under Chapter 87 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What is a hidden dependency, and how is one found?
2. What is a characterisation test, and why are its expected values worked out by hand?
3. Name the three ways to get data out of an old system.

*Apply*

4. A job reads a table that the documents do not list it as reading. What do you do before moving the table, and what is the first of the stages, small enough to test and to undo?
5. A row changes twice between two polls. What does polling see, and what does change capture see?
6. A school of 20 users, low risk, cannot run both systems. Which strategy, and why not a parallel run?

*Extend the lab*

7. Run `python -m labs.ch87_legacy_change.legacy_change --stage 1`. What does it print?
8. Run it with `--events 3 --fail 2 --no-duplicates`. What is delivered?
9. Run it with `--changes 3`. What does polling see?

*Diagnose*

10. A team puts an interface in front of the table, moves the data behind it, then moves the readers one at a time, and runs the characterisation tests once at the end. Find the error.

*Interview question*

11. "We must move our old database behind a new service, and nobody knows what reads it. Where do you start?"

*Write your own*

12. Pick a register, price list or spreadsheet that several people around you depend on. Watch who really reads it and compare that with who is meant to. Plan its replacement in three stages, with three recorded answers to check at each stage.

## 87.9 Design record: A migration plan with its recorded behaviour

The artefact here is a migration plan: the coupling map, the recorded behaviours, the stages with their checks and way back, the method for getting data out, and what is not known (template in Appendix A). Table 87.5 fills one for the results table.

**Table 87.5.** Migration plan for the results table

| Part | Entry | Check |
| --- | --- | --- |
| Coupling map | One writer, three readers | Built from the code, not the documents |
| Hidden dependency | Fees report reads results | Planted gap, found by comparison |
| Recorded behaviour | Five answers worked out by hand | Pass at every stage |
| Stages | Three, each with a way back | Table 87.3 |
| Data out | Outbox for programs you can change, change capture for the rest | Table 87.1 |
| Strategy | Pilot (30 users, high risk, cannot run both) | Lab's strategy function |
| Not known | Monthly and yearly jobs, real data volume | Listed, not hidden |

The entries are choices for this example, not rules.

## 87.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Real systems have jobs that run monthly or yearly, reports that someone reads once a term, and programs that nobody remembers. Teams find them by logging every access to the old table for a full business cycle before the move. Change capture needs a database that exposes its log and permission to read it. A migration usually keeps the old store read-only and in place for a period, so there is a way back. Data volume changes the plan: a copy that takes minutes in a test can take days in production.

*Review checklist.*

- Was the coupling map built from the code, and compared with the documents?
- Are the recorded behaviours worked out from the old data, not from the new code?
- Does each stage leave the system working, with a way back?
- Is the way to get data out chosen on purpose, with its weakness named?
- Is there a period for which the old store is kept?
- Does the plan list what was not known?

*Failure stories.* In the lab, the fees report reads the results table without the documents saying so, and a move that followed the documents would have broken it (from the lab, not an outside incident).

*Further reading.* Carter on staged migration and source of record, treated as ideas only. Bellemare on outbox, change capture and duplicate handling in event-driven systems.

## 87.11 Summary: Map from the code, pin the behaviour, move in stages

- Build the coupling map from what the code does and compare it with the documents.
- Record today's behaviour as checks before you change anything.
- Move in stages that can each be tested and undone.
- Pick polling, capture or an outbox for the data, and name the weakness of the choice.
- Record what was not known.
