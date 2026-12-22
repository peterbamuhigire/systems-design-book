# Chapter 43 answer key: Login for a mobile-banking app

## Lab steps

- **Step 2.** Of 10,000 customers, 280 share the most common PIN ('0000'), so with unsalted hashes 280 rows of a stolen table show the same hash; with a salt per customer the lab finds no two stored hashes the same. On the build machine a SHA-256 guess took 0.5 to 1.8 µs, so all 10,000 PINs of one customer fall in milliseconds; an scrypt guess (N = 16,384) took 34 to 35 ms, about 6 minutes per customer and some 40 days for all 10,000 (times vary by machine). With `--scrypt-n 1024`, about 2 ms a guess and 2 days. Even scrypt cannot save a 4-digit PIN from someone who holds the database: there are only 10,000 PINs.
- **Step 3.** Online, the server allows 3 attempts before locking the account: random guessing succeeds 0.03% of the time, but trying the three most common PINs opens 8.1% of accounts. The 280 and the 8.1% come from the mix of PINs that the lab assumes: one customer in four picks from ten favourites.
- **Step 4.** An access token signed with HMAC-SHA-256 is accepted as issued; changing the account in the payload is rejected (bad signature); a token whose header says "alg: none" with the signature removed is rejected (algorithm not allowed); the same token 16 minutes later is rejected (expired).
- **Step 5.** When malware copies a refresh token and the customer keeps using the app, a 30-day refresh token without rotation works for the thief for 42,600 minutes. With rotation and reuse detection it works for 15 minutes: at the next refresh, one of the two presents a token the other has already used, and every token in the family is revoked. An access token the thief obtained just before that still works until it expires, up to 15 minutes more.
- **Step 6.** The one-time code function reproduces all 6 of 6 RFC 6238 test values (8 digits, SHA-1). With the default window of one step either side, codes from a phone whose clock is 20 s or 45 s ahead are accepted and 100 s ahead rejected; with `--window 0`, only the 20 s drift (which stays in the same 30-second step here) is accepted.

## Recall

1. Store a salted, slow hash (scrypt, bcrypt or Argon2) of each PIN or password, never the PIN; and for short PINs, rely on attempt limits, the device and the server, not on the hash.
2. A signed token carries claims (who, until when) and a signature the server checks with its key; the server must fix the algorithm itself and check expiry.
3. Each refresh returns a new refresh token and invalidates the old one; if an old token is ever presented again, someone has a copy, so all tokens descended from it are revoked.

## Apply

4. Plain SHA-256 with no salt: the thief builds one table of the 10,000 possible PINs (about 10 ms) and looks every customer up, so all 5,000 PINs fall at once. Salted SHA-256: each customer needs 10,000 guesses of about 1 µs, 10 ms; for 5,000 customers, about 50 seconds. Salted scrypt at 35 ms a guess: 10,000 × 35 ms = 350 seconds (about 6 minutes) a customer, and 5,000 × 350 s = 1,750,000 seconds, about 20 days on one machine. A slow hash buys days, not safety; the attempt limit on the server is what protects a short PIN.

## Extend the lab

5. Measured with `python -m solutions.ch43_bank_login.extensions`: trying the most common PINs opens 8.1% of accounts with 3 attempts, 13.3% with 5 and 25.3% with 10. If the 20 most common PINs are refused at sign-up, the same attacks open 0.2%, 0.3% and 0.5%.
6. Measured: with rotation, the stolen copy stops working at the customer's next refresh: 5, 15 or 60 minutes when the customer refreshes every 5, 15 or 60 minutes. If the customer stops using the app, the stolen token is never reused by anyone else, so the thief can go on refreshing for 42,600 minutes. Rotation needs to be paired with a way to revoke all sessions (a "sign out everywhere" button, and revocation when a SIM swap is detected).
7. Computed: with 3 codes accepted (a window of one step either side) out of a million, a thief allowed 5 guesses per 30 seconds for a day (14,400 guesses) has a 4.2% chance of hitting a valid code; at 100 guesses per 30 seconds, 57.9%. Limit attempts per account and lock after a few failures.

## Diagnose

8. Slow hashing only slows a thief who holds the stolen database. A 4-digit PIN has 10,000 values, so at 35 ms a guess one account falls in under 6 minutes, and the 20 most common PINs fall in under a second. Online guessing through the app is not slowed by the hash at all. The attempt limit, with lock-out, is what stops a stranger guessing at a phone; keep both.

## Interview question

9. Bind the app to the device at registration (a key pair kept in the phone's secure store), confirmed by an SMS or call to the registered number and checked against SIM-swap records. Sign in with the PIN, checked by the server against a salted scrypt or Argon2 hash, with a small attempt limit and a cooling-off lock; refuse common PINs. Issue a short-lived access token (minutes) and a rotating refresh token with reuse detection, both tied to the device key. Ask for a one-time code or biometric approval for large transfers and new payees. Log every sign-in, let customers sign out other devices, and alert on new devices and SIM changes.

## Write your own

10. A good answer contains: (a) the number of possible codes; (b) the chance of a guess within the attempt limit; (c) the time to try every code, and one change that follows from the numbers.

    Sample: a school portal has 800 parents with 4-digit PINs. Three tries at one account succeed 3 / 10,000 = 0.03% of the time if PINs are random. If the hashes are stolen, trying all 10,000 PINs at 35 ms takes 350 s for each parent, or about 3.2 days for all 800. The school should allow longer passwords and keep the attempt limit.

    The common mistake is to trust the slow hash to protect a 4-digit PIN. It only delays a thief who has the database; the attempt limit protects the sign-in page.
