# Chapter 82 answer key

Run `python -B -m labs.ch82_tenancy.tenancy`.

| Build | Isolation suite |
|---|---|
| Leaky | one failure, on the cache path: the key `pupil_list` has no school, so school B is served school A's pupils |
| Fixed | no failures; the key is `school_x:pupil_list` |

Query, job and export read with the tenant in the filter, so they do not leak. A limit of 3 stops the noisy school on its fourth call and leaves the quiet school untouched. Numbers run 1, 2, 3 for school A and 1, 2 for school B. For 500 customers at normal risk the advice is shared tables; a high-risk customer gets a separate database.
