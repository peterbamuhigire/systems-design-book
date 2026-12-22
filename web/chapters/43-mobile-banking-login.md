---
title: "Login for a mobile-banking app"
description: "Store PINs well, check tokens, rotate refresh tokens and test one-time codes. A worked example, plain explanations and a lab to run yourself."
chapter: 43
part: 5
needs: [5, 25]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter 5](ch:5) (a limiter caps how often one caller may try) and [Chapter 25](ch:25) (a gateway checks a signed token). You will meet: salt, access token, refresh token, token rotation, one-time code. Time: about 1.5 hours to read, 1 hour for the lab.*

![Inside a bus a passenger who is about to get off stops and pulls out an empty pocket, looking worried. On the seat behind lies the lost phone, its screen dark. Another passenger looks the other way and has not noticed.](../images/ch43-opening.svg)

**Opening picture.** The pocket is empty and the phone is on the seat. The owner’s bank must make sure that a thief gains little by finding it.

## 43.1 The problem: Make a stolen database, phone, token or guessed PIN worth as little as possible

A bank's app lets customers check balances, pay school fees and send money. They sign in with their phone number and a 4-digit personal identification number (PIN), on phones that are shared, lost and sometimes infected. The bank must make a stolen database, a stolen phone, a stolen token and a guessed PIN each worth as little as possible to a thief, without making the app tiresome to use.

The question: how should the bank store PINs, renew and end sessions, and decide when to ask for more proof?

## 43.2 Learning goals: Store PINs well, check tokens, rotate refresh tokens and test one-time codes

By the end of this chapter you will be able to:

- store PINs and passwords with a salted, slow hash, and say what that does and does not protect;
- explain why attempt limits matter more than hashing for short PINs;
- issue and check signed tokens, and reject forged ones;
- rotate refresh tokens with reuse detection, and say what it does not cover;
- implement time-based one-time codes and check them against the published test values.

## 43.3 Core ideas: Each layer limits what a thief gains from defeating another

*Storing PINs.* Never store the PIN. Store a hash made with a salt and a deliberately slow function (scrypt, bcrypt or Argon2). The slowness makes each guess expensive. But a 4-digit PIN has only 10,000 values: whoever holds the hashes can try them all. Short PINs are protected by the server: a small number of attempts before the account locks, refusing the most common PINs, and binding the account to the device.

**Salt.** A salt is random bytes, different for each customer, stored beside the hash and mixed into it. It stops one guess from testing every customer at once.

**Access token.** After sign-in the server issues an access token: a small document of claims (who, until when) with a signature made with a key only the server holds. Any server can check it without a database lookup. The server must choose the algorithm itself (never trust the token's "alg" field) and check expiry. Access tokens live minutes, so a stolen one is soon useless.

**Refresh token.** A longer-lived refresh token gets new access tokens.

**Token rotation.** With rotation, each refresh returns a new refresh token and retires the old one; if a retired token is ever presented again, two parties hold copies, and the bank revokes every token descended from it.

**One-time code.** For large transfers and new payees, ask for a code from an authenticator app: hash-based message authentication code (HMAC) of a shared secret and the current 30-second step, cut to 6 digits (time-based one-time password (TOTP), RFC 6238). Accept a step either side for clock drift, accept each code only once, and limit attempts.

**OAuth 2.** A standard for letting one app act for a customer at another service without holding the customer's password; it grants authority (what the app may do), not identity (RFC 6749).

**OpenID Connect.** A layer on top of OAuth 2 that adds an identity token proving who signed in (OpenID Connect Core 1.0). A school-fees app that lets a parent pay from a bank account uses OAuth 2 for the permission and OpenID Connect to learn who the parent is.

**PKCE.** On a mobile app the code that comes back from the sign-in page can be stolen by another app on the same phone, so the app uses Proof Key for Code Exchange (RFC 7636): it makes a random secret, sends only its hash when sign-in starts, and sends the secret itself when it swaps the code for a token, so a stolen code alone is useless.

*One sign-in, step by step.* A parent opens the school-fees app and chooses to pay from a bank account.

1. The app makes three random values and keeps them for this one sign-in: the PKCE secret; a *state*, which must come back unchanged; and a *nonce*, a value used once, which must appear inside the identity token. It opens the bank's sign-in page in the phone's browser and sends its own name, its return address, the state, the nonce and the hash of the secret. Someone who copies this message has a hash, not the secret.
2. The bank checks that the return address is exactly the one the app registered. The parent types the PIN on the bank's page, so the school-fees app never sees it. The bank stores the hash beside a new code that works once and lives a few minutes.
3. The browser returns to the app with the code and the state. If the state is not the one it kept, the app stops, because it did not start this sign-in. Someone who copies the code cannot use it without the secret.
4. The app sends the code and the secret straight to the bank. The bank hashes the secret, compares it with the stored hash, checks that the code was issued to this app for this return address and is fresh and unused, and marks it used. A copy of this message now holds a spent code.
5. The bank returns an access token, a refresh token and an identity token. The app checks that the identity token is signed by the bank, was made for this app, has not expired and carries the nonce. It keeps the refresh token in the phone's secure store. Someone who copies the access token can use it until it expires, in minutes; a copied refresh token works until its reuse is detected.

Every one of these exchanges runs over TLS (RFC 8446); the old name Secure Sockets Layer (SSL) is obsolete and its versions are retired.

Figure 43.1 sets four ways in beside the layer that limits each.

![A thief at the top has four separate ways in, and one layer limits each. A guessed PIN: PINs are stored as slow, salted hashes and lock after 3 tries, so three random tries succeed 0.03% of the time and the three commonest PINs 8.1%. A stolen access token: it is signed and lives 15 minutes, so it is soon useless. A stolen refresh token: it is replaced at every use, so if the customer keeps using the app the stolen copy works for 15 minutes, against 42,600 without rotation. A signed-in phone: a one-time code of 6 digits, new every 30 seconds, is asked for before a large transfer or a new payee.](../images/ch43-figure-43-1.svg)

**Figure 43.1.** Each layer limits what a thief gains from a guessed PIN, a stolen token or a signed-in phone. No layer stops everything, so each one is there to limit the harm when another fails. Source: section 43.3 and the lab in section 43.7.

*Takeaway.* Never store the PIN itself, slow-hash it and limit attempts, keep access tokens short, rotate refresh tokens so a replayed one reveals a thief, and add a one-time code for big transfers.

## 43.4 Worked example: Slow hashing turns seconds into weeks, but the attempt limit does the real work

What a stolen PIN database is worth for each way of storing it is set out in Table 43.1.

**Table 43.1.** Work to recover PINs from a stolen database by storage method

| Storage | Work to recover one customer's PIN | For 10,000 customers |
| --- | --- | --- |
| Plain SHA-256, no salt | one table of 10,000 hashes covers everyone | under a second |
| SHA-256 with salt | 10,000 hashes of about 1 µs | about 100 seconds |
| scrypt, N = 16,384, with salt | 10,000 hashes of about 35 ms | about 6 minutes each, 40 days in all |

Slow hashing turns seconds into weeks, which matters for passwords; for 4-digit PINs it only buys time, which is why the attempt limit, enforced by the server, is the real protection.

*Steps to check the table.*

1. With plain SHA-256 and no salt, one table of the 10,000 possible PINs matches every customer at once, so under a second.
2. With salt, each customer needs their own 10,000 guesses at about 1 µs: 10 ms each, about 100 seconds for 10,000 customers.
3. With scrypt, 10,000 guesses at 35 ms is about 350 seconds (6 minutes) per customer, and about 40 days for all 10,000.

*Try it with.* A setting of scrypt takes 70 ms a guess. How long does it take to try all 10,000 PINs against one customer, and why does the attempt limit still matter more?

## 43.5 Trade-offs: Hash cost, lock-outs, token lifetimes and stateless checks

- *Hash cost.* Slower hashes protect stolen data and cost the bank CPU at every sign-in. Choose a slower hash when a stolen database is the main risk; choose a cheaper one when sign-in volume is high and the attempt limit already blocks guessing. The lab's setting (N = 16,384, one pass) is below the minimum of the Open Worldwide Application Security Project (OWASP), which asks for five passes at that N; that costs about five times the 35 ms.
- *Lock-outs.* Few attempts stop guessing and let an attacker lock customers out on purpose; restore access through a second channel. Allow few attempts when guessing is the main risk; choose more attempts, with a second channel to restore access, when attackers could lock real customers out on purpose.
- *Token lifetimes.* Short access tokens limit a theft and cost refreshes; long refresh tokens are convenient and widen the window when rotation cannot help.
- *Stateless tokens.* Signed tokens need no lookup but cannot be revoked before they expire; keep them short, or keep a revocation list.

## 43.6 Common mistakes: Four ways a sign-in lets a thief keep access

- *Unsalted or fast hashes.* One table cracks everyone. Fix: a salt for each customer and a slow hash.
- *Trusting the token header's algorithm.* "alg: none" tokens have been accepted by real libraries. Fix: name the one allowed algorithm in the server's own code.
- *Refresh tokens that never rotate.* A copy works for a month. Fix: rotate at every refresh.
- *Thinking rotation ends every theft.* If the customer stops using the app, nobody reuses the token, and nothing is detected. Fix: give customers "sign out everywhere", and revoke tokens when a phone is reported lost.

## 43.7 The lab: Hash PINs, check tokens, follow a stolen refresh token and test one-time codes

*Goal.* Compare unsalted, salted fast and slow PIN hashes and attempt limits for 10,000 customers; sign and check access tokens, including forged ones; follow a stolen refresh token with and without rotation; and check one-time codes against RFC 6238.

*Setup.* Python 3.11 or later, standard library only (hashlib.scrypt, hmac). The full file is `labs/ch43_bank_login/login_lab.py` in the companion repository. The PINs are an assumed mix, not real ones: one customer in four picks from ten favourites. Hash timings in Part A vary by machine; everything else is deterministic.

Checking a token: the server fixes the algorithm, compares signatures in constant time, and checks expiry:

```python
def verify(token, key, now):
    """Returns the claims, or raises ValueError with the reason."""
    try:
        head, body, mac = token.split(".")
    except ValueError:
        raise ValueError("malformed")
    if json.loads(unb64(head)).get("alg") != "HS256":
        raise ValueError("algorithm not allowed")      # never trust the token to choose
    good = hmac.new(key, f"{head}.{body}".encode(), hashlib.sha256).digest()
    if not hmac.compare_digest(good, unb64(mac)):
        raise ValueError("bad signature")
    claims = json.loads(unb64(body))
    if now >= claims["exp"]:
        raise ValueError("expired")
    return claims
```

A one-time code is an HMAC of the time step, cut to digits:

```python
def hotp(secret, counter, digits=6):
    mac = hmac.new(secret, struct.pack(">Q", counter), hashlib.sha1).digest()
    offset = mac[-1] & 0x0F
    code = (int.from_bytes(mac[offset:offset + 4], "big") & 0x7FFFFFFF) % 10 ** digits
    return f"{code:0{digits}d}"

def totp(secret, unix_time, step=30, digits=6):
    return hotp(secret, int(unix_time // step), digits)
```

*Steps.*

1. Run `python -m labs.ch43_bank_login.login_lab`.
2. In Part A, compare the shared hashes and the guessing times; try a cheaper scrypt: `--scrypt-n 1024`.
3. Compare the online attack with 3 attempts.
4. In Part B, see which tokens are accepted and why the others are rejected.
5. In Part C, compare how long the thief keeps access with and without rotation.
6. In Part D, check the test values; then accept no clock drift: `--window 0`.

*Results to expect.* Table 43.2 gives the results (from the lab, default seeds).

**Table 43.2.** Lab results: hashing, tokens, rotation and one-time codes

| Run | Result |
| --- | --- |
| Part A, unsalted | 280 customers share the most common hash ('0000') |
| Part A, guessing (times vary) | SHA-256 about 1 µs a guess; scrypt N = 16,384 about 35 ms, about 6 min per customer, about 40 days for all |
| Part A, online, 3 attempts | 0.03% by random guessing; 8.1% trying the three most common PINs |
| Part B | issued token accepted; changed payload, "alg: none" and expired tokens rejected |
| Part C | no rotation: 42,600 minutes; rotation with reuse detection: 15 minutes |
| Part D | 6 of 6 RFC 6238 values; drift 20 s and 45 s accepted, 100 s rejected |
| `--window 0` | only the 20 s drift accepted |

*When your result differs.* Guess times in Part A depend on the machine, so only their order of size must match Table 43.2; the counts of shared hashes, rejected tokens and token minutes are fixed and must match exactly. If Part D differs, check `--window` against its default.

*Limits of the lab.* The 8.1% depends on the assumed mix of PINs. Part C counts only how long the stolen refresh token works; an access token obtained just before the family is revoked still works until it expires, up to 15 minutes more. Tokens and codes are built from the standard library and checked in one process. The lab has no secure phone storage, no SIM-swap check, no real short message (SMS) or authenticator app, and the attacker is a script, not a person.

*Check your work.*

- [ ] My counts match the table, and my times are of the same order.
- [ ] I can say why a salt helps even though it is stored next to the hash.
- [ ] I can explain each rejected token.
- [ ] I can say when rotation does not detect a stolen token.

## 43.8 Exercises: Recall the pieces, cost a theft, extend the lab

The answers are under Chapter 43 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. How should PINs be stored, and what protects a 4-digit PIN when the hashes are stolen?
2. What does a signed access token contain, and what must the server check?
3. How does refresh-token rotation detect theft?

*Apply*

4. A thief holds the stored PIN hashes of 5,000 customers. How long does it take to recover every PIN on one machine if the hashes are plain SHA-256 with no salt (about 1 µs a guess), salted SHA-256 (the same speed), and salted scrypt (about 35 ms a guess)?

*Extend the lab*

5. With 3, 5 and 10 attempts before lock-out, what share of accounts do the most common PINs open? And if the 20 most common PINs are refused at sign-up?
6. How long does the thief keep access if the customer refreshes every 5, 15 or 60 minutes, or stops using the app?
7. What is the chance of guessing a 6-digit code in a day with 5 or 100 guesses per 30 seconds, if three codes are accepted?

*Diagnose*

8. A team hashes 4-digit PINs with slow salted scrypt and drops the attempt limit, saying a thief can no longer get in. Find the error.

*Interview question*

9. "Design sign-in for a mobile-banking app used on shared and often-lost phones. How do you limit what a thief gains from a stolen database, phone, token or guessed PIN?"

*Write your own*

10. Take a PIN or code that protects something you use, such as a phone, a door or a school portal. Count the possible codes, the chance that a thief guesses one within the attempt limit, and the time to try them all at 35 ms each. Recommend one change.

## 43.9 Design record: A decision record for the banking sign-in

Table 43.3 records how much a thief gains at each layer, so that a later change to one layer can be judged against the rest. The attempts row matters most: ten tries instead of three would open 25.3% of accounts instead of 8.1%. The columns follow the decision record in Appendix A.

**Table 43.3.** Decision record for the banking sign-in

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| PIN storage | Salted scrypt (N = 16,384 in the lab; at least the OWASP minimum in service) | About 35 ms a guess, so about 40 days to recover 10,000 PINs; unsalted, 280 customers shared one hash (from the lab; times vary by machine) | Guess hardware gets much faster, or sign-in CPU cost becomes a limit |
| Attempts | Three, then a cooling-off lock | Random guessing opens 0.03% of accounts; the three most common PINs open 8.1% with 3 attempts, 13.3% with 5 and 25.3% with 10 (from the lab and `solutions/ch43_bank_login/extensions.py`) | Lock-outs are used against customers on purpose |
| Weak PINs | Refuse the 20 most common | The same attacks open 0.2%, 0.3% and 0.5% (from the extensions) | Customers cannot remember a PIN that is not common |
| Access token | Signed, minutes of life, algorithm fixed by the server | A changed payload, "alg: none" and an expired token were all rejected (from the lab) | A token must be revoked before it expires |
| Refresh token | Rotating, with reuse detection | A stolen copy worked for 42,600 minutes without rotation and 15 with it, when the customer kept using the app (from the lab) | Customers use the app rarely, so reuse is rarely seen |
| Large transfers | One-time code, one step either side | All 6 RFC 6238 test values matched; with three codes accepted, 5 guesses every 30 seconds for a day hit 4.2% and 100 hit 57.9% (from the lab and the extensions) | Attempts for each account cannot be limited |

For your own sign-in, put in your own attempt limit, token lifetimes and usual time between refreshes. Then add the row this table lacks: what happens in the first hour after a customer reports a lost phone, and who does it.

## 43.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Bind the app to the phone with a key kept in the phone's secure store, and tie both tokens to it. Check the registered number against SIM-swap records before trusting an SMS. Log every sign-in, alert on new devices, and let customers sign out other devices. Keep the signing keys in a hardware module or a managed key store, and rotate them on a schedule. Rate-limit sign-in by account and by address, since an attacker spreads guesses across both.

*Review checklist.*

- Are PINs and passwords stored as salted, slow hashes?
- Is there a server-side attempt limit, with a way back in through a second channel?
- Are the most common PINs refused?
- Does the server fix the token algorithm and check expiry?
- Do refresh tokens rotate, with reuse detection?
- Can a customer sign out everywhere?
- Are one-time codes limited in attempts and in window?
- Is the app bound to the device?

*Failure stories.* In 2015 Tim McLean reported that several widely used libraries for signed tokens accepted a token whose header said "alg: none", so a forger could write any claims without a key. Source: Tim McLean, "Critical vulnerabilities in JSON Web Token libraries", 2015, details checked in December 2026; no numbers are taken from it.

## 43.11 Summary: Slow-hash the PIN, limit attempts, keep tokens short and rotate refresh tokens

- Salt and slow-hash every PIN and password; protect short PINs with attempt limits and device binding.
- Short, signed access tokens; the server fixes the algorithm and checks expiry.
- Rotate refresh tokens with reuse detection, and let customers revoke every session.
- One-time codes for risky actions, with a narrow window and attempt limits.

Further reading: RFC 6238, *TOTP: Time-Based One-Time Password Algorithm*, 2011. RFC 7519, *JSON Web Token (JWT)*, 2015. RFC 9700, *Best Current Practice for OAuth 2.0 Security*, 2025. OWASP, *Password Storage Cheat Sheet* (cheatsheetseries.owasp.org).
