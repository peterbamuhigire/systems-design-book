---
title: "Interfaces people can use"
description: "Eleven key presses to send money, and a dead end. Fit the screen, map the paths, write the message, measure the change, then test it in a lab."
chapter: 86
part: 8
needs: [F3, 28, 77]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter F3](ch:F3) (text is bytes under an encoding), [Chapter 28](ch:28) (a client asks and a server answers) and [Chapter 77](ch:77) (a requirement names the real constraints of the user). You will meet: Unstructured Supplementary Service Data (USSD), short message service (SMS), navigation map, input validation, error message, low literacy, step count, quick usability test. Time: about 1.5 hours to read, 1 hour for the lab.*

![At dusk a tired woman sits on the bench of a bus shelter with a bag beside her and frowns at an orange keypad phone in her hand. Across the road a man waits under a street lamp and a minibus passes.](../images/ch86-opening.svg)

**Opening picture.** The day was long, the light is going and the phone has refused without saying why. The screen has to work for her.

## 86.1 The problem: Eleven key presses to send money, and a dead end

A mobile-money menu takes eleven steps to send a payment, each a key press or a typed entry. At the amount screen, a user who types 50 sees the word Error and nothing else. There is no key to go back and no hint that the lowest amount is 500. The user dials again, and many do not. What would a menu look like that a tired stranger on a basic phone can finish, and how would its owner show that it really helped?

## 86.2 Learning goals: Fit the screen, map the paths, write the message, measure the change

By the end of this chapter you will be able to:

- fit a USSD or SMS screen inside its character limit and count the steps to a goal;
- draw a navigation map and find the dead ends in it;
- write validation rules and error messages that tell the user what to do next;
- design for low literacy, low-end phones and more than one language;
- measure steps and errors for the same scripted users before and after a redesign.

## 86.3 Core ideas: A road sign for a tired stranger

Think of a road sign. It is read at speed by someone who is tired and does not know the road. It has a few words, a clear next move and no way to mislead. A phone screen in the field is read the same way, on a small display, in the sun, often in a second or third language.

**USSD.** Unstructured Supplementary Service Data: a short text menu that a phone opens over the mobile network by dialling a code such as `*165#`. It needs no app and no data plan, and it works on the cheapest handset. The session is short, and each screen has a small character budget.

**SMS.** Short Message Service: a text message sent over the mobile network. One message part holds a fixed number of characters, and a longer text is cut into several parts, each billed and delivered on its own. Unlike USSD, an SMS has no session: the user reads it later.

The limits in Table 86.1, which the lab uses, differ by alphabet, because a letter outside the basic Global System for Mobile Communications (GSM) set forces a wider encoding ([Chapter F3](ch:F3)).

**Table 86.1.** Screen text limits for USSD and SMS, with source and as-of date

| Channel | Limit | Why it matters | Source and as-of date |
| --- | --- | --- | --- |
| USSD screen | About 182 characters | A longer screen is cut or refused | 3GPP TS 23.038, 22 Dec 2026 |
| SMS part, basic GSM letters | 160 characters | Plain text fits one part | 3GPP TS 23.038, 22 Dec 2026 |
| SMS part, wider alphabet | 70 characters | One Ethiopic or Arabic letter makes the whole message use it | 3GPP TS 23.038, 22 Dec 2026 |

The first two figures come from packing 7-bit letters: 160 bytes hold 182 of them and 140 bytes hold 160. The third is the same 140 bytes at two bytes a letter. An operator may set a lower limit, so check yours before you rely on one. The lab counts parts in a simplified way and ignores the extra header that real long messages carry.

**Navigation map.** A drawing of every screen of a menu and every move between screens. It shows how many steps a goal takes and where a user can get stuck. Figure 86.1 draws the original and the redesigned menu side by side.

![Two maps side by side, each read from the top. The original menu has 13 screens and needs 11 steps to send money: start, type, network, phone, confirm_phone, amount, confirm_amount, pin, fee, reason, receipt, sent. From amount, a bad amount leads to bad_amount, a dead end with no way forward or back. A wrong entry at phone or pin shows the same screen again. The redesigned menu has 6 screens and needs 5 steps: start, phone, amount, confirm, pin, sent. A wrong entry at phone, amount or pin shows the same screen again with a message, and answering no at confirm goes back to start. A tick marks the last screen of each map, sent.](../images/ch86-figure-86-1.svg)

**Figure 86.1.** A map shows dead ends and long paths at a glance. The old menu has a screen with no way out, and the new one has none. Source: section 86.3.

A dead end is a screen that is not final and offers no way forward or back. The map makes it visible at once, and a script can find it.

**Input validation.** A check that what the user typed is acceptable, made before the system acts on it. Validation protects the system, and a good one also helps the user, by naming what is wrong.

**Error message.** The text shown when validation fails. A good one says what happened and what to do next. "Invalid" says only that something is wrong. "Enter digits only, for example 5000." says what to do.

**Low literacy.** A reading ability that makes long words, long sentences and unfamiliar terms hard. It is common, it is not a measure of intelligence, and it shapes the design: short words, an example in every prompt, numbers instead of typed words, and the user's own language where the system can offer it.

**Step count.** The number of key presses or entries a user makes to reach a goal. Fewer steps mean fewer chances to slip and fewer people who give up. A step the system could answer for itself is a cost with no benefit.

**Quick usability test.** A short test in which a few real users try to finish a task on a paper sketch or a clickable prototype while you watch and note where they stop or err. Test with about five users from each user group, fix what they trip on, then test again. A model by Nielsen and Landauer (1993) found that a handful of users uncovers most of the common problems in a design. Rarer problems need more users, so treat five as a start. Keep the wording and the keys the same across USSD, SMS and the app, so that a user who learns one channel is not lost in another. Example: five market vendors dial a paper copy of the USSD menu and try to send money.

Low-end phones add a last limit. They have small screens, no touch and no app store. A design for them uses plain text, short screens and keys the phone really has.

*Takeaway.* Validate input and name what is wrong, write errors that say what to do, use short words and few steps, and design for the cheapest phone your users carry.

## 86.4 Worked example: Sending money in five steps

The original menu asks several questions before the user reaches the money: the kind of transfer, the network, a confirmation of the number and more. The lab replays one clean session on it: eleven steps. Walk through the redesign.

1. *Cut menu depth.* The start screen lists seven services. The redesign lists three and a More key, so the choice is small.
2. *Remove questions the system can answer.* The original asks whether the receiver is on the same network. The redesign takes the number and works that out itself. It also drops the reason for the payment.
3. *Show an example in every prompt.* "Phone number" becomes "Receiver's phone, 10 digits, for example 0771234567".
4. *Make each error say what to do.* The original answered every failure with Invalid, bad or Error. Table 86.2 sets the messages side by side.
5. *Leave no dead end.* An error returns the user to the same prompt to try again.

**Table 86.2.** Error messages before and after the redesign

| Where | Before | After |
| --- | --- | --- |
| Phone number | Invalid | Enter 10 digits, for example 0771234567. |
| Amount typed as 50 | Error (a dead end) | Amount must be 500 to 500000 shillings. Enter it again. |
| Amount with a letter | Error (a dead end) | Enter digits only, for example 5000. |
| PIN | Invalid | Enter your 4 digit PIN. |

The minimum and maximum amount here, 500 and 500000 shillings, are values for this example, not the rules of any real operator.

*Steps to check the gain.*

1. Read the steps for one clean session: 11 before.
2. Read the totals for six users: 59 steps before, 32 after.
3. Divide: 32 / 59 is about 54%, under the 65% the lab's test asks for.

*Try it with.* A message reads "Amount error". Rewrite it for an amount typed as 100 so that it names the next action, using the limits in Table 86.2.

## 86.5 Trade-offs in practice: Short screens cost clarity, and clever ones cost trust

- *Few steps or confirmation.* A confirm screen costs one step and prevents a wrong payment. The redesign keeps one, and drops the ones that confirm what the user has just typed. Ask for confirmation when a mistake moves money and cannot be undone; drop a confirm screen that only repeats what the user typed a moment ago.
- *Short or complete.* A screen near the limit says everything and is hard to read. A shorter one needs a second screen. Choose by the user's task.
- *One language or several.* One language is cheaper to build and test. Several widen the reach and multiply every screen, and a wider alphabet may cut the SMS limit from 160 to 70.
- *Free text or choices.* Numbered choices are hard to mistype. Free text, such as an amount, is needed sometimes and needs the strongest validation.
- *Strict or forgiving.* Strict validation protects the system. Forgiving validation accepts 5,000 as 5000 and spares the user. Decide on purpose which each field is. Validate strictly when a wrong value is costly, such as a phone number; choose forgiving for formatting that cannot change the meaning.

## 86.6 Common mistakes: Five ways a menu loses its users

- *A dead end.* An error screen with no way out sends the user back to the start.
- *A message that does not say what to do.* "Invalid" leaves the user guessing.
- *A question the system could answer.* Each one is a step that can go wrong.
- *No example.* A prompt without an example is read differently by every user.
- *Counting only the happy path.* A menu that takes five steps when nothing goes wrong and fifteen after one typing slip is not a five-step menu.

## 86.7 The lab: Measure the redesign on the same users

*Goal.* Check the screens of both menus, find the dead ends, replay scripted sessions and compare steps, errors and completions for the same six users before and after.

*Setup.* Python 3.11 or later, standard library only. The lab is `labs/ch86_interfaces/interfaces.py`; run it from the repository root with `python -m labs.ch86_interfaces.interfaces`. It makes no network call and prints the same output on every run.

*Options.* `--screen "text"` checks a screen against the USSD limit. `--sms "text"` counts SMS parts. `--amount 100` validates an amount and prints the message. `--message "Invalid"` checks that an error message names the next action. With no option the lab prints the full comparison.

*Steps.*

1. Run the command above and read the dead ends, the two single sessions and the totals for six users.
2. Run it with `--amount 100` and read the message.
3. Run it with `--message "Invalid"` and read the check.
4. Answer the exercises, then draw the navigation map of a menu you use.

*Results to expect (from the lab).*

```text
dead ends before: ['bad_amount'] | after: none
one clean session before: {'reached': 'sent', 'steps': 11, 'errors': 0}
bad amount before: {'reached': None, 'steps': 6, 'errors': 1}
six users before: {'steps': 59, 'errors': 5, 'completed': 4}
six users after:  {'steps': 32, 'errors': 2, 'completed': 6}
screens over the limit: none
SMS parts for a 161 character message: 2
message for '' -> Enter the amount in shillings, for example 5000.
message for '12a' -> Enter digits only, for example 5000.
message for '100' -> Amount must be 500 to 500000 shillings. Enter it again.
```

Table 86.3 adds up the six users.

**Table 86.3.** Steps, errors and completions for six users before and after

| Menu | Steps | Errors | Completed |
| --- | --- | --- | --- |
| Original | 59 | 5 | 4 of 6 |
| Redesigned | 32 | 2 | 6 of 6 |

The redesign cuts steps to about 54% of the original and errors from 5 to 2. The lab's test asks for at most 65% of the steps and at most half the errors, and both hold. Part of the gain comes from a modelling choice: the six users make fewer mistakes on the new menu because its prompts show an example and its messages say what to do. That is a claim about this design, and a lab cannot prove it for real people. A real test uses real users.

*When your result differs.* The lab has no random part, so the output must match exactly. If it differs, check that you ran it from the repository root with no option; if only a single-session line differs, check the `--amount` or `--message` you passed.

## 86.8 Exercises and review questions: Recall the terms, fit the screen, run the lab

The answers are under Chapter 86 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. Say what USSD and SMS are, and one way they differ.
2. What is a dead end in a menu, and how would a navigation map show one?
3. Why must an error message name the next action?

*Apply*

4. A USSD screen is 183 characters long. Does it pass?
5. A plain message is 161 characters long. How many SMS parts does it need?
6. Rewrite the message "Invalid" for a phone-number field so that it says what to do. Then say what changes for a user with low literacy who reads another language.

*Extend the lab*

7. Run `python -m labs.ch86_interfaces.interfaces --amount 100`. What does it print?
8. Run it with `--message "Invalid"`. What does the check report?
9. Run it with `--sms "hello"`. How many parts?

*Diagnose*

10. A reminder of 150 plain English letters fits one SMS part. The team sends the same text in Amharic and plans for one part per message. Find the error.

*Interview question*

11. "Users drop out of our mobile menu at the third screen. How do you find out why and fix it?"

*Plan a test*

12. Plan a quick usability test of the send-money menu: say who the five users are, what task each gets and what you will write down.

*Write your own*

13. Draw the navigation map of a form, a phone menu or a counter queue that people near you struggle with. Count the steps to the goal, redraw it with fewer, and rewrite two of its messages so that each says what to do next.

## 86.9 Design record: A screen specification with its measured change

The operator must decide whether to replace a menu that people already know. Table 86.4 gives the case in one screen specification (template in Appendix A): six screens, five steps, no dead end, and 59 steps cut to 32 for the same six users.

**Table 86.4.** Screen specification for the redesigned send-money menu

| Part | Entry | Check |
| --- | --- | --- |
| Screens | Six: start, phone, amount, confirm, PIN and sent | Each under 182 characters |
| Steps to goal | Five | Counted by the lab |
| Errors | Each names the next action | Message check passes |
| Dead ends | None | Dead-end check passes |
| Measured change | 59 to 32 steps, 5 to 2 errors for six users | Same users on both menus |
| Not covered | Real users, other languages, a low-vision test | Listed, not hidden |

Those six users are scripted. For your own menu keep the rows, but take the last measured change from real people, and check the 182 characters with your operator.

## 86.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Real menus are tested with real users on real handsets, because a lab script cannot find the screen that confuses people. Operators limit session time, and a session that times out loses the user's progress, so a long task is split. Languages multiply screens, and each needs its own length check. Teams track the share of users who finish each screen, because a drop at one screen points at the fault. Messages that carry money or a personal identification number (PIN) need care, since an SMS can be read by anyone who holds the phone.

*Review checklist.*

- Is every screen inside its character limit, in every language offered?
- Is there a navigation map, and does it show no dead end?
- Does every error message say what to do next?
- Does every prompt show an example?
- Were steps and errors measured on the same users before and after a change?
- Does the record list what was not tested?

*Failure stories.* In the lab, the original menu strands a user who types an amount of 50 at a dead end, and four of six scripted users finish it, against all six on the redesign.

*Further reading.* Dennis and others on interface design, navigation, validation and messages in systems analysis and design. Jakob Nielsen and Thomas K. Landauer, "A mathematical model of the finding of usability problems", Proceedings of INTERCHI '93, ACM, 1993, pages 206 to 213.

## 86.11 Summary: Fit the screen, map the paths, say what to do next, measure

- Keep each screen inside its limit, and count characters in every language.
- Draw a navigation map and remove every dead end.
- Write each error message to say what to do next, with an example.
- Count steps and errors on the same users before and after a change.
- Record what was not tested.
