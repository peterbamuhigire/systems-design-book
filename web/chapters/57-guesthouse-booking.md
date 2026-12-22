---
title: "Booking guesthouses near national parks"
description: "Stop double booking, book nights together, search with bitmaps and set overbooking. A worked example, plain explanations and a lab to run yourself."
chapter: 57
part: 6
needs: [12, 22, 55]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-22
---

*Needs: [Chapter 12](ch:12) (a unique key and a transaction), [Chapter 22](ch:22) (an index finds rows without reading them all) and [Chapter 55](ch:55) (a hold that expires, and a checkout in steps). You will meet: room-night row, availability bitmap, overbooking. Time: about 1.5 hours to read, 1 hour for the lab.*

![On the veranda of a guesthouse a woman holds up one key. Two families with suitcases and bags have arrived in the yard and both look at the key. Their cars stand behind them, with dry grassland and hills beyond.](../images/ch57-opening.svg)

**Opening picture.** One key, two families, the same night. The booking site must sell each room once and tell the second family before they travel.

## 57.1 The problem: Sell each room-night once, search thousands of rooms fast and decide how far to overbook

Family-run guesthouses near the national parks have a few rooms each and little time for paperwork. A booking site lists them; visitors search a park area for rooms free on their dates and book one to four nights. In the dry season the most popular weeks sell out within seconds of opening, many visitors search at once, and some who book never arrive.

The site must never sell one room-night twice, must not leave nights held by bookings that failed halfway, must answer searches over thousands of rooms quickly, and must decide whether to accept a few more bookings than rooms. The question: how does the site sell each night once, find free rooms fast and choose how many extra bookings to accept?

## 57.2 Learning goals: Stop double booking, book nights together, search with bitmaps and set overbooking

By the end of this chapter you will be able to:

- prevent double booking with a unique key on room and night;
- show why a multi-night booking must be one transaction;
- search availability with bitmaps, one operation per room;
- find every possible stay in a room's year with shifts and ORs;
- choose how far to overbook from no-show rates and costs.

## 57.3 Core ideas: A row for each room-night, a bitmap for search and a measured overbooking

**Room-night row.** One row for one room on one night, keyed by (room, night) with a unique constraint. Store availability as these rows. A second insert for the same room-night fails instead of silently overwriting.

*All nights or none.* A three-night booking inserts three rows. If the third clashes, the first two must be undone; inserting them in one transaction does that automatically. Inserting them one at a time leaves orphan nights that block other guests.

This is drawn in Figure 57.1.

![Two columns show the same room on nights 2 to 6. Guest 2 already holds night 5 and guest 1 asks for nights 3 to 5. Left, night by night: night 3 is taken, night 4 is taken, and night 5 clashes, marked with a cross. Nights 3 and 4 stay taken with no guest coming, two orphans that block other guests. Right, in one transaction: the three nights are inserted together, night 5 clashes and all three are undone, so nights 3 and 4 are free again. In the lab, night by night makes 116 bookings and leaves 17 orphan room-nights; one transaction makes 123 and leaves none.](../images/ch57-figure-57-1.svg)

**Figure 57.1.** Two guests want the same room on night 5. Taken night by night, the failed booking leaves two nights blocked; in one transaction it leaves none. Source: section 57.3 and the lab in section 57.7.

**Availability bitmap.** One bit per room per night (1 = taken), kept for search. A stay is free when the room's bitmap AND a mask of the stay's nights is zero. A year for 12,000 rooms fits in about half a megabyte. To find every possible stay of k nights in a room's year, shift the bitmap right by 0 to k − 1 nights and OR the shifts together. Any night still 0 is a night on which a stay can start.

**Overbooking.** Accepting more bookings than there are rooms, because some guests never arrive. If a tenth of guests never arrive, a full house leaves rooms empty. Accepting a few more bookings fills them, at the risk of turning away a guest who arrives to no room.

*Takeaway.* Give each room-night its own unique row, insert a stay's nights in one transaction, and search with one AND on a bitmap, so no night is double-booked or orphaned.

## 57.4 Worked example: One AND shows that a room is free on nights 3 to 5 and taken on night 6

A room's bitmap for nights 0 to 7, night 0 on the right; nights 1, 2 and 6 are taken. Table 57.1 tests two stays.

**Table 57.1.** One AND tells whether a stay's nights are free

|  | Night 7 … 0 | Result |
| --- | --- | --- |
| Room | 0100 0110 |  |
| Stay, nights 3 to 5 | 0011 1000 |  |
| Room AND stay | 0000 0000 | zero: free |
| Stay, nights 5 to 7 | 1110 0000 |  |
| Room AND stay | 0100 0000 | not zero: night 6 is taken |

The mask for k nights from night f is ((1 << k) − 1) << f; one AND answers for the whole stay.

*Steps to check the table.*

1. For nights 3 to 5, k = 3 and f = 3, so the mask is (8 − 1) << 3 = 7 << 3 = 0011 1000.
2. The room is 0100 0110, and ANDing it with 0011 1000 leaves 0000 0000, so the stay is free.
3. For nights 5 to 7, the mask is 7 << 5 = 1110 0000, and the AND leaves 0100 0000, so night 6 is taken.

*Try it with.* Use the same room (0100 0110) and a stay of nights 2 and 3. Write the mask, do the AND and say which night, if any, clashes.

## 57.5 Trade-offs in practice: Rows or bitmaps, holding or refusing, how much to overbook and one site or many

- *Rows or bitmaps.* Rows with a unique key are the truth; bitmaps are a fast copy for search, rebuilt from booking events and re-checked at booking time.
- *Holding or refusing.* A hold during payment avoids losing the room but blocks it; refusing a clashing request and retrying another room is simpler. Choose a hold that expires when payment is slow and rooms are scarce; choose refusing when payment is quick or rooms are plentiful.
- *Overbooking.* Fewer empty rooms against angry guests; set it from the measured no-show rate. Choose this when the site has a measured no-show rate and a plan for the guest turned away; choose to book exactly to capacity when no-shows are rare or a turned-away guest is costly.
- *One site or many.* Guesthouses list on several sites; without a shared calendar, two sites can sell the same night.

## 57.6 Common mistakes: Four ways a booking site sells a night twice or leaves one stranded

- *Checking availability, then inserting.* The gap sells nights twice.
- *Inserting nights one by one.* A clash leaves orphans.
- *Searching the booking table for every query.* Thousands of rooms times every booking.
- *Overbooking by a fixed number.* The right number depends on the no-show rate and the costs.

## 57.7 The lab: Book, search and overbook

*Goal.* Take 1,000 booking requests for 10 rooms within one second three ways; search 1,800 rooms for a 3-night stay by booking lists and by bitmaps; compute empty rooms and turned-away guests for 20, 22 and 24 bookings on 20 rooms.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch57_guesthouse_booking/booking_lab.py` in the companion repository. In Part A each request reads availability and writes 5 ms later. Part B's rooms are about 60% booked over a year. Part C's figures are exact expectations. Random choices use a fixed seed.

The two searches:

```python
def search(lists, bitmaps, first, k, room_ids, method):
    """Rooms free for k nights from `first`. Returns (free rooms, comparisons)."""
    free, work = [], 0
    if method == "list":
        last = first + k - 1
        for r in room_ids:
            ok = True
            for a, b in lists[r]:
                work += 1
                if a <= last and b >= first:
                    ok = False
                    break
            if ok:
                free.append(r)
    else:
        mask = ((1 << k) - 1) << first
        for r in room_ids:
            work += 1
            if bitmaps[r] & mask == 0:
                free.append(r)
    return free, work
```

*Steps.*

1. Run `python -m labs.ch57_guesthouse_booking.booking_lab`.
2. Compare doubles, orphans and bookings in Part A; free rooms and comparisons in Part B; empty rooms and turned-away guests in Part C.
3. Triple the requests and double the no-shows: `--requests 3000 --no-show 0.2`.
4. On paper, find every possible 3-night stay in one room's year by shifting and ORing its bitmap (exercise 6).

*Results to expect.* Table 57.2 gives the results (from the lab, default seed).

**Table 57.2.** Lab results: book, search and overbook

| Run | Result |
| --- | --- |
| Part A, check then insert | 157 bookings; 90 room-nights sold twice |
| Part A, night by night | 116 bookings; 17 orphan room-nights |
| Part A, one transaction | 123 bookings; no doubles, no orphans |
| Part B, booking lists | 277 rooms free; 107,345 comparisons |
| Part B, bitmaps | 277 rooms free; 1,800 comparisons; 535 KB for 12,000 rooms |
| Part C, 20 / 22 / 24 bookings | empty 2.00 / 0.64 / 0.12; turned away 0.00 / 0.44 / 1.72 |
| `--requests 3000 --no-show 0.2` | 247 sold twice; 49 orphans; 134 clean bookings; 24 bookings: 1.22 empty, 0.42 turned away |

Only the transaction is both safe and clean; bitmaps answer the search with 60 times fewer comparisons. Two extra bookings on 20 rooms cut empty rooms by two-thirds at the cost of turning away about 0.44 guests a night.

*When your result differs.* Requests and inventory use fixed seeds, so Table 57.2 must match exactly. If it differs, check that you left `--requests` and `--no-show` at their defaults; only the last row changes them.

*Limits of the lab.* The requests, rooms and no-shows are made up, and the 5 ms gap stands in for a real database. The lab has no payment step, no cancellations, no several-site calendars and no guest who arrives to a full house.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can trace how an orphan night is left behind.
- [ ] I can work the bitmap example by hand.
- [ ] I can say why 24 bookings is too many at 10% no-shows.

## 57.8 Exercises and review questions: Recall the mechanisms, test stays against a bitmap, extend the lab

The answers are under Chapter 57 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. How does a unique key prevent double booking?
2. Why must a multi-night booking be one transaction?
3. How does a bitmap answer "is this room free for these nights?"

*Apply*

4. A room's bitmap for nights 0 to 7 is 0010 0101 (nights 0, 2 and 5 are taken). Using the mask ((1 << k) − 1) << f, test a stay of nights 3 to 4, a stay of nights 1 to 3 and a stay of nights 5 to 6. Which are free, and which night blocks each of the others?

*Extend the lab*

5. When a transaction is refused, read again and try another free room. How many more bookings are made?
6. Find every night a 3-night stay could start in each of 1,800 rooms by shifting and ORing bitmaps. How many steps, against checking night by night?
7. An empty room costs 60 and a turned-away guest 150. How many bookings should 20 rooms accept at 10% and at 20% no-shows?

*Diagnose*

8. A team sets overbooking from the average no-show rate of 10% and keeps it all year. Peak season no-shows are 20%. They say the cost of empty rooms and turned-away guests is the same either way. Find the error.

*Interview question*

9. "Design a booking site for small guesthouses near national parks that never double-books a room."

*Write your own*

10. Choose a room, hall or vehicle that is booked by the day. Write its next eight days as a bitmap and test two three-day requests with a mask and one AND. Then find its no-show rate and say whether you would overbook.

## 57.9 Design record: A decision record for the booking site

The artefact here is a decision record (template in Appendix A). Table 57.3 fills one from the lab results and the answer-key extensions.

**Table 57.3.** Decision record for the booking site

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Double booking | A unique key on (room, night), with no check-then-insert | Check-then-insert sold 90 room-nights twice; the key sells none (from the lab) | Never; the key stays |
| Booking | All of a booking's nights in one transaction; on a refusal, read again and try another room | 123 bookings with no doubles and no orphans, against 116 bookings and 17 orphan room-nights one night at a time; retrying another room makes 127 (from the lab and the answer-key extensions) | Bookings span more than one database |
| Search | A bitmap per room, rebuilt from booking events and re-checked against the rows at booking time | 1,800 comparisons against 107,345 for 1,800 rooms, and 535 KB for 12,000 rooms (from the lab) | The bitmap drifts from the rows, or rooms outgrow memory |
| Overbooking | 21 bookings on 20 rooms at 10% no-shows; 23 at 20% | With an empty room at 60 and a turned-away guest at 150, the average cost is 89 at 21 bookings against 120 at 20, and 134 at 23 against 240 at 20 (from the answer-key extensions) | The measured no-show rate or either cost changes |

Now do the same for your own system.

## 57.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Keep the booking rows as the truth and treat every bitmap as a copy that can be rebuilt ([Chapter 22](ch:22)). Give a guest in the middle of paying a hold that expires, and release it when it does ([Chapter 55](ch:55)). Guesthouses list on several sites, so share one calendar, or the same night is sold on two. Measure the no-show rate for each guesthouse and each season, and set overbooking from it. Plan what happens to a guest who arrives to no room: a nearby room at the site's cost, and an apology.

*Review checklist.*

- Is there a unique key on (room, night)?
- Does a booking take all its nights in one transaction?
- Is a bitmap only a copy, re-checked against the rows at booking time?
- Is overbooking set from the measured no-show rate and the two costs?
- Is there a plan for a guest who arrives to no room?

*Failure stories.* The lab's own check-then-insert sold 90 room-nights twice in one second, and inserting night by night left 17 orphan room-nights holding rooms for bookings that never completed (from the lab, default seed). Source: the lab, not an outside incident.

*Further reading.* Martin Kleppmann, *Designing Data-Intensive Applications*, O'Reilly, 2017, [Chapter 7](ch:7) (transactions and atomicity). Chapter 55 covers holds that expire and checkout sagas.

## 57.11 Summary: A unique key, one transaction and a bitmap sell each night once

- Key availability by (room, night) and take a booking's nights in one transaction.
- Search with bitmaps; book against the rows.
- Overbook from measured no-shows and the costs of each kind of mistake.

Further reading: Martin Kleppmann, *Designing Data-Intensive Applications*, O'Reilly, 2017, [Chapter 7](ch:7) (transactions and atomicity). [Chapter 55](ch:55) covers holds that expire and checkout sagas.
