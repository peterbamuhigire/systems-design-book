---
title: "API design"
description: "Design HTTP APIs that are safe to retry and stable to page through, then build a real server with idempotency keys and cursor pagination in the lab."
chapter: 6
part: 1
needs: [4, 5]
read_minutes: 120
lab_minutes: 90
updated: 2026-12-23
---

*Needs: [Chapter 4](ch:4) (atomicity: a change happens fully or not at all); [Chapter 5](ch:5) (the rate-limit response and Retry-After). You should know what a Hypertext Transfer Protocol (HTTP) request and response look like. You will meet: idempotency, idempotency key, offset pagination, cursor pagination. Time: about 2 hours to read, 1.5 hours for the lab.*

![A mother sits on a bench under a mango tree and looks with worry at the phone in her hand. Behind her, through the office window of a school, a bursar sits beside an open cash box.](../images/ch06-opening.svg)

**Opening picture.** Her phone has heard nothing back. The school may already have the money, so a second try must not make her pay twice.

## 6.1 The problem: A lost response charges a parent twice and paging shows the same payment twice

A parent pays 50,000 shillings of school fees from a mobile app. The request reaches the server and her mobile-money wallet is debited, but the phone loses signal before the response arrives. The app sees a timeout and does what most clients do: it retries. She pays twice.

In the same app, the school bursar scrolls through the fee-payment history, 10 at a time. While she reads page 1, three new payments arrive. Page 2 now starts three items earlier, and she sees three payments twice.

Both bugs come from what the API promises, so no fix inside the server alone will remove them. What must it promise so that a retry charges nothing and a new payment moves nothing?

## 6.2 Learning goals: Design an API that is safe to retry and stable to page through

By the end of this chapter you will be able to:

- design resource URLs and choose HTTP methods and status codes correctly;
- explain which HTTP methods are idempotent, and why POST is the dangerous one;
- implement idempotency keys that make POST safe to retry;
- explain why offset pagination breaks under concurrent writes, and implement cursor pagination;
- show, with a real HTTP server, that retries charge once and pages repeat nothing.

## 6.3 Core ideas: A retry must repeat no side effect and a page must not shift

*Resources and methods.* A REST (representational state transfer) API names things (nouns) in URLs and uses HTTP methods as verbs: `GET /payments` lists, `POST /payments` creates, `GET /payments/42` reads one, `PATCH /payments/42` changes part of it, `DELETE /payments/42` removes it. Plural nouns and no verbs in paths (`/payments`, not `/createPayment`) keep an API predictable.

*Status codes carry meaning that clients act on.* Table 6.1 lists the main codes and what a client should do.

**Table 6.1.** Status codes and what a client should do

| Code | Meaning | What a client should do |
| --- | --- | --- |
| 200 OK, 201 Created | Success; 201 includes a `Location` header | Continue |
| 400 Bad Request | Malformed request | Fix the request; do not retry |
| 401 / 403 | Not authenticated / not allowed | Re-authenticate or stop |
| 404 Not Found | No such resource | Stop |
| 409 Conflict | The request clashes with current state | Re-read, then decide |
| 422 Unprocessable Content | Well formed but invalid | Fix the data; do not retry |
| 429 Too Many Requests | Rate limited ([Chapter 5](ch:5)) | Wait for `Retry-After` |
| 500, 502, 503, 504 | Server or upstream failure | Retry with backoff, if the operation is safe to retry |

**Idempotency.** An operation is idempotent if doing it twice has the same effect as doing it once. GET, PUT and DELETE are idempotent by definition: deleting payment 42 twice still leaves it deleted. POST is not: two POSTs create two payments.

The trouble is that a client cannot tell "the request never arrived" from "the request succeeded but the response was lost". Both look like a timeout. So the client must be able to retry safely, and for POST that needs help from the server.

**Idempotency key.** The client generates a unique key (a universally unique identifier (UUID)) for each logical operation and sends it in a header, `Idempotency-Key`. The server stores the key with the response the first time. If the same key arrives again, the server returns the stored response without repeating the side effect. Three rules make it correct:

1. Check for the key and perform the side effect atomically, so that two concurrent retries cannot both charge.
2. If the same key arrives with a *different* body, reject it with 422: it is a client bug, not a retry.
3. Keep keys for long enough to cover retries (Stripe may remove keys once they are at least 24 hours old), then expire them.

**Offset pagination** (`?offset=20&limit=10`) asks for "items 21 to 30 of the list as it is now". If items are inserted or deleted between pages, everything shifts and the client sees duplicates or misses items. It is also slow on deep pages, because the database must count past every skipped row.

**Cursor (keyset) pagination** asks for "the next 10 items after the last one I saw". The server returns an opaque `next_cursor` that encodes the last item's sort key, here its id. New inserts cannot shift a position that is defined by a key, not a count. The query is `WHERE id < :last_id ORDER BY id DESC LIMIT 10`, which an index answers in about the same time at any depth.

In Figure 6.1 the parent's phone sends the same key three times. Only the first reaches the charge, and the charge and the stored key commit together, so a crash cannot leave one without the other.

![Three columns with time running down the page: a parent's phone, the payments API and its database, which holds the keys and the wallet. 1, the phone sends POST /payments with key K and UGX 50,000. K is new, so the database debits UGX 50,000 and saves K with the reply in one transaction. The reply, 201 Created, is lost on its way back. 2, the phone retries with the same key and body. K is stored, so the saved 201 reply is replayed and nothing is debited. 3, the same key arrives with UGX 90,000. The body differs, so the reply is 422 and nothing is debited.](../images/ch06-figure-6-1.svg)

**Figure 6.1.** POST with an idempotency key showing three outcomes: charged, replayed and refused. Only the first moves money. Source: section 6.3.

For work that outlasts the request, return `202 Accepted` with a status link and finish the job later ([Chapter 9](ch:9)). For a large upload, let the client ask how many bytes arrived and resume from there ([Chapter 61](ch:61)).

*Takeaway.* Make a retry safe with a key the server stores in the same step as the action, and make paging stable with a cursor rather than an offset.

## 6.4 Worked example: Offset paging shows three payments twice and cursor paging shows none

There are 25 payments, newest first (ids 25 down to 1). A client reads 10 per page.

1. *Page 1.* Both methods return ids 25 to 16.
2. *Inserts.* Three new payments (26, 27, 28) arrive.
3. *Page 2.* Offset skips ten rows of the new list. The cursor asks for ids below 16.

Table 6.2 sets the two pages side by side.

**Table 6.2.** Offset against cursor pagination while rows are added

|  | Offset pagination | Cursor pagination |
| --- | --- | --- |
| Page 1 | ids 25 to 16 | ids 25 to 16; cursor = "after 16" |
| 3 inserts | the list is now 28 to 1 | no effect on the cursor |
| Page 2 | offset 10 of the new list: ids 18 to 9 | ids below 16: 15 to 6 |
| Duplicates | 18, 17, 16 seen twice | none |

The offset client sees three items twice. If three items had been *deleted* instead, it would have skipped three items it never saw, which is worse because nothing looks wrong.

*Try it with.* Instead of three inserts, delete payments 20, 19 and 18 after page 1. Which ids does each method return on page 2?

## 6.5 Trade-offs: Cursors and keys add safety and cost a new store and no page jumps

- *Cursors cannot jump to page 50.* Use offset when people must go to a page number and the data barely changes.
- *Cursors must be opaque.* Encode them (base64 JSON, or signed) so that clients do not build them by hand and you can change what they contain later.
- *The idempotency store is a new dependency.* It must be as durable as the side effect it guards; keep it in the same database transaction as the payment when you can. It is worth the cost when a repeated request would repeat money or messages.
- *Version the API from day one, and change it in a way old clients survive.* A path prefix (`/v1/`) lets a new major version sit beside the old one. Inside a version, add only optional fields; renaming or removing a field is a breaking change. Suppose a savings and credit co-operative (SACCO) member API renames `balance` to `balance_ugx` and three partner apps stop showing balances. The safe path starts by sending both fields for a while. Mark the old one with a `Deprecation` header (Request for Comments (RFC) 9745) and a `Sunset` header carrying the retirement date (RFC 8594), and tell partners the date. Each partner then keeps a *contract test* in its own build: it calls the API and checks the fields it reads, so a break stops a build before it reaches a member's screen.
- *Errors should be machine-readable.* A consistent error body (RFC 9457, "problem details") with a stable error code lets clients act without parsing English.

## 6.6 Common mistakes: Five habits that cause double charges, shifting pages and broken partners

- *Using 200 for errors* with `{"success": false}` in the body. Proxies, retries and monitoring all rely on the status code.
- *Retrying POST without a key.* Every retry layer (the app, a proxy, a gateway) multiplies the risk of a double charge.
- *Storing the key after the side effect, outside a transaction.* A crash between the two leaves the charge done and the key missing, so the retry charges again.
- *Trusting a cursor because it looks scrambled.* Base64 hides nothing: anyone can decode the lab's cursor and change the id inside. Check on every page that the caller may see those rows, and sign the cursor if a changed one could do harm.
- *Accepting raw queries through the API.* A school-fees endpoint that takes SQL, or exposes its tables, from a bank partner ties every client to the table layout, so renaming one column breaks the bank. Offer named resources and filters, and keep the tables private.

## 6.7 The lab: Build a real HTTP API with idempotency keys and cursors

*Goal.* Run a real HTTP server on your machine, show that retries with the same idempotency key charge once, then page through a list while new items arrive, with offsets and with cursors.

*Setup.* Python 3.11 or later, standard library only (`http.server`, `urllib`). The full file is `labs/ch06_api_design/api_lab.py` in the companion repository. The server listens on a free local port and runs in a background thread; the lab talks to it over real HTTP.

The idempotent create. The lock makes "check the key, charge, store the key" one atomic step:

```python
with LOCK:
    if key in IDEMPOTENCY:
        seen_body, status, response = IDEMPOTENCY[key]
        if seen_body != body:
            return self.send_json(422, {"error": "key reused with a different body"})
        return self.send_json(status, response, {"Idempotent-Replayed": "true"})
    CHARGES["count"] += 1                       # the wallet is debited once
    payment = {"id": len(PAYMENTS) + 1, "amount_ugx": amount}
    PAYMENTS.append(payment)
    IDEMPOTENCY[key] = (body, 201, payment)
self.send_json(201, payment, {"Location": f"/payments/{payment['id']}"})
```

The cursor page. The cursor is base64-encoded JSON holding the last id seen:

```python
after = decode_cursor(q["cursor"][0]) if "cursor" in q else None
newest_first = list(reversed(PAYMENTS))
if after is not None:
    newest_first = [p for p in newest_first if p["id"] < after]
items = newest_first[:limit]
nxt = encode_cursor(items[-1]["id"]) if len(items) == limit else None
self.send_json(200, {"items": items, "next_cursor": nxt})
```

*Steps.*

1. Run `python -m labs.ch06_api_design.api_lab`.
2. In Part A, check that the retry returned the same payment id and the header `Idempotent-Replayed: true`, and that the wallet was debited once.
3. In Part B, compare the duplicates for offset and cursor paging, and match them to the worked example.
4. Run with `--serve`: the server starts, prints its address and two example `curl` commands, and waits until you press Enter. From another terminal, try a POST with no key, with a key, and with a reused key and a new amount.
5. Run `python -m labs.ch06_api_design.api_lab --race 20`. Part C sends the same key from 20 clients at once, first to the server above and then to a broken copy. The broken copy checks the key, calls a slow wallet service and only then charges. The lab holds that service until all the requests have passed the check, so you see the worst case on every run. How many debits happen on each?
6. Run with `--change delete`: Part B now deletes the three newest payments after page 1. What does each paging method miss?

*Results to expect.* The lab prints what Table 6.3, Table 6.4 and Table 6.5 show.

**Table 6.3.** Lab results part A: requests with idempotency keys

| Part A request | Status | Response |
| --- | --- | --- |
| First request, key k-1, UGX 50,000 | 201 | payment id 1 |
| Retry, same key, same body | 201 | payment id 1, replayed |
| Same key, UGX 90,000 | 422 | key reused with a different body |
| No key | 400 | Idempotency-Key header required |

Wallets debited: 1.

**Table 6.4.** Lab results part B: pagination under inserts (from the lab)

| Part B | Items read | Duplicates | Missed from the original 25 |
| --- | --- | --- | --- |
| Offset | 28 | 3 | none |
| Cursor | 25 | 0 | none |

**Table 6.5.** Lab results: options run (from the lab)

| Option run | Result |
| --- | --- |
| `--race 20` | with the lock: wallet debited 1 time; check, then charge: 20 times |
| `--change delete` | offset: read 22 items, missed payments 13, 14 and 15; cursor: missed none |

*When your result differs.* The server is local and the payments are fixed, so the counts must match: one debit, three duplicates with offsets and none with cursors. A different count means the key was not stored with the charge or the cursor was built from an offset. In the last run the broken copy must show 20 debits, however busy the computer is, because the lab holds the wallet service until all 20 requests have passed the check.

*Check your work.*

- [ ] The wallet was debited exactly once in Part A.
- [ ] Offset paging read 3 duplicates and cursor paging read none.
- [ ] In step 5, the broken server debited the wallet 20 times and the locked one once.
- [ ] I can explain why the key must be stored in the same atomic step as the charge.

## 6.8 Exercises: Recall, apply, extend and one interview question

The answers are under Chapter 6 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. Which of GET, POST, PUT, PATCH and DELETE are idempotent by definition?
2. Why can a client not tell a lost request from a lost response?
3. Why is offset pagination slow on page 10,000?

*Apply*

4. A school fees app sends `POST /payments` and the mobile network drops the response. The app retries three times with the same `Idempotency-Key`, then once with the same key and a changed amount. List the status each of the five requests should get and how many debits happen.

*Extend the lab*

5. Add expiry: forget idempotency keys after 24 hours (use a fake clock). What should happen to a retry that arrives after expiry?
6. Store payments and keys in SQLite ([Chapter 4](ch:4)) in one transaction, and show that a crash between the charge and the key write cannot cause a double charge.
7. Add `GET /payments?created_after=...` with cursor paging sorted by (created\_at, id). Why does the cursor need both fields?

*Diagnose*

8. A handler runs: look up the idempotency key; if absent, charge the wallet, then store the key with the result. The author says retries are safe because the key blocks repeats. Name two ways a payment is still charged twice.
9. A SACCO member API renames `balance` to `balance_ugx` in version 1 on a Friday, with no notice. Three partner apps show blank balances by Monday. Name what was wrong and the steps that would have avoided it.
10. A school-fees API lets a bank partner send `POST /query` with a SQL `SELECT` against the `pupil_fees` table. Next term the school splits that table in two and the bank's reconciliation stops. Name what was wrong and what the API should offer instead.

*Interview question*

11. "Design the API for a boda-boda app's 'request a ride' endpoint. Mobile networks are unreliable and users tap the button repeatedly. How do you make sure each tap sequence creates at most one ride?"

*Write your own*

12. Which paper form at your clinic, school or shop gets handed in twice by mistake? Design the `POST` request that replaces it: path, fields and source of the idempotency key. Then tabulate the status and number of records after a first send, a retry and a changed body.

## 6.9 Design record: An API decision record for the ride-request endpoint

A rider who taps twice must get one ride. The **decision record** in Table 6.6 (template in Appendix A) rests that promise on where the key is stored, because in the lab the server that checked the key first and charged later debited the wallet 20 times for one key, against once for the locked one.

**Table 6.6.** API decision record for the ride-request endpoint

| Decision | Choice | Reason | Revisit when |
| --- | --- | --- | --- |
| Route and method | `POST /v1/rides` | A noun, versioned from day one | A breaking change to the response shape |
| Retry safety | Client sends an `Idempotency-Key`, made at the first tap and reused | Taps and network retries must create at most one ride | Keys are seen reused across different riders |
| Key storage | Same database transaction as the ride, kept 24 hours | A crash cannot leave a ride without its key | Retries are seen after 24 hours |
| Reused key, new body | 422 with a problem-details body | It is a client bug, not a retry | Never; this is the rule |
| Second ride for one rider | 409 from a unique constraint on active rides | A second line of defence behind the key | Riders may book for others |
| Listing rides | Cursor pagination on (created_at, id), opaque cursor | Inserts never shift a page | A screen needs "go to page N" |

For an endpoint of your own, begin with the action that must not happen twice. Then name the moment the key is made and the transaction that stores it.

## 6.10 Notes for practitioners: Stripe's keys and the cost of a store

Skippable on a first reading.

Stripe documents idempotent requests: the first result is saved, including failures, and a retry with the same key returns that result; a reused key with different parameters is an error. Brandur Leach's 2017 article, "Implementing Stripe-like idempotency keys in Postgres", shows the key and the side effect committed together in one database, which is rule 1 of this chapter. RFC 9110 defines which methods are idempotent, and RFC 9457 defines the problem-details error body. Read dates: December 2026. The cost is a new store to keep alive, so size it as you would size any table: one row per write that a client may retry.

## 6.11 Summary: Make retries safe, page by key and say what went wrong

- Status codes tell clients whether to retry; use them precisely.
- GET, PUT and DELETE are idempotent; POST needs idempotency keys.
- Check the key and perform the side effect atomically; reject a reused key with a different body.
- Offset pagination shifts under concurrent writes; cursors anchored on a key do not.
- Make cursors opaque, version the API, and return machine-readable errors.

Further reading: Stripe API documentation, "Idempotent requests". RFC 9110, *HTTP Semantics*, sections on methods and status codes. RFC 9457, *Problem Details for HTTP APIs*.
