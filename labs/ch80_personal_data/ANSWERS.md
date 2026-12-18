# Chapter 80 answer key

| Row | Rule | Result |
|---|---|---|
| r1 visit, created 2025-01-10, 702 days old, limit 365 | expired | removed |
| r2 visit, subject erased | erased | removed |
| r3 invoice, subject erased | legal retention | kept; name set to None, amount 5000 kept |
| r4 visit, 17 days old | within retention | kept |

Before: 4 rows. After: 2 kept, 2 removed. The log holds row ids and reasons only; the scan finds no personal data. A row with the field `shoe_size` is reported because the inventory does not list it.
