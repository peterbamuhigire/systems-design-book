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

## Chapter 86 exercises (template form)

1. USSD is a text menu on a session over the phone network, with no app to install. SMS is a text message of one or more parts, with no session.
2. A dead end is a screen that is not final and offers no key or entry to go forward or back. The original menu has one, `bad_amount`. A navigation map draws each screen as a box and each key as an arrow; a box with no arrow out is a dead end.
3. Because the user must know the next move. "Invalid" leaves the user stuck; "Enter digits only, for example 5000." tells them what to do.
4. It fails. 183 characters is one over the USSD limit of 182.
5. Two parts: 161 plain characters pass the 160-character limit of one part.
6. For example "Enter digits only, for example 5000." It names the next action. For a user with low literacy, use short common words and one instruction per line; test the same screen on a low-end phone; and write the message in each language the user reads, not only the first.
7. `amount from --amount: Amount must be 500 to 500000 shillings. Enter it again.`
8. `message from --message: ['does not say what to do next']`.
9. `SMS parts from --sms: 1`: five plain characters fit one part.
10. One Ethiopic letter forces the wider alphabet, whose part holds 70 characters, so 150 characters need 3 parts (150 / 70 rounded up), three times the cost and delivery. Count parts for the alphabet the user will read, not for English.
11. Count steps to the goal, remove screens that ask what the system could know, show an example in each prompt, make each error say what to do next, then test the same scripted users on both menus and compare steps, errors and completions.
12. The five users are vendors who really use the menu, ideally from each user group. Each gets one task, such as sending 5000 shillings to a given number, on a paper copy. Write down where each user stops, which key they press, what they say and each error. Fix the worst problems, then test again with new users. Five is a start: rarer problems need more users (Nielsen and Landauer, 1993).
