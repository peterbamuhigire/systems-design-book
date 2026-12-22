# Chapter 87 answer key

Run `python -B -m labs.ch87_legacy_change.legacy_change`.

| Item | Result |
|---|---|
| Table `results` | written by `marks_entry`; read by `fees_report`, `report_cards`, `transcripts` |
| Planted hidden dependency | `fees_report` reads `results` but the documents say it does not |
| Characterisation (5 recorded behaviours) | 5/5 at stage 0, 1 and 2 |
| Direct readers of the table | 3 at stage 0, 1 at stage 1, 0 at stage 2 |
| Outbox | row and event saved together or not at all; 5 events delivered once each despite two failed sends and duplicate deliveries |
| Polling vs change capture | polling sees only the latest version of a row changed twice; capture sees both |
| Strategy | can run both: parallel run; small and low risk: big bang; large: phased; small and high risk: pilot |

## Chapter 87 exercises (template form)

1. A read or write the code makes and the documents do not mention. Compare what each program declares with what its code touches; the lab finds `fees_report` reading `results`.
2. A check that records what the system does now. Its expected values are worked out by hand from the data, so they do not depend on the code being changed.
3. Polling, change data capture and an outbox.
4. Add it to the coupling map, move it onto the interface with the others, and check the recorded behaviours before and after. The first stage is the smallest move that can be tested and undone, such as one reader switched to the interface.
5. Polling sees only the latest version, `[('a', 2)]`. Change capture sees both, `[('a', 1), ('a', 2)]`.
6. Big bang: it is small and low risk. A parallel run needs both systems at once, which the school cannot do.
7. `stage 1: 5 of 5 recorded behaviours kept; direct readers of the table: ['fees_report']`.
8. `outbox from --events: {'delivered': [1, 2, 3], 'pending': 0}`.
9. `polling sees: [('a', 3)] | change capture sees: [('a', 1), ('a', 2), ('a', 3)]`.
10. The tests were run once at the end. A staged migration must pass the characterisation tests at every stage, so that a break shows at the stage that caused it and that stage can be undone; the readers are moved before the data, and the tests stand between each move.
11. Trace what reads it from the code, and log access for a full business cycle; compare with the documents; record today's behaviour as checks; put an interface in front; move one reader at a time with the checks passing at each stage; keep the old store until the new one has run for a period.

## Write your own

12. A good answer contains: (a) the readers who are meant to use the record and the readers seen using it; (b) three answers taken from the old record before any change; (c) three stages, each with its check and its way back.

   *Sample, a school store's stock card.* The storekeeper and the bursar are meant to read it. Watching for a week shows that the cook reads it too, every Friday. Recorded answers: 14 bags of rice, 6 of beans and 3 of sugar on Monday. Direct readers of the card fall from 3 to 1 to 0 as the stages go on, and all three answers must agree at each stage. The card stays in its drawer for a term as the way back.

   *Common mistake:* asking only the storekeeper who reads the card, which misses the cook.
