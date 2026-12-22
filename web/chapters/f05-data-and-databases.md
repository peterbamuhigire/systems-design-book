---
title: "Data and databases"
description: "A savings group cannot say who has paid the least. Describe the tables, ask questions in SQL and keep money whole, then test it in a lab you run yourself."
chapter: F5
part: 0
needs: [F1, F4]
read_minutes: 120
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter F1](ch:F1) (a system has parts and flows); [Chapter F4](ch:F4) (a client asks a server). You will meet: table, row, column, primary key, foreign key, SQL, query, join, transaction, minor unit. Time: about 2 hours to read, 1 hour for the lab.*

![Six people are gathered round a table outdoors, near a mango tree. At the left the treasurer, an older woman, writes in a large open ledger. One of the five members points at the page while the others watch and wait.](../images/chf05-opening.svg)

**Opening picture.** Every deposit is in the book, a page for each member. Yet asking who has paid the least means adding up five pages by hand.

## F5.1 The problem: A savings group cannot say who has paid the least

A chama is a savings group. Five members each put money in every week. The treasurer keeps a paper ledger, a page for each member and a line for each deposit. At the end of the month, the group asks who has paid the least. The treasurer adds up five pages by hand and makes a mistake on the third.

A computer does that sum in an instant, if the data is stored in a form that it can search. A second problem is worse. When a member moves money to another member, the treasurer writes a line on one page and a line on another. If the treasurer is called away between the two lines, the ledger is wrong: money has left one page and not reached the other.

How should the treasurer's pages be stored so that the group's question has an exact answer? And how can the two-line change be made to happen in full or not at all?

## F5.2 Learning goals: Describe the tables, ask questions in SQL and keep money whole

By the end of this chapter you will be able to:

- Describe a table, a row, a column and a key.
- Write SELECT, INSERT and UPDATE statements, and join two tables, in a small SQLite database.
- Explain a transaction and say what goes wrong without one.
- Say why money is stored as whole numbers in minor units and never as a decimal fraction.

## F5.3 Core ideas: Tables hold rows, keys join them and a transaction keeps changes whole

**Database table.** A set of records of one kind, laid out as a grid. The savings group has a table of members and a table of deposits. The paper ledger had one page for each member. The database holds all the pages in two grids.

**Row.** One record in a table: one member, or one deposit.

**Column.** One named kind of fact that every row holds, such as `name` or `amount_minor`. Each row runs across the grid and each column runs down it.

**Primary key.** A column whose value is different in every row, so that it names one row and no other. The members table gives each member an `id`. Names can repeat in the world, and ids cannot.

**Foreign key.** A column that holds the primary key of a row in another table. Each deposit has a `member_id` that points to one member. The deposit does not repeat the member's name. It points to it. Figure F5.1 shows the two tables and the pointer between them.

![Two small tables. Deposits, on the left, has three rows with id, week, amount_minor and member_id. Members, on the right, has two rows with id and name. Arrows run from member_id 1 in two of the deposit rows to the member with id 1, amina, and from member_id 2 to the member with id 2, juma. id is the primary key of each table and member_id is a foreign key. The rows are three of the twenty in the lab.](../images/chf05-figure-5-1.svg)

**Figure F5.1.** Members and deposits: two tables joined by a key. Each arrow starts at a member_id and ends at the one row whose id it repeats. Source: section F5.3.

**Source of record.** The one place whose value wins when two copies disagree. A school holds a pupil's fee balance, and the bank holds a copy from the last payment file. If they differ, the school's ledger is the source of record and the bank's copy is a copy. "One source of truth" is a goal that you work towards, not a fact: copies are made all the time, so name the source of record and check the copies against it ([Chapter 81](ch:81)).

**SQL.** The Structured Query Language, the language that nearly every database speaks. You describe the result that you want and the database works out how to get it. The four statements to learn first are `SELECT` to read, `INSERT` to add a row, `UPDATE` to change a row and `DELETE` to remove one. Here are two of them. The first adds a member, and the second corrects the name of that member only, because `where` picks the rows to change:

```text
insert into members (id, name) values (6, 'sarah')
update members set name = 'sara' where id = 6
```

**Query.** One question put to a database in SQL. This query counts the members:

```text
select count(*) from members
```

This one finds how much each member has paid, smallest first:

```text
select m.name, sum(d.amount_minor)
from members m join deposits d on d.member_id = m.id
group by m.id order by 2
```

The letters `m` and `d` are short names for the two tables. `group by m.id` makes one total for each member, even if two share a name, and `order by 2` sorts by the second column of the result, which is the total.

**Join.** A query step that pairs each row of one table with the matching rows of another, by comparing a foreign key with a primary key. The second query above joins members to deposits so that a name can sit beside its amounts. Without the join the deposits would show only `member_id` numbers.

**Transaction.** A group of changes that the database treats as one: either every change happens or none does. To move 1,000 from amina to juma, the database subtracts 1,000 from amina and adds 1,000 to juma. If a power cut or an error falls between the two, a transaction undoes the first change. This is called a rollback. Without a transaction the money would leave amina and never reach juma. Figure F5.2 shows the same transfer with and without a transaction. [Chapter 4](ch:4) defines transactions in full, with the four properties that make them safe.

![Two panels show the same transfer of 1,000 from amina to juma, with a crash between its two updates. Both start with amina at 5,000 and juma at 2,000. Without a transaction, amina is left at 4,000 and juma at 2,000, so 1,000 has vanished. With a transaction, the database rolls back and the balances are 5,000 and 2,000 again. The balances are examples.](../images/chf05-figure-5-2.svg)

**Figure F5.2.** A transfer inside and outside a transaction. Compare the totals after the crash: 1,000 is missing on the left and nothing is missing on the right. The balances are examples. Source: section F5.3.

**Minor unit.** The smallest whole piece of a currency, such as the cent or the shilling. The book stores every amount of money as a whole number of minor units. An amount of 1,200.00 is stored as 120000 if the minor unit is one hundredth. A decimal fraction cannot hold every amount exactly, because a computer stores it in binary. In a fraction, 0.1 plus 0.2 does not equal 0.3 exactly, and tiny errors add up in a ledger. Whole numbers have no such error.

*Takeaway.* Keep each fact once, join tables by key, store money as whole minor units, and change money only inside a transaction.

## F5.4 Worked example: Six questions about five members

The group has five members and four weeks of deposits. Every amount is in minor units. The table of deposits holds twenty rows, and a member who missed a week has a deposit of 0.

You will find the six questions, the query that asks each one and its result in Table F5.1. The lab runs every query against the same fixed data, so you can check each by hand from `DEPOSITS` at the top of `savings.py`.

**Table F5.1.** Result of the savings-group queries

| Question | What the query does | Result |
| --- | --- | --- |
| How many members are there? | Counts the rows in `members` | 5 |
| What did the group collect in total? | Sums every `amount_minor` | 270000 |
| Who has paid least in total? | Joins, sums for each member, sorts | okello, 20000 |
| Who missed a week? | Joins and keeps deposits of 0 | juma, neema |
| What was the total of week 4? | Sums the deposits where `week` is 4 | 55000 |
| Who paid more than 70,000, largest first? | Joins, sums, filters and sorts | zawadi 100000, amina 80000 |

Check two by hand:

1. *Okello.* Paid 5,000 in each of four weeks, which is 20,000 in all, and nobody else paid less.
2. *Zawadi.* Paid 30,000, 25,000, 20,000 and 25,000, which is 100,000.

Now the transfers. A third table, `accounts`, holds the balance of each member, which starts as the total of their deposits. The lab tries two that must fail. The first moves more than amina has, and a rule on the `accounts` table, that a balance cannot go below zero, refuses it. The second moves 1,000 and then simulates a power cut after the first update. Both are rolled back, so the balances afterwards are the balances before. An amount that is zero, negative or not a whole number is refused before anything starts. A third transfer of 1,000, which is allowed, takes amina from 80000 to 79000 and juma from 25000 to 26000.

*Try it with.* Move 5,000 from juma to amina after the good transfer. Work out both balances by hand first. Then add `transfer(conn, "juma", "amina", 5000)` and `print(balances(conn))` in `main` of `savings.py`, just before `conn.close()`, and run it.

## F5.5 Trade-offs: A database buys correct answers and costs a little effort

- *Store data in a database.* You gain: Exact answers to new questions, and safe changes. You pay: You must plan tables and learn SQL. Choose this when the case is: data that people will ask many questions about.
- *Store data in a spreadsheet or a file.* You gain: Nothing to set up. You pay: Two people editing at once can overwrite each other, and a crash can lose the file. Choose this when the case is: small, single-user lists.
- *Split data into many linked tables.* You gain: Each fact is written once, so it cannot disagree with itself. You pay: Queries need joins. Choose this when the case is: data with a clear owner for each fact.
- *Keep everything in one wide table.* You gain: No joins. You pay: The same fact repeats on many rows and drifts apart. Choose this when the case is: a quick report that you will throw away.
- *Use a transaction for every multi-step change.* You gain: No half-finished work. You pay: A little time to hold the change open. Choose this when the case is: any change of more than one row that must stay in step, especially money.

## F5.6 Common mistakes: Five ways to damage your data

- *Storing money as a decimal fraction.* The symptom is a total that is off by a tiny amount. The fix is to store whole numbers in minor units.
- *Making two changes with no transaction.* The symptom is money that leaves one account and never arrives. The fix is to wrap both changes in a transaction.
- *Using a name as the key.* The symptom is two members who share a name and a total that mixes them. The fix is to use a numeric `id` as the primary key and to group and search by it.
- *Joining on the wrong column.* The symptom is a result with far too many rows. The fix is to join the foreign key to the primary key and check the row count.
- *Building a query by pasting user text into it.* The symptom is a query that does what an attacker typed. The fix is to pass values as parameters, as the lab does with the `?` marker.

## F5.7 The lab: Build the group's database and roll back a failed transfer

*Goal.* Build the members and deposits database in SQLite, answer six questions in SQL and show that a failed transfer leaves both balances unchanged.

*Setup.* Python 3.11 or later, which includes SQLite. No extra packages, no internet. The code is `labs/f05_databases/savings.py`. The database lives in memory and disappears when the program ends, so the lab never changes a file.

*Steps.*

1. Run `python -m labs.f05_databases.savings`.
2. Read the six questions and the answer to each. Compare them with Table F5.1.
3. Read the first failed transfer. Find the rule that refused it.
4. Read the second failed transfer. Find the line that says it was rolled back.
5. Compare the balances before and after. Then read the balances after the good transfer.

*Results to expect.* The program prints the answers in Table F5.1, each in brackets, such as `[(5,)]` for the five members. It prints the balances before the transfers, then this:

```text
Transfer (more than she has) failed: refused: CHECK constraint failed: balance_minor >= 0
Transfer (power cut after debit) failed: rolled back: power cut between the two lines
Balances after the failed transfers (unchanged):
{'amina': 80000, 'juma': 25000, 'neema': 45000, 'okello': 20000, 'zawadi': 100000}
Balances after a good transfer of 1000:
{'amina': 79000, 'juma': 26000, 'neema': 45000, 'okello': 20000, 'zawadi': 100000}
```

*When your result differs.* The answers in Table F5.1 must match exactly, because the data is fixed. If a total differs, you may have changed the data or queried the wrong table. If a rolled-back transfer changes a balance, check that both updates sit inside one transaction.

*Limits of the lab.* SQLite keeps one file and serves one writer at a time. The lab cannot show locks between many users, a server that crashes mid-write or a table of millions of rows.

*Check your work.* You have finished the lab when you can answer yes to each:

- [ ] I can write the query that counts the members.
- [ ] I can say which query uses a join and why it needs one.
- [ ] I can say why the balances did not change after the power cut.
- [ ] I can say why every amount in the lab is a whole number.

## F5.8 Exercises: Recall the words, write a query, break a transfer

*Recall*

1. What is the difference between a primary key and a foreign key?
2. What does a rollback do?
3. Why does the book store money as whole numbers in minor units, such as 1,200.00 as 120000, and never as a decimal fraction?

*Apply*

4. Write a query that returns the name of every member, in alphabetical order. Then write one that sums the deposits of week 1.

*Extend*

5. Using the fixed data, work out by hand the total of week 2 and say which member has the largest week 2 deposit.
6. Describe what the ledger would show if the power cut in the second failed transfer had struck without a transaction. Give both balances.

*Write your own*

7. Take a paper list that you know, such as farm sales or library loans. Design two tables for it, with a primary key and a foreign key. Write three rows for each table and one query that joins them. Work out its result by hand.

The answers are under Chapter F5 in the free answers book, *Systems Design by Doing: Answers to the Questions*. Each states the answer, then the common wrong answer and why it is wrong.

## F5.9 Design record: A table design for the savings group

A **data model** (template in Appendix A) decides what each table may hold and which rules the database itself will enforce. The Rule column of Table F5.2 shows its worth in the lab. The attempt to move 10,000,000 out of a balance of 80,000 was refused by the last rule, with no check written in the program.

**Table F5.2.** Tables of the savings-group database

| Table | Columns | Key | Rule |
| --- | --- | --- | --- |
| `members` | `id`, `name` | `id` is the primary key | Every name is different, because the lab's transfer finds a member by name |
| `deposits` | `id`, `member_id`, `week`, `amount_minor` | `member_id` points to `members.id` | The amount is never negative |
| `accounts` | `member_id`, `balance_minor` | `member_id` is the primary key | The balance is never below zero |

For your own data, start with the Rule column: a library might write "one copy is out to one reader at a time". A real group must change the first row, because two members can be called Amina. Drop the rule about names, and give the transfer an `id` instead.

## F5.10 Notes for practitioners: Constraints, backups and accented names in production

Skippable on a first reading.

*Production realities.* Let the database enforce the rules, with keys and checks, rather than trusting every program that touches it. In a name such as "Zoë", the letter ë takes two bytes, so the name is longer in bytes than in letters. Use a database setting that stores text as UTF-8 ([Chapter F3](ch:F3)). Real databases are not erased when a program ends, so a backup is a duty, and a restore must be tested before the day you need it. [Chapter 12](ch:12) and [Chapter 4](ch:4) go further.

*Review checklist.*

- Does every table have a primary key?
- Does every link between tables use a foreign key?
- Is every amount of money a whole number in minor units?
- Is every change of more than one row inside a transaction?
- Are query values passed as parameters, never pasted into the text?
- Has a restore from backup been tested?

*Failure stories.* The two-line ledger is a teaching case. Chapter 4 cites a published study of web applications that kept such rules in their own code, where requests arriving together could break them.

*Further reading.* Chapter 4 on transactions, Chapter 12 on databases and [Chapter 22](ch:22) on indexing.

## F5.11 Summary: Keep each fact once, join by key and change money inside a transaction

- A table holds rows, and each row has the same columns.
- A primary key names one row, and a foreign key points to it.
- A query asks a question, and a join pairs rows from two tables.
- A transaction makes several changes happen together or not at all.
- Store money as whole numbers in minor units.
