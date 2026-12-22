# Chapter 57 answer key: Booking guesthouses near national parks

## Lab steps

- **Step 2.** With 1,000 requests for 10 rooms over a 30-night season arriving within one second, checking availability and then writing 5 ms later makes 157 bookings but sells 90 room-nights twice. Inserting (room, night) rows one at a time under a unique key sells nothing twice, makes 116 bookings and leaves 17 orphan room-nights: nights inserted before a clash on a later night, held by bookings that never completed. Inserting all nights in one transaction makes 123 bookings with neither doubles nor orphans. Searching 1,800 rooms for 3 free nights from night 200 finds the same 277 rooms by walking booking lists (107,345 comparisons) and by bitmaps (1,800 comparisons, one AND per room); bitmaps for all 12,000 rooms for a year take 535 KB. With 20 rooms and 10% no-shows, accepting 20 bookings leaves 2.00 rooms empty on average; 22, 0.64 empty and 0.44 guests turned away; 24, 0.12 empty and 1.72 turned away.
- **Step 3.** With `--requests 3000 --no-show 0.2`: check-then-insert sells 247 room-nights twice, night-by-night leaves 49 orphans, the transaction makes 134 bookings cleanly; with 20% no-shows, accepting 22 bookings leaves 2.46 rooms empty and turns away 0.06 guests, 24 leaves 1.22 empty and turns away 0.42.

## Recall

1. Two requests both see the room free, then both write; a unique key on (room, night) makes the second write fail instead of overwriting.
2. All of a booking's nights must be taken together or not at all; otherwise a clash on a later night leaves the earlier nights held by a booking that does not exist.
3. One bit per room per night; a stay is free when the room's bitmap AND a mask of the stay's nights is zero, one operation per room.

## Apply

4. Stay of nights 3 to 4: mask (3 << 3) = 0001 1000; room 0010 0101 AND mask = 0000 0000, so it is free. Stay of nights 1 to 3: mask (7 << 1) = 0000 1110; AND = 0000 0100, so night 2 blocks it. Stay of nights 5 to 6: mask (3 << 5) = 0110 0000; AND = 0010 0000, so night 5 blocks it.

## Extend the lab

5. Measured with `python -m solutions.ch57_guesthouse_booking.extensions`: when a transaction is refused, reading again and trying another free room raises bookings from 123 to 127, still with no doubles or orphans.
6. Measured: shifting each room's bitmap by 0, 1 and 2 nights and ORing the results marks every night a 3-night stay cannot start; 5,400 shift-and-OR steps find all 103,810 possible 3-night stays across 1,800 rooms, against 1,960,200 night checks done one by one.
7. Measured, with an empty room costing 60 and a turned-away guest 150: at 10% no-shows, accepting 20 to 25 bookings costs 120, 89, 104, 167, 266 and 385 on average, cheapest at 21; at 20% no-shows, 240, 194, 156, 134, 135 and 165, cheapest at 23. The right amount of overbooking follows the measured no-show rate and the two costs.

## Diagnose

8. The best number of bookings to accept depends on the no-show rate and the two costs, so it moves with the rate. At 10% the cheapest is 21 bookings for 20 rooms; at 20% it is 23 (Extend 7). Keeping 21 in peak season leaves rooms empty and loses income. Measure the rate per season and recompute.

## Interview question

9. Guesthouses manage rooms and rates; availability is held as one row per (room, night) with a unique key, and a booking inserts all its rows in one transaction, with a hold that expires if payment does not complete (Chapter 55). A search index per park area holds bitmaps per room, updated from booking events, so searches never touch the booking database; results are re-checked at booking time. Payments go through mobile money or cards with idempotency keys; confirmations go by SMS and email. Guesthouses with poor internet can confirm bookings from a phone, and a calendar sync with other sites prevents double booking across channels.

## Write your own

10. A good answer contains: (a) an eight-bit bitmap with day 0 on the right; (b) two masks, two ANDs and the day of any clash; (c) a no-show rate from past bookings and a decision that weighs an empty day against a customer turned away.

Sample: a church hall is taken on days 0 and 4: 0001 0001. Days 1 to 3 have the mask 0000 1110 and the AND is zero, so they are free. Days 3 to 5 have the mask 0011 1000 and the AND is 0001 0000, so day 4 clashes. Of the last 40 bookings, 2 did not come (5%). With one hall there is no other room to offer, so do not overbook.

The common mistake is to shift the mask by the wrong number of days. Day 0 is the bit on the right, so a stay that starts on day 3 is shifted by 3.
