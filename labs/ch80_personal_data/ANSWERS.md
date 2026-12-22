# Chapter 80 answer key

| Row | Rule | Result |
|---|---|---|
| r1 visit, created 2025-01-10, 707 days old, limit 365 | expired | removed |
| r2 visit, subject erased | erased | removed |
| r3 invoice, subject erased | legal retention | kept; name set to None, amount 5000 kept; the row goes too once its 2,555 days are over |
| r4 visit, 17 days old | within retention | kept |

Before: 4 rows. After: 2 kept, 2 removed. The log holds row ids and reasons only; the scan finds no personal data. A row with the field `shoe_size` is reported because the inventory does not list it.

## Exercises

1. Erasure removes the data so the system can no longer use it. Anonymisation keeps the row but removes what identifies the person, and it counts only if the rest cannot be matched back to them.
2. A field value in a log becomes a second copy that no retention job reaches. An identifier and a reason are enough to audit the job.
3. Consent can be withdrawn. When it is, the lawful basis is gone, so the system must stop using the data and erase it unless another basis applies.
4. Tell Grace that her visit row and phone number were erased, that her invoice was kept for the seven-year tax rule with her name removed, and name the rule.
5. The inventory must list the export and its copy of the data, with a period and a steward. Tell the steward, and apply the same erasure to the spreadsheet. Name the law for your country from Table 80.2 (for Uganda, the Data Protection and Privacy Act, 2019) and check the official text and the regulator's page for the as-of date, because the book's table was listed from notes and not checked against the gazette.
6. `--visit-days 800` keeps r1: it is 707 days old, within 800. The result is 3 kept and 1 removed (r2, erased).
7. `--erase u1,u2,u3,u4` removes r1, r2 and r4 as erased and keeps r3 under the legal retention rule with its name removed: 1 kept, 3 removed.
8. The test adds a row with `shoe_size` and expects `[("r9", "shoe_size")]`. Either add the field to the inventory with a purpose and a period, or stop collecting it. Minimisation favours stopping.
9. A hash of a phone number can be rebuilt by hashing every possible number and matching, and the same number always gives the same hash, so rows can still be linked to a person. That is pseudonymised data, still personal. Remove the field, or generalise it so that no one can be singled out.
10. Delete the account and the personal fields no rule requires; keep the invoices for the tax period with the name removed where the law allows; tell the customer what was removed, what was kept and why. Ask a lawyer where the rule is unclear.

## Write your own

11. A good answer contains: (a) one row for each field, with purpose, place, period and steward; (b) at least one field struck out, or a reason why none was; (c) a reply that says what goes, what stays and which rule keeps it.

   *Sample, a nursery school admission form.* It has 9 fields. Two, the parent's religion and employer, have no stated purpose and are struck out, which leaves 7. The emergency phone number is kept until 30 days after the child leaves, and the head teacher is its steward. The reply says that the phone number and health note are erased and the fee receipts are kept for the period the tax rule sets.

   *Common mistake:* listing the form and forgetting its copies, such as the class list on a teacher's phone.
