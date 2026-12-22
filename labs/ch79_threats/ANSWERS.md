# Chapter 79 answer key

| Attack | Weak build | Fixed build | The fix |
|---|---|---|---|
| change_identifier (parent of S1 asks for S2) | succeeds | blocked | check the caller owns the record |
| replay_token (same one-time code twice) | succeeds | blocked | mark the code used |
| read_other_school (teacher A asks for school B) | succeeds | blocked | check the school of the record |
| oversized_request (100 times the limit) | succeeds | blocked | refuse bodies over 1024 bytes |

Each fixed hole leaves one audit event with the event name and outcome, and never a mark. Legitimate reads still work on both builds.

## Exercises (Chapter 79, section 79.8)

1. Authentication proves who is asking. Authorisation decides what that actor may do to a given record.
2. The log would become a second copy of the marks, readable by anyone who can read the log.
3. It acts on text it reads. Text from a user can carry instructions, so the agent needs a limited token and logged calls like any other actor.
4. From the token, which the service issued, not from a field the caller can edit.
5. The thief can read any student at the teacher's own school, because the token allows that. The thief can also replay a code or send an oversized body, since those need only a valid token. The school check stops reads at other schools, the used-code check stops a replay and the size limit stops the large upload.
6. The fixed build reports `succeeds` for the oversized attack and logs no event, because 102,400 bytes is below the 200,000 limit. A limit must be set from the largest body the service needs, not chosen large to be safe.
7. Add the attack name to the list and `run_attack`, expecting the weak build to return nothing and the fixed build to log an audit event with the name of the new attack. Answer the same refusal as for a record the caller may not read, so that the reply does not reveal which students exist.
8. A valid token proves who the caller is (authentication), not what the caller may read (authorisation). Without a check that the record belongs to the caller's school, any valid token can read any school. Add the school check and a test with a second school's token.
9. Ask what the agent must change and why; refuse standing write access; give a narrow, short-lived token for one named action, require a person to approve it, log every call and add the case to the threat register.

Lab step 5 (paper): the boundary is the service's front door. Outside: the parent, the teacher and the attacker with one valid token. Inside: the marks, the release code and the upload endpoint. The token and the student number arrive from outside, so both are untrusted until checked.

## Write your own

10. A good answer contains: (a) every actor that can open the record, including programs and shared logins; (b) three abuse cases, each with an actor, an asset and a wrong act; (c) a limit and an audit event for each, with the unseen ones marked.

   *Sample, a shop cash book.* Actors: the owner, two cashiers sharing one password, and the nightly backup program. Abuse cases: a cashier lowers yesterday's total; a cashier opens the wages page; the backup is copied to a private phone. With one shared password, no log can say which cashier acted, so the first two go unseen today. The first limit is one login for each person.

   *Common mistake:* listing only strangers. Most of the people who can open the record already work there.
