---
title: "Personal data and the law"
description: "A clinic cannot say what it holds or when it will let go. Make an inventory, set the limits, handle a request and name the duties, then test it in a lab."
chapter: 80
part: 8
needs: [12, 79]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-22
---

*Needs: [Chapter 79](ch:79) (a mark, a code or a log is an asset behind a boundary) and [Chapter 12](ch:12) (a database keeps rows you can find and remove). You will meet: personal data, data subject, consent, minimisation, retention, erasure, data steward, data quality dimension. Time: about 1.5 hours to read, 1 hour for the lab.*

![In a small clinic office a clerk sits at a desk and holds up an open notebook and reads it with a worried face. A tall pile of papers stands beside the notebook and a drawer of the filing cabinet behind is still open. A patient sits by the desk and waits.](../images/ch80-opening.svg)

**Opening picture.** The patient has asked the clinic to delete everything about them. The clerk looked in three places and cannot say if there is a fourth.

## 80.1 The problem: A clinic cannot say what it holds or when it will let go

A small clinic keeps visit notes, phone numbers and invoices. A patient writes: "Please delete everything you hold about me." The clinic does not know where the phone number is stored. It is in the visit table, in a nightly export, in a spreadsheet the receptionist made and in the log files. The invoice must stay because the tax rules say so. The question this chapter answers is: how do you design a system so that you know what personal data it holds, why, for how long and what to do when someone asks you to remove it?

## 80.2 Learning goals: Make an inventory, set the limits, handle a request and name the duties

By the end of this chapter you will be able to:

- make a data inventory that says what personal data a system holds, why, where and for how long;
- apply collection limits, consent, minimisation and retention to a design;
- explain how to handle an access request and a deletion request, and why some data must remain;
- keep personal data out of logs, prompts and exports;
- name the data-protection law in Uganda, Kenya, Tanzania and Rwanda, and say when to ask a lawyer.

## 80.3 Core ideas: Know what you hold, keep as little as you can and let go on time

Think of a filing cabinet with a label on every drawer. The label says what is in the drawer, why it is kept and the date it will be shredded. A system with no labels keeps everything for ever, and nobody can tell what is safe to throw away.

**Personal data.** Any information about a person who can be identified from it, alone or with other data. A name is personal data. So is a phone number, a visit note that names the patient and a device identifier that points to one person. Data with the person removed for good is not personal data. Data that only hides the name but can be matched back is.

**Data subject.** The person the data is about. The clinic's patient is the data subject. The clinic, which decides why the data is held, owes the subject a set of duties. Laws often call the clinic the controller; this book says the owner of the data and names the duties.

**Consent.** A person's free, informed and specific agreement to a use of their data, given by a clear act and as easy to withdraw as to give. Consent is one reason to hold data. A law, a contract or a duty to protect life can be another. Do not ask for consent when the law already requires you to keep the record, because the person cannot then take it back.

**Minimisation.** Collect only what the stated purpose needs. If the clinic does not need a patient's religion to book a visit, it does not ask. Data you never collected cannot leak, be requested or expire.

**Retention.** How long a kind of record is kept, and the reason for that period. A retention rule has a start, a length and an action at the end: erase, anonymise or archive.

**Erasure.** Removing a person's data on their request, or when the purpose has ended, so that the system can no longer use it. Erasure has limits. A rule that says an invoice must be kept for seven years outranks a request to remove it, so the clinic keeps the invoice and removes the fields it does not need.

**Data steward.** The named person responsible for one set of data: what it holds, who may use it, how long it is kept and how its quality is checked. A drawer with no steward is a drawer nobody empties.

**Data quality dimension.** One way to say how good a set of data is. Common ones are accuracy (it matches the real person), completeness (nothing needed is missing), timeliness (it is current enough) and consistency (two copies do not disagree). A steward picks the dimensions that matter and checks them on a schedule.

Start with the inventory. Table 80.1 lists, for a clinic, each personal field with its purpose, place and retention period.

**Table 80.1.** Data inventory for a clinic system

| Field | Purpose | Where it lives | Kept for | Steward |
| --- | --- | --- | --- | --- |
| Patient name | Identify the patient at a visit | Visit table, invoice table | Visit: 365 days. Invoice: 2,555 days | Clinic manager |
| Phone number | Send an appointment reminder | Visit table | 365 days | Clinic manager |
| Visit note | Record the care given | Visit table | 365 days | Clinical lead |
| Invoice amount | Show what was charged, for tax | Invoice table | 2,555 days (seven years) | Finance officer |

Each country in the region has a law with these ideas in it. Table 80.2 names them. The table is a pointer, not advice: laws change, so check the official text and the regulator's own page, and ask a lawyer before you act on a particular case.

**Table 80.2.** Data-protection laws in four East African countries, with source and as-of date

| Country | Law | Regulator | As of |
| --- | --- | --- | --- |
| Uganda | Data Protection and Privacy Act, 2019 | Personal Data Protection Office | 22 December 2026 |
| Kenya | Data Protection Act, 2019 | Office of the Data Protection Commissioner | 22 December 2026 |
| Tanzania | Personal Data Protection Act, 2022 | Personal Data Protection Commission | 22 December 2026 |
| Rwanda | Law No 058/2021 of 13 October 2021 on the protection of personal data and privacy | National Cyber Security Authority | 22 December 2026 |

The names were checked against published copies and legal summaries of the four laws on the date shown; the laws themselves were not read for this edition. Later revised editions may give an Act a chapter number as well. The four laws share ideas. Data needs a lawful basis, a stated purpose and a limit on how long it is kept, and no more is collected than the purpose needs. The data subject may see and correct their data, and a breach must be reported. They differ in the details, such as the time allowed to answer a request or to report a breach. This book states no period or penalty, because each belongs to the primary text and the date you read it. Look it up there.

*Takeaway.* Label every personal field with its purpose, place, keep period and steward, collect only what the purpose needs, and erase on time while keeping what the law requires.

## 80.4 Worked example: Fill the clinic's inventory and answer one erasure request

A patient, Grace, asks the clinic to erase her data. Work through it in order.

1. *Find every place.* Use Table 80.1. Grace's name is in the visit table and in the invoice table. Her phone number is in the visit table. Look also in the places the inventory does not name: exports, logs, a spreadsheet. Anything the inventory misses is data nobody can erase.
2. *Ask what the law requires.* In this example a tax rule keeps the invoice for seven years; check the rule where you work. The visit row has no such rule.
3. *Decide each row.* Erase Grace's visit row. Keep her invoice and remove her name from it, because the amount is what the tax rule needs and the name is not.
4. *Write the reason down.* Log the row identifier and the reason, such as "erased" or "kept: legal retention". Never log the name or the phone number.
5. *Tell Grace.* Say what was removed and what was kept, and cite the rule that required it.

Figure 80.1 draws the whole life of Grace's data, from collection to erasure. The five steps above happen inside its step 4.

![Four numbered steps run left to right: collect Grace's name, phone and note; use them for the stated purpose; keep the record for a stated period; decide, when Grace asks for erasure. The decision splits into two rows. The visit row, kept 365 days, is erased whole and the log says erased. The invoice, kept 7 years for tax, loses the name and keeps the amount, and the log says kept: legal retention. The log never holds the name or the phone number.](../images/ch80-figure-80-1.svg)

**Figure 80.1.** Data has a life: collected, used, kept, then erased or archived with a reason. The same request to erase ends in two ways, because the invoice has a legal reason to stay and the visit does not. Source: section 80.4.

The same life applies to a copy. A copy in an export or a backup follows the same retention rule, and the steward must know it exists.

*Steps to check the invoice decision.*

1. Take the invoice's retention period, 2,555 days, and divide by 365: 7 years.
2. Compare with the visit row, 365 days, which is 1 year.
3. The invoice is held 7 times as long, so Grace's erasure request cannot remove it; it removes only her name.

*Try it with.* A second patient, Daniel, asks for erasure 400 days after his visit. Say whether his visit row has already expired, and whether his invoice is kept.

## 80.5 Trade-offs in practice: Keep enough to serve, and no more

- *Collect more or collect less.* A new field might be useful one day. Each field is also a duty to protect, find and remove. Collect for a stated purpose today. Collect less when a field has no use you can name; choose to collect it only when a stated purpose needs it now.
- *Keep for long or short.* A long period helps analysis and disputes. It also lengthens the time an attacker can find old data. Choose the shortest period that meets the purpose and any rule. Keep data for a short period when no rule sets one; choose a longer one only when a law or a dispute window requires it.
- *Erase or anonymise.* Removing the person's fields keeps the row for counting. It works only if the remaining fields cannot identify the person. A rare diagnosis with a date and a village can do so.
- *Backups.* A backup cannot be edited row by row. Set a backup life shorter than the retention period, and re-apply the erasure when a backup is restored.
- *Ask or rely on another basis.* Consent can be withdrawn, so a system that depends on it must stop using the data when it is. If another basis applies, do not call it consent.

## 80.6 Common mistakes: Five ways a design loses track of personal data

- *No inventory.* You cannot erase, protect or report on data you cannot list. Write the inventory before the first release.
- *Personal data in logs.* A log line that holds a name or a phone number becomes a second copy no retention job reaches. Log an identifier and a reason.
- *Personal data in prompts and exports.* A prompt sent to a language model or a file sent to a partner leaves your control. Send the fewest fields, and record what was sent.
- *Keep for ever by default.* No end date means no shredding. Every kind of record needs a period and an action at its end.
- *Treating the law as a technical detail.* The four laws set duties that a design must meet. This book teaches the common ideas. It is not legal advice, so ask a lawyer about your own case.

## 80.7 The lab: Run a retention and erasure job and prove what remains

*Goal.* Remove what has expired or been erased, keep what a rule requires, and prove that the log holds no personal data.

*Setup.* Python 3.11 or later, standard library only. The lab is `labs/ch80_personal_data/retention.py`; run it from the repository root with `python -m labs.ch80_personal_data.retention`. It works on four rows in memory and makes no network call. The date is fixed at 18 December 2026 so the output is the same every time.

*Options.* `--today 2027-06-01` sets the date the job runs. `--erase u1,u4` names the subjects who asked for erasure (default `u2,u3`). `--visit-days 800` sets how many days a visit row is kept (default 365).

*Steps.*

1. Run the command above and read the counts and one line per row.
2. Find the row kept for a legal reason and see which field was removed from it.
3. Read the line that says whether personal data was found in the log.
4. Read `unlisted_fields` and see how a field missing from the inventory is reported.
5. On paper, name the data-protection law and the regulator for your country from Table 80.2, and note the as-of date and where you would check the official text.
6. Answer the exercises, then fill the inventory for a system of your own.

*Results to expect (from the lab).*

```text
before: 4 rows; after: 2 kept, 2 removed
r1 expired
r2 erased
r3 kept: legal retention (personal fields removed)
r4 kept: within retention
personal data found in log: none
unlisted fields: none
```

The rows and what happened to each are set out in Table 80.3.

**Table 80.3.** Rows before and after the retention and erasure job

| Row | What it is | Rule | Result |
| --- | --- | --- | --- |
| r1 | Visit, 707 days old | Limit 365 days | Removed: expired |
| r2 | Visit, subject asked for erasure | Erasure request | Removed: erased |
| r3 | Invoice, subject asked for erasure | Seven-year tax rule | Kept; name removed, amount 5,000 kept |
| r4 | Visit, 17 days old | Within 365 days | Kept |

The two requests in the lab come from two people, one with a visit row and one with an invoice, so each row shows one half of Grace's case. The job never changes its input rows: it returns new lists and a report. The log scan looks for every field value and for any ten-digit number that looks like a phone number. A passing scan shows that this log is clean today. It does not show that every log, export and prompt in a real system is.

*When your result differs.* The lab has no random part and the date is fixed, so the lines must match exactly. If they differ, check that you used the default `--today`, `--erase` and `--visit-days`; if only r1 differs, check that its age is still 707 days.

## 80.8 Exercises and review questions: Recall the terms, run the job, change a rule

The answers are under Chapter 80 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What is the difference between erasure and anonymisation?
2. Why does the lab log a row identifier and a reason, and never a field value?
3. Why must a system that relies on consent be able to stop using the data when consent is withdrawn?

*Apply*

4. Grace's invoice is kept and her visit row is removed. What would you tell her?
5. A nightly export copies the visit table to a spreadsheet. Which part of the inventory must change, and who is told? Also name the data-protection law of the country you work in, and say what you would check before relying on this book's table of laws.

*Extend the lab*

6. Run `python -m labs.ch80_personal_data.retention --visit-days 800`. What happens to row r1, and why?
7. Run it with `--erase u1,u2,u3,u4`. Which rows remain, and which rule keeps them?
8. Add a row with a field `shoe_size`. Write the test first, then decide whether to add the field to the inventory or stop collecting it.

*Diagnose*

9. A team replaces each phone number with a hash of the number and calls the visit table anonymous. Find the error.

*Interview question*

10. "A customer asks us to delete their account, but finance says we must keep the invoices. What do we delete, what do we keep and what do we tell the customer?"

*Write your own*

11. Pick one form your school, clinic or club fills in about people. List each field with its purpose, place, period and steward, strike out any field with no purpose, and draft the reply to one person who asks to be erased.

## 80.9 Design record: A retention schedule with a steward and an erasure rule

The artefact here is a retention schedule: for each kind of record, its purpose, period, steward and what happens on an erasure request (template in Appendix A). Table 80.4 fills one for the clinic.

**Table 80.4.** Retention schedule for the clinic

| Record | Purpose | Kept for | Steward | At end of period | On an erasure request |
| --- | --- | --- | --- | --- | --- |
| Visit | Record the care given | 365 days | Clinical lead | Erase | Erase the whole row |
| Invoice | Show the charge, for tax | 2,555 days | Finance officer | Erase | Keep the row; remove the name |
| Log line | Show what the job did | 90 days | Platform lead | Erase | Holds no personal data, so nothing to remove |
| Export | Monthly report for the manager | 30 days | Clinic manager | Erase | Erase the subject's rows |

The log period of 90 days and the export period of 30 days are choices made for this example, not figures from any law. The steward in each row is the person who answers for the period and who is asked first when the rule must change.

## 80.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* A real system holds the same data in more places than the inventory says: caches, search indexes, analytics and backups. Run the inventory as a review, not a one-off, and treat a new data store as a change that needs the steward's approval. Many laws set a time limit for answering a request and a duty to report a breach to the regulator; find those in the primary text and put the dates in the runbook. Where one product serves several countries, work to the strictest rule, or keep the data in the country that requires it, and ask a lawyer which applies. Keep a decision record for each retention period ([Chapter 78](ch:78)) so the reason survives staff changes.

*Review checklist.*

- Is every personal field in an inventory with a purpose, a place, a period and a steward?
- Does each kind of record have an action at the end of its period?
- Can you find and remove one person's data in every copy, including exports and backups?
- Does a log hold identifiers and reasons, and never field values?
- Are prompts and exports limited to the fields they need?
- Is each country's law named, with the date you checked it and a lawyer's name for questions?

*Failure stories.* In the lab, a log line that holds a name is found by the scan, and a field that nobody listed is reported only because the inventory exists to compare with. Without the inventory and the scan, both would pass unseen (from the lab, not an outside incident).

*Further reading.* Carter on separating the system of record from its copies; Taulli and others on data stewardship and data quality dimensions; and Rawat and Pathak on keeping personal data out of prompts and logs.

## 80.11 Summary: List it, limit it, erase it on time and log no values

- Make an inventory of personal data with a purpose, a place, a period and a steward for each field.
- Collect only what the purpose needs, and give every record an end date and an action.
- On an erasure request, remove what you may and keep what a rule requires, and say which is which.
- Keep personal data out of logs, prompts and exports, and test that it stays out.
- Name the law in each country you serve, check the primary text and ask a lawyer about your case.
