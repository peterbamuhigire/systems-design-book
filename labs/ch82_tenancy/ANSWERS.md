# Chapter 82 answer key

Run `python -B -m labs.ch82_tenancy.tenancy`.

| Build | Isolation suite |
|---|---|
| Leaky | one failure, on the cache path: the key `pupil_list` has no school, so school B is served school A's pupils |
| Fixed | no failures; the key is `school_x:pupil_list` |

Query, job and export read with the tenant in the filter, so they do not leak. A limit of 3 stops the noisy school on its fourth call and leaves the quiet school untouched. Numbers run 1, 2, 3 for school A and 1, 2 for school B. For 500 customers at normal risk the advice is shared tables; a high-risk customer gets a separate database.

## Exercises (Chapter 82 as written)

1. A tenant is one customer of the shared system, with its own users and data. Two tenants share the code and machines and must never share each other's data.
2. The cache key `pupil_list` has no tenant, so the first school to ask fills the entry and the next school is served that copy. The database filter never runs on a cache hit.
3. A noisy neighbour uses so much of a shared resource that the others slow down or fail. A limit for each tenant, counted apart, stops it.
4. The tenant is handed in with the work, for example as the school identifier each night's task is created with. A job with no tenant should fail and log the job, never read every school's rows.
5. The user can change the value to another school's name and download that school's data. Take the tenant from the signed-in session, never from a value in the request.
6. Only the cache path fails: school B saw rows of school A. The query, the job and the export filter by the tenant when they read; the cache returns a stored copy under a key with no tenant.
7. `noisy tenant: [True, True, False, False]`. The quiet school gets `True`, because each tenant's calls are counted apart.
8. `separate databases`. The `--high-risk` flag decided it: a high-risk customer gets its own database whatever the number of customers.
9. The filter on database queries covers only one path. The cache key has no tenant, so a cache hit skips the database and serves another school's copy; jobs and exports can leak the same way. Put the tenant in every key and test every path as each tenant.
10. Carry the tenant from the session to every query, cache key, job and export, put the tenant in each key, and consider row-level security in the database as a second lock. Check with an isolation test that reads every path as each tenant after the other has used it, in both directions, and keep it in the suite.

## Write your own

11. A good answer contains: (a) the shared thing and its tenants by name; (b) one way to see another's things and one way to starve the others; (c) a limit counted for each tenant, and a test that tries to cross the line and should fail.

   *Sample, a school photocopier.* Four departments share 2,000 sheets a week. Last week one used 1,400 and left 600 for the other three. Give each department a code and a limit of 500 sheets. Test: scan a page under the science code, then sign in with the arts code and look for it. The page must not be there.

   *Common mistake:* one limit of 2,000 for everyone, which is what let one department take 1,400.
