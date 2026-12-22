# F1 answer key

Chain: app, network, mobile-money service, ledger, notification. Run
`python -m labs.f01_system.transfer`.

| Part switched off | What the sender sees | Money moved? |
|---|---|---|
| app | app_will_not_open | no |
| network | request_timed_out | no |
| mobile_money_service | service_unavailable | no |
| ledger | payment_refused_no_money_moved | no |
| notification | paid_but_no_receipt | yes (the sender must check the balance) |

A failure before the ledger moves nothing. A failure after it moves money and
hides the proof: this is why the receipt is a separate, retryable step.

## Exercises in the chapter

Exercise 1: a boundary is the line between the system and everything else. An input is
something that crosses the line into the system. A flow is the movement of something between
two components. Wrong answer: "a flow is an arrow", which does not say what moves.

Exercise 2: app, network, mobile-money service, ledger, notification. Wrong answer: putting
the notification before the ledger. The receipt can be sent only after the money has moved.

Exercise 3: a failure, because the cable stops doing what it promised and nobody designed it
to be cut. Wrong answer: "a mistake", which would be an error made by a person who built the
system.

Exercise 4: parts: the driver, the bus, the route and the stops. Two inputs: children who get
on, and a message from a parent. Two outputs: children at the school gate, and a notice that
the bus is late. Wrong answer: "the road" as a part. The road is outside the boundary,
because the school does not control it.

Exercise 5: the sender sees that the payment is held or refused. No money moves, because the
check comes before the ledger. Wrong answer: "the money is lost". Nothing can be lost before
the ledger records a change.

Exercise 6: steadying: when the queue grows, the service accepts fewer new requests, so the
queue shrinks. The input that falls is new requests. Running away: a slow service makes users
press Send again, so it slows further. The input that rises is repeated requests. Wrong
answer: calling the first loop "bad" because it refuses people. A loop steadies when it
shrinks the gap.

## Write your own

A good answer has a boundary with something named outside it, five parts, and one row for each
part that says what a person sees, whether the money or goods moved, and what to do about it.

Sample: a water kiosk that sells 20-litre cans at 200 shillings. The boundary goes round the
kiosk, and the town water main is outside.

| Part switched off | What the buyer sees | Money moved? | What the design must do |
|---|---|---|---|
| Pump | Water until the tank is empty | Yes, for the cans that were filled | Check the tank level each morning |
| Tank | No water | No | Say so on a board before people queue |
| Tap | No water, although the tank is full | No | Keep a spare tap |
| Seller | A closed kiosk | No | Name a second seller |
| Sales book | Water as usual | Yes, but 200 shillings has no record | Write the sale before the can is filled |

Common mistake: writing "it stops working" in every row. The table is useful only when each row
says what the person outside can see.
