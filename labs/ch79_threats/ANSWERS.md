# Chapter 79 answer key

| Attack | Weak build | Fixed build | The fix |
|---|---|---|---|
| change_identifier (parent of S1 asks for S2) | succeeds | blocked | check the caller owns the record |
| replay_token (same one-time code twice) | succeeds | blocked | mark the code used |
| read_other_school (teacher A asks for school B) | succeeds | blocked | check the school of the record |
| oversized_request (100 times the limit) | succeeds | blocked | refuse bodies over 1024 bytes |

Each fixed hole leaves one audit event with the event name and outcome, and never a mark. Legitimate reads still work on both builds.
