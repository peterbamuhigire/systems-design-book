# Chapter 86 answer key

Run `python -B -m labs.ch86_interfaces.interfaces`.

| Item | Result |
|---|---|
| Original menu | 11 key presses to send money; dead end `bad_amount` |
| Redesign | 5 key presses; no dead end; every error message says what to do next |
| Six scripted users, before | 59 steps, 5 errors, 4 complete |
| Six scripted users, after | 32 steps, 2 errors, 6 complete |
| Margin the test demands | steps at most 65 per cent of before; errors at most half |
| SMS parts | 161 plain characters need 2 parts; 71 Ethiopic characters need 2 (70 per part in UCS-2) |

Modelling choice: the users' first tries differ between menus because the new prompts show an example and the messages tell them what to do. Limits (182, 160, 70) are NOT_ASSESSED against 3GPP TS 23.038 and TS 22.090; K16-03 must check them.
