# F5 answer key

The six queries and answers are in `QUESTIONS` in `savings.py` (a test runs each).

| Question | Answer |
|---|---|
| Members | 5 |
| Total collected | 270000 |
| Paid least | okello, 20000 |
| Missed a week | juma, neema |
| Week 4 total | 55000 |
| Over 70000, largest first | zawadi 100000, amina 80000 |

A transfer of more than the balance, or a crash after the debit, rolls back:
both balances stay as they were.

## Exercises in the chapter

Exercise 1: a primary key names one row in its own table. A foreign key holds the primary key
of a row in another table. Wrong answer: "a foreign key must be different in every row". Many
deposits point to one member.

Exercise 2: it undoes every change in the transaction, so the data is as it was before the
transaction began. Wrong answer: "it undoes the last statement only".

Exercise 3: a computer stores a decimal fraction in binary, so some amounts are not exact and
small errors add up. A whole number is exact. Wrong answer: "whole numbers are faster". The
reason is that they are right.

Exercise 4: `select name from members order by name` gives amina, juma, neema, okello, zawadi.
`select sum(amount_minor) from deposits where week = 1` gives 80000. Wrong answer: the second
query without `where`, which gives 270000.

Exercise 5: 20000 + 0 + 15000 + 5000 + 25000 = 65000. The largest is zawadi's, 25000. Wrong
answer: leaving out juma's row because it is 0. The row is there and adds nothing.

Exercise 6: amina 79000 and juma 25000. The 1,000 has left one account and not reached the
other, so the two balances add up to 1,000 too little. Wrong answer: "both balances are
unchanged", which is what the transaction gives.

*Try it with* in section F5.4: after the good transfer, juma goes from 26000 to 21000 and amina
from 79000 to 84000.

## Write your own

A good answer has a different primary key value in every row, a foreign key that matches a row
in the other table, amounts in whole minor units, and a result that agrees with the rows.

Sample: a farmer's sales.

| `customers.id` | `name` |
|---|---|
| 1 | amina |
| 2 | juma |
| 3 | neema |

| `sales.id` | `customer_id` | `amount_minor` |
|---|---|---|
| 1 | 1 | 3000 |
| 2 | 1 | 2000 |
| 3 | 2 | 4500 |

```
select c.name, sum(s.amount_minor)
from customers c join sales s on s.customer_id = c.id
group by c.name order by c.name
```

The result is amina 5000 and juma 4500. Neema has no sale, so the join leaves her out.

Common mistake: writing the customer's name in every sale instead of the id. One spelling
mistake then makes one customer look like two.
