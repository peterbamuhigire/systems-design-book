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
