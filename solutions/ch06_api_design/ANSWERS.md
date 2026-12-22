# Chapter 6 answer key: API design

## Lab steps

- **Step 2.** The retry returns status 201, the same payment id 1 and the header `Idempotent-Replayed: true`; `wallets debited` is 1.
- **Step 3.** Offset paging read 28 items with 3 duplicates, exactly the worked example: page 2 at offset 10 started at id 18 instead of 15. Cursor paging read 25 with none.
- **Step 4.** With `--serve`, a POST with no key returns 400; with a new key, 201 and a new payment; with the same key and body again, 201 with `Idempotent-Replayed: true` and the same id; with the same key and a new amount, 422. (The same four cases as Part A, sent by hand.)
- **Step 5.** With `--race 20`: the locked server debits the wallet once; the broken copy, which checks the key and charges later, debits it 20 times, because the lab lets every request pass the check before any stores the key.
- **Step 6.** With `--change delete`: offset paging reads 22 items and misses payments 13, 14 and 15, because page 2 now starts 3 items later than it should. Cursor paging misses none: it asks for ids below the last one seen.

## Recall

1. GET, PUT and DELETE. POST is not. PATCH is not idempotent by definition (for example, "add 1 to quantity").
2. In both cases the client sends a request and receives no response before its timeout.
3. The database has to find and skip the first 100,000 rows (for 10 per page) before returning 10, so the cost grows with the page number.

## Apply

4. The five requests get 201, 201 (replayed, same payment id), 201 (replayed), 201 (replayed) and then 422 for the changed amount. One debit happens in total, because only the first request reaches the charge.

## Extend the lab

5. Measured with `python -m solutions.ch06_api_design.extensions` (a fake clock): a retry one hour later is replayed; a retry 24 hours and 1 minute later is treated as new and **charges the wallet a second time**. Keep keys longer than any client's retry window, and make clients stop retrying after a deadline shorter than the key lifetime.
6. Measured: with the payment and the key written separately, a crash between them followed by a retry records 2 payments; with both in one SQLite transaction (Chapter 4), the crash rolls back the payment too, and the retry records 1.
7. Measured: 25 payments, four of which (15 to 18) share one `created_at` second, so the first page of 10 ends inside the tie. A cursor of `created_at` alone reads 24 and **misses one payment**; a cursor of `(created_at, id)` reads all 25. Use `WHERE (created_at, id) < (:c, :i)`.

## Diagnose

8. First, a crash between the charge and the key write leaves a charge with no key, so the client's retry finds no key and charges again (exercise 6). Second, two retries that arrive together both look up the key before either has stored it, both find it absent and both charge (the race in step 5, 20 debits). The key lookup, the charge and the key write must be one atomic step, for example one transaction with a unique constraint on the key. The common wrong answer is "only the crash matters": a server that never crashes still double charges under concurrent retries.

9. The rename is a breaking change shipped inside a version: old clients read a field that no longer exists. Avoid it by adding `balance_ugx` and keeping `balance` for now, marking `balance` with a `Deprecation` header and a `Sunset` header giving a retirement date, telling the three partners that date, and running each partner's contract test against the new version before the date. Retire `balance` only after the sunset date and after traffic using it has stopped. The common wrong answer is "tell partners to update": without a dated window and a test, nobody knows when it breaks.

10. The wrong thing is the coupling: a raw query makes the table layout the contract, so the school cannot change its tables without breaking the bank, cannot limit what the bank reads, and cannot stop an expensive or unsafe query. Offer named resources such as `GET /pupils/{id}/balance` and `GET /payments?term=...`, return fields you promise to keep, and version them (exercise 9). The common wrong answer is "add a read-only database user": that fixes safety but not the coupling.

## Interview question

11. The app generates one idempotency key per "ride request" when the passenger first taps, and reuses it for every retry and repeated tap until the request resolves. The server stores the key with the created ride in the same transaction and returns the existing ride for repeats; a different body with the same key gets 422. Also enforce "one active ride per passenger" with a unique constraint as a second line of defence. Respond 201 with the ride, or 409 if a different active ride exists.

## Write your own

12. A good answer contains: (a) a path that names a thing, not an action, and only the fields the server needs; (b) a key made once on the client, when the person first submits, and reused on every retry; (c) a table with the status and the record count for all three sends.

    Sample: `POST /appointments` at a clinic, with `patient_id`, `date` and `reason`. The app makes the `Idempotency-Key` when the form is first sent.

    | Send | Status | Appointments stored |
    | --- | --- | --- |
    | First send | 201 | 1 |
    | Retry, same key and body | 201, replayed | 1 |
    | Same key, different date | 422 | 1 |

    The common mistake is to make a new key on every tap. The server then sees two different requests and stores 2 appointments.
