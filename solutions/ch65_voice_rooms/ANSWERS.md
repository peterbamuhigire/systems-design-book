# Chapter 65 answer key: Community voice-chat and call-in platform

## Lab steps

- **Step 2.** With 200,000 listeners in 2,000 rooms (the biggest has 24,559) on 50 gateways of 5,000 connections, placing connections by hashing the user keeps the busiest gateway at 4,192 but a message to the biggest room must go to all 50 gateways (43.7 on average per room message); hashing the room keeps every room on 1 gateway but puts 30,486 connections on one; placing by room and spilling to the next gateway when one is full keeps every gateway at or under 5,000, with the biggest room on 16 gateways and 6.6 on average. In a 10-person call at 32 kbit/s, a mesh makes each phone send and receive 288 kbit/s (largest call on a 250 kbit/s uplink: 8); a forwarding server (SFU) makes each phone send 32 and receive 288 (largest call 32, limited by the 1,000 kbit/s downlink); a mixing server (MCU) makes each phone send and receive 32 but must decode and encode 20 streams. A call-in show with 4 speakers and 5,000 listeners sends 640 Mbit/s if every speaker is forwarded to everyone, 320 Mbit/s forwarding only the two loudest, and 160 Mbit/s sending one mixed stream.
- **Step 3.** With `--gateways 80 --uplink-kbps 100`: by user, the busiest gateway holds 2,575 and the biggest room touches all 80; by room with spill, the busiest holds 5,000 and the biggest room touches 8 (2.5 on average); on a 100 kbit/s uplink a mesh call can hold only 4 people, while SFU and MCU calls are unchanged.
- **Step 4.** Paper step. A pair of phones needs a relay when a direct path cannot be opened, as when one of them sits behind a strict NAT; every other pair connects directly. Phones behind strict NATs still need a relay to reach an SFU if the SFU cannot be reached directly, but each phone makes one connection to the server instead of one per person, so far fewer relayed streams are needed.

## Recall

1. Each listener keeps one long-lived connection to a gateway; a message to a room must reach every gateway holding one of its listeners, so placing a room's listeners on few gateways makes room messages cheap, as long as no gateway is overloaded.
2. In a mesh every phone sends its audio to every other; an SFU receives one stream from each phone and forwards copies; an MCU decodes and mixes, sending each phone one stream.
3. Listeners only receive, so the show's servers send each listener either every speaker, the loudest few, or one mix; egress grows with listeners × streams per listener.

## Apply

4. In a mesh a phone sends n − 1 streams, so (n − 1) × 32 ≤ 100 gives n − 1 ≤ 3.1, so 3 and the call holds 4 people. In an SFU the phone sends one stream (32 ≤ 100) and receives n − 1, so (n − 1) × 32 ≤ 600 gives n − 1 ≤ 18.75, so 18 and the call holds 19 people. The weak uplink stops the mesh at 4; the downlink stops the SFU at 19.

## Extend the lab

5. Measured with `python -m solutions.ch65_voice_rooms.extensions`: placing listeners room by room, biggest rooms first, keeps the busiest gateway at 5,000, puts the biggest room on 5 gateways (the fewest possible) and averages 1.8 gateways per room message. Reserve room for big rooms before small ones fill the gateways.
6. Measured: across 1,000 five-person mesh calls, with 15% of people behind strict NATs, 178 Mbit/s must go through relays; an SFU carries all 800 Mbit/s of those calls but needs no separate relays, as long as every phone can reach the server.
7. Measured: one server with 1 Gbit/s of egress feeds 7,812 listeners when it forwards all four speakers, 15,625 forwarding the two loudest, and 31,250 sending one mix.

## Diagnose

8. The SFU removes the uplink limit, not the downlink one. Each phone still receives one stream for every other person, so n − 1 streams × 32 kbit/s must fit its downlink: with 1,000 kbit/s the largest call is 32 (step 2, and worked example 65.4). Beyond that, send the loudest speakers or one mix, as an MCU does.

## Interview question

9. Listeners connect to gateways chosen by a placement service that keeps each room on as few gateways as capacity allows, with spill and room-level reservations for scheduled shows. Signalling (join, raise hand, speaker changes) goes over those connections (Chapter 24). Small group calls use SFUs in each region; big shows send speakers' audio to an SFU that mixes or picks the loudest few and fans out to listener-facing edge servers, so egress grows with listeners, not speakers × listeners. Callers on poor networks fall back to a phone-number dial-in bridged into the room; shows are recorded for replay, and moderation can mute or remove a caller at once.

## Write your own

10. A good answer contains: (a) the number of people and both link speeds; (b) the largest calls, whole streams in the uplink plus 1 for a mesh and whole streams in the downlink plus 1 for an SFU; (c) a choice and the megabytes in an hour, sent and received.

Sample: a savings group has 12 members with 200 kbit/s up and 800 kbit/s down. A mesh holds 6 + 1 = 7 people and an SFU 25 + 1 = 26, so use an SFU. Each phone sends 32 and receives 11 × 32 = 352 kbit/s, 384 in all, which is 384 × 3,600 ÷ 8 ≈ 173 MB an hour. If the server forwards only the two loudest voices, it is 96 kbit/s, about 43 MB.

The common mistake is to forget that a phone does not send to itself. The number of streams is one less than the number of people.
