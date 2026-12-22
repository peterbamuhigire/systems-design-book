---
title: "Many customers, one system"
description: "School B opens the results page and sees School A's pupils. Carry the tenant everywhere, test the wall, choose a model, then test it in a lab."
chapter: 82
part: 8
needs: [F5, 14, 81]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter 14](ch:14) (a cache keeps copies of recent answers), [Chapter 81](ch:81) (document numbers from one counter) and [Chapter F5](ch:F5) (a database keeps records you can look up). You will meet: tenant, tenant context, tenancy model, noisy neighbour, entitlement. Time: about 1.5 hours to read, 1 hour for the lab.*

![A head teacher sits at her desk and stares, surprised, at a computer screen filled with small portraits of pupils in orange uniforms. Through the window behind the desk, the pupils of her own school stand in the yard in pale blue shirts.](../images/ch82-opening.svg)

**Opening picture.** Her own pupils wear pale blue. The list on her screen is right in every detail, but it belongs to another school.

## 82.1 The problem: School B opens the results page and sees School A's pupils

A company sells one results system to many schools. The code is shared, the servers are shared and the database is shared. A head teacher at School B opens the pupil list and sees the names of pupils from School A. The database was right: every query filtered by school. The fault was a cache that stored the list under the name `pupil_list`, so the first school to ask filled it and the next school was served that copy. How can the schools share one system without seeing each other's data, slowing each other down or taking each other's document numbers?

## 82.2 Learning goals: Carry the tenant everywhere, test the wall, choose a model

By the end of this chapter you will be able to:

- name the places where the tenant must travel with a request;
- write a cache key that cannot be shared between customers;
- run an isolation test on every read path and read its result;
- limit each customer separately so one cannot starve the rest;
- choose between three tenancy models for a given customer.

## 82.3 Core ideas: One building, many flats, and a lock on every door

Think of a block of flats. The roof, the lift and the water tank are shared, and each flat has its own door. A flat with no lock is still in the same block as the others, but anyone can walk in.

**Tenant.** One customer of a shared system, such as one school, together with its own users and data. Two tenants share the code and the machines and must never share each other's data.

**Tenant context.** The identity of the tenant for the request in hand, set once at the door and carried to every read, write, cache, background job and export. A path that runs without it must fail, not guess.

Figure 82.1 shows the four reads the tenant must reach: query, cache, job and export.

![A user signs in and the tenant context, school_a, is set once at the door. The same school_a tag then travels to four reads in order: 1, the query, where it is the filter; 2, the cache, where it is part of the key, school_a:pupil_list; 3, the background job, where it is in the payload; 4, the export, where it sets the scope. Last, a path that arrives with the tag missing fails and does not guess.](../images/ch82-figure-82-1.svg)

**Figure 82.1.** The tenant identifier must travel with every request or the boundary leaks. Follow the tag through the four reads; the path that arrives without it is refused. Source: section 82.3.

A cache is the place the context is most often lost, because a cache key is only a string. A key such as `pupil_list` describes the list but not whose it is. The key must carry the tenant, as in `school_a:pupil_list`. A background job and an export lose it for a different reason: they run later, outside the request, so the tenant has to be handed to them with the work.

**Tenancy model.** The way a shared system keeps the data of its tenants apart. Table 82.1 sets out the three this chapter uses.

**Table 82.1.** Three tenancy models compared

| Model | How data is kept apart | Wall | Cost and effort |
| --- | --- | --- | --- |
| Shared tables | One set of tables, a tenant column on every row | Weakest: one missing filter leaks | Lowest |
| Separate schemas | One database, one schema for each tenant | Middle | Middle |
| Separate databases | One database for each tenant | Strongest | Highest |

**Noisy neighbour.** A tenant that uses so much of a shared resource that the others slow down or fail. The cure is a limit for each tenant, counted apart, so that one tenant's burst uses up that tenant's allowance and nobody else's.

**Entitlement.** What one tenant's plan allows it to use or see. A tax portal with a free tier and a paid tier checks the entitlement on the server for every request, never only by hiding a button. It also filters the rows or features it returns by the tenant's tier. Table 82.2 shows the rule.

**Table 82.2.** Rights filtering by tier in a tax portal

| Action | Free tier | Paid tier | Where it is checked |
| --- | --- | --- | --- |
| File one personal return | Allowed | Allowed | Server, on every request |
| File for 50 employees at once | Refused | Allowed | Server, on every request |
| Download the filing history | Last year only | All years | Query filter by tier |

[Chapter 81](ch:81) gave each document type one counter that never resets. In a shared system the counter is kept for each tenant and each type, so School A's report numbers and School B's start from 1 independently.

*Takeaway.* Set the tenant once at the door and carry it into every query, cache key, job and export, limit each tenant apart, and pick the wall that the customer's risk pays for.

## 82.4 Worked example: Find how School B saw School A's pupils

Work through the leak in order.

1. *Trace the request.* School A opens the pupil list. The system reads the database with the filter `tenant = school_a` and stores the answer in the cache under the key `pupil_list`.
2. *Trace the leak.* School B opens the same page. The system looks up `pupil_list`, finds School A's copy and returns it. The database is never asked, so its filter never runs.
3. *Name the cause.* The key did not carry the tenant, so it was the same for every school. The cache is the second of the four reads in Figure 82.1.
4. *Fix it.* Build the key from the tenant and the name: `school_a:pupil_list`. Two tenants now have two entries.
5. *Prove it.* Warm each read path as one school, then read it as the other, and check that every row returned belongs to the second school. Run this for the query, the cache, the job and the export, and in both directions.
6. *Keep the proof.* Put the test in the suite so that the next new read path is tested the day it is added.

The test finds the leak only on the paths it covers. A new path that nobody adds to the test can still leak.

*Steps to check the fix.*

1. Build the key for School A: `school_a:pupil_list`.
2. Build the key for School B: `school_b:pupil_list`.
3. The two strings differ, so the cache holds two entries and School B's lookup cannot find School A's copy.

*Try it with.* A third school, School C, opens the pupil list. Write its cache key and say how many entries the cache holds after all three schools have asked.

## 82.5 Trade-offs in practice: A stronger wall costs money and effort

- *Shared tables or separate databases.* Shared tables are cheapest to run and easiest to change for everyone at once, and they depend on every query carrying the filter. Separate databases make a missing filter harmless and cost far more to run, upgrade and back up. Choose shared tables when customers are many and small; choose separate databases when one customer's rules or risk demand a hard wall.
- *Filter in each query or in one place.* A filter written in every query is easy to forget once. A filter applied in one shared data layer is forgotten once for everyone, so it is tested more and missed less.
- *One limit or a limit for each tenant.* One shared limit lets one tenant use all of it. A limit for each tenant protects the rest and needs the context at the door. Choose a limit for each when one tenant's burst could starve the rest; choose one shared limit only when there is a single tenant.
- *Cache shared or keyed.* A shared cache is simple and leaks. A keyed cache holds a copy for each tenant and uses more memory.
- *One model or a mix.* Most customers fit shared tables. A bank or a hospital may need its own database. Offering both costs a second way of working to maintain.

## 82.6 Common mistakes: Five ways one customer reaches another

- *A cache key without the tenant.* Whoever asks first fills the entry for everybody.
- *A background job with no tenant.* It runs outside the request and either fails or reads every tenant's rows.
- *An export that trusts a parameter.* If the tenant comes from a value the user can change, a user can ask for another tenant's file. Take it from the signed-in session.
- *One limit for everyone.* A single busy tenant spends the allowance, and the quiet ones are refused.
- *Testing only the main path.* The page works for each school and the export, which nobody tested, still leaks.

## 82.7 The lab: Leak one school's data to another, then prove the fix

*Goal.* See the leak on the cache path, prove the fix with an isolation test on every read path, and watch a limit and the numbers work for each tenant.

*Setup.* Python 3.11 or later, standard library only. The lab is `labs/ch82_tenancy/tenancy.py`; run it from the repository root with `python -m labs.ch82_tenancy.tenancy`. It keeps four pupils of two schools in memory, makes no network call and prints the same output every time.

*Options.* `--build leaky`, `--build fixed` or `--build both` chooses what to test (default both). `--limit 3` sets the calls each tenant may make and `--calls 5` the calls the noisy tenant tries (defaults 3 and 5). `--customers 500` and `--high-risk` set the inputs to the model advice (defaults 500 and normal risk).

*Steps.*

1. Run the command above and read both builds' failure lines.
2. Run it with `--build leaky` and find the one path that fails.
3. Run it with `--limit 2 --calls 4` and see where the noisy tenant is stopped and whether the quiet tenant is.
4. Run it with `--customers 30 --high-risk` and read the advice.
5. Answer the exercises, then fill the tenancy decision for a system of your own.

*Results to expect (from the lab).*

```text
leaky build: 1 isolation failure(s) cache: school_b saw rows of ['school_a']
fixed build: 0 isolation failure(s)
noisy tenant: [True, True, True, False, False] | quiet tenant: True
numbers: [1, 2, 3] [1, 2]
advice for 500 customers, normal risk: shared tables
```

Table 82.3 gives the result for each read path.

**Table 82.3.** Isolation test results before and after the fix

| Read path | Leaky build | Fixed build |
| --- | --- | --- |
| Query | Passes | Passes |
| Cache | Fails: School B saw rows of School A | Passes |
| Job | Passes | Passes |
| Export | Passes | Passes |

Only the cache fails, because the query, the job and the export all filter by the tenant when they read. The test warms each path as one school and reads it as the other, in both directions, so the result is the same on every run. A pass shows that these four paths keep the schools apart. It does not show that no path leaks.

*When your result differs.* The lab has no random part, so the output must match exactly. If it differs, check that you ran it from the repository root with the default `--limit 3 --calls 5` and `--customers 500`; if only the leak line differs, check that the build is `leaky`.

## 82.8 Exercises and review questions: Recall the terms, run the lab, change the rule

The answers are under Chapter 82 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. What is a tenant, and what must two tenants never share?
2. Why can the cache leak when the database filter is correct?
3. What does a noisy neighbour do, and what stops it?

*Apply*

4. A job that sends each school its weekly report runs at night. Where does it get the tenant, and what should it do if it has none?
5. A school downloads its export from the link `export?school=school_b`. What is wrong if the user can edit that value?

*Extend the lab*

6. Run `python -m labs.ch82_tenancy.tenancy --build leaky`. Which path fails, and why only that one?
7. Run it with `--limit 2 --calls 4`. List the noisy tenant's results and say what the quiet tenant gets.
8. Run it with `--customers 30 --high-risk`. What is the advice, and which input decided it?

*Diagnose*

9. A team adds the school filter to every database query, tests it and says no school can see another's data. Find the error.

*Interview question*

10. "Your system serves 200 companies from one database. How would you make sure one can never see another's data, and how would you check that you were right?"

*Write your own*

11. Find something several groups share at your church, school or market, such as a photocopier or a store room. Name the tenants, say where one could see or starve another, then set one limit in numbers and one test of the separation.

## 82.9 Design record: A tenancy decision for the system you design

A school that asks "who else can see our marks?" deserves a written answer. Table 82.4 is that tenancy decision (template in Appendix A): shared tables for 500 schools, a separate database for a school that asks for one, and a check beside each choice. The lab's fixed build, with no isolation failures, backs the rows on keys, jobs and exports.

**Table 82.4.** Tenancy decision for the school results system

| Question | Decision | Check |
| --- | --- | --- |
| Which model? | Shared tables, with a separate database for a school that asks for one | Advice rule in the lab |
| Where is the tenant set? | At sign-in, from the session, never from a value in the request | Review of the entry points |
| Cache keys | Tenant name first, then the item | Isolation test on the cache path |
| Jobs and exports | The tenant is handed in with the work | Isolation test on both |
| Limits | A calls limit for each tenant | Noisy-tenant run in the lab |
| Document numbers | A counter for each tenant and type, with no reset | Numbers run in the lab |

Shared tables suit this example because the schools are many and small. If you serve a few customers with a high risk, start from the lab's advice for `--customers 30 --high-risk`, and set each limit from measured use.

## 82.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* In a shared database, row-level security lets the database itself refuse rows that belong to another tenant, so a forgotten filter in code does not leak. Logs, metrics and error reports also carry data, so they need the tenant label and the same care over what they hold. A tenant that leaves must have its data exported and erased, which is easy in separate databases and harder in shared tables. Limits are usually counted over a window of time, not forever as the lab does. Moving a large tenant from shared tables to its own database is a planned migration, so the code should reach data through one layer that can change.

*Review checklist.*

- Is the tenant set once, from the session, and carried to every path?
- Does every cache key include the tenant?
- Do jobs and exports receive the tenant with the work?
- Is there an isolation test on every read path, in both directions?
- Is each tenant limited separately?
- Are document numbers counted for each tenant and type?
- Is the model chosen written down with the reason?

*Failure stories.* In the lab, the leaky build passes on the query, the job and the export and fails on the cache path alone. A team that tested only the database filter would have shipped it.

*Further reading.* Bezemer and Zaidman on multi-tenant software and its isolation; Krebs and others on performance isolation between tenants; and Dennis and others on design by contract, which states what each path must guarantee.

## 82.11 Summary: Carry the tenant, test the wall, limit each customer

- Set the tenant once and carry it to every read, cache, job and export.
- Put the tenant in every cache key.
- Test every read path as each tenant, after the other has used it.
- Limit each tenant separately so one cannot starve the others.
- Choose the tenancy model by customers and risk, and write the reason down.
