---
title: "A community voice-chat and call-in platform"
description: "Carry live voice to thousands of listeners without a runaway bill: place connections, choose a call topology and size a show in a lab."
chapter: 65
part: 6
needs: [24, 45, 49]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter 24](ch:24) (real-time connections), [Chapter 45](ch:45) (placement) and [Chapter 49](ch:49) (streaming). You will meet: spill placement, selective forwarding unit, mixing server, mesh call. Time: about 1.5 hours to read, 1 hour for the lab.*

![In the middle a radio presenter with headphones speaks into an orange microphone. Around the studio people listen: a cook with a phone on the kitchen table, passengers in a minibus taxi, and two farmers in a field with one phone.](../images/ch65-opening.svg)

**Opening picture.** One voice, many listeners. Each new listener adds a little to the bill, so the platform must send the voice cheaply.

## 65.1 The problem: Carry live voice to thousands of listeners without a bill that grows with speakers times listeners

Community radio presenters want to host live voice rooms on phones: a morning show where listeners call in about farming prices, a youth debate, a church choir rehearsal. A popular show has tens of thousands of listeners and a handful of speakers; a committee meeting has ten people who all speak. Most people join on mobile data with a weak uplink.

The platform must decide where each listener's connection lives, how audio travels between speakers, and what each extra speaker adds to the cost of a show. The question: how can live voice reach thousands of listeners without the bill growing with speakers times listeners?

## 65.2 Learning goals: Place connections, choose a call topology and size a show

By the end of this chapter you will be able to:

- place long-lived connections on gateways so room messages touch few servers;
- explain hot rooms and spill placement;
- compare mesh, forwarding (SFU) and mixing (MCU) topologies for a group call;
- size the egress of a large show and cut it by mixing or forwarding the loudest speakers;
- say when relays are needed.

## 65.3 Core ideas: Gateways, spill placement, mesh, SFU and MCU calls and big shows

*Gateways and rooms.* Each listener holds one connection to a gateway. A message to a room ("Speaker 3 is live") must reach every gateway with one of the room's listeners. Hashing users spreads load evenly but puts every big room on every gateway; hashing rooms keeps a room on one gateway until a hit show overloads it. Placing by room and spilling to the next gateway when one is full gets close to both.

**Spill placement.** Keeping each room on one gateway until that gateway is full, then continuing on the next. A room that outgrows one gateway is a hot room. How far it spreads depends on the order of placing: the biggest room in the lab lands on 16 gateways, or on 5 when the biggest rooms are placed first.

**Mesh call.** A group call in which every phone sends its audio to every other, so each phone's uplink grows with the size of the call.

**Selective forwarding unit (SFU).** A server that receives one stream from each phone and forwards copies, so each uplink stays at one stream and the server never decodes.

**Mixing server (MCU).** A server that decodes everyone and sends each phone one mix: cheap for phones, expensive for the server. Figure 65.1 compares the three.

![Three drawings of a call of ten people, each a ring of ten phones with one phone picked out. In a mesh, lines run from it to each of the other nine phones: it sends 9 streams and receives 9. With an SFU, a server in the middle that forwards, it sends 1 and receives 9. With an MCU, a server in the middle that mixes, it sends 1 and receives 1. A table below gives, at 32 kilobits a second for each stream, what the phone sends and receives, the streams the server decodes or encodes and the largest call a phone can join with 250 kilobits a second up and 1,000 down: mesh 288, 288, 0 and 8 people; SFU 32, 288, 0 and 32 people; MCU 32, 32, 20 and as many as the server can decode.](../images/ch65-figure-65-1.svg)

**Figure 65.1.** The shape of a group call decides how much each phone sends and receives. Follow the picked-out phone: only in the mesh does it send a stream to everyone. Source: section 65.3 and the lab in section 65.7.

*Big shows.* Listeners only receive. Sending every listener every speaker multiplies egress by the number of speakers; sending only the loudest one or two, or one mixed stream, keeps it close to one stream per listener.

*Relays.* A router that hides many phones behind one shared address uses network address translation (NAT). Phones behind strict NATs cannot receive a direct connection, so in a mesh their streams must go through a relay server. With an SFU every phone already connects to the server.

*Takeaway.* Place listeners by room and spill when full, use an SFU for group calls, and size a show by listeners times the streams each one receives.

## 65.4 Worked example: A mesh fails on the uplink at 8 people, an SFU on the downlink at 32

A 10-person committee call at 32 kbit/s per voice, on phones with 250 kbit/s uplink and 1,000 kbit/s downlink. Table 65.1 compares the topologies.

**Table 65.1.** Traffic of a 10-person call by topology

| Topology | Each phone sends | Each phone receives | Largest call the phone can join |
| --- | --- | --- | --- |
| Mesh | 9 × 32 = 288 kbit/s | 288 kbit/s | 7 × 32 = 224 ≤ 250: 8 people |
| SFU | 32 kbit/s | 9 × 32 = 288 kbit/s | 31 × 32 = 992 ≤ 1,000: 32 people |
| MCU | 32 kbit/s | 32 kbit/s | limited by the server's decoding, not the phone |

*Steps to check the table.*

1. In a call of 10, each phone talks to the other 9, so a mesh phone sends and receives 9 × 32 = 288 kbit/s; the SFU phone sends one stream (32) and receives 9 × 32 = 288.
2. The mesh uplink limit is 250 kbit/s: 7 other people cost 224, and 8 others would cost 256, so the largest call is 8 people.
3. The SFU downlink limit is 1,000 kbit/s: 31 others cost 992, so the largest call is 32 people.

The mesh fails first on the uplink; the SFU on the downlink; the MCU on the server's CPU.

*Try it with.* Phones have a 150 kbit/s uplink and a 600 kbit/s downlink. What is the largest call in a mesh, and in an SFU, at 32 kbit/s a voice?

## 65.5 Trade-offs in practice: Placement, SFU or MCU, loudest speakers or a mix, and latency

- *Placement.* Spread connections and room messages go everywhere; pack them and hot rooms overload one server.
- *SFU or MCU.* Forwarding is cheap for servers and keeps voices separate (clients can adjust volumes); mixing is cheap for phones. Choose SFU when phones are capable and servers cost money; choose mixing when phones or links are very weak and the server can afford the decoding.
- *Loudest speakers or a mix.* Forwarding the loudest keeps quality and lets clients mute; a mix is the smallest stream. Forward the loudest speakers when listeners need to mute or adjust a speaker; choose a mix when egress cost is the main limit.
- *Latency.* Each server hop adds delay; callers on a show need under a few hundred milliseconds to talk naturally.

## 65.6 Common mistakes: Four ways a voice platform overloads a gateway or a phone

- *Hashing rooms with no spill.* One show takes down a gateway.
- *Mesh calls on mobile data.* The uplink runs out at a handful of people.
- *Forwarding every speaker to every listener.* Egress grows with speakers × listeners.
- *Placing small rooms first.* Big shows end up spread over many gateways.

## 65.7 The lab: Place listeners, compare call topologies and size a show

*Goal.* Place 200,000 listeners on 50 gateways three ways; compare mesh, SFU and MCU calls; size a 5,000-listener call-in show three ways.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch65_voice_rooms/voice_lab.py` in the companion repository. Room sizes follow Zipf's law over 2,000 rooms; gateways hold 5,000 connections. Parts B and C are arithmetic. Random choices use a fixed seed.

The heart of the simulation, the placement:

```python
def place(members, gateways=50, capacity=5000, policy="by-user"):
    """Assign each listener's connection to a gateway. Returns (largest
    gateway load, gateways touched by one message to the biggest room, average
    gateways touched per room message, weighting rooms by size)."""
    if policy == "by-room-spill" and len(members) > gateways * capacity:
        raise SystemExit(f"{len(members):,} listeners do not fit on "
                         f"{gateways} gateways of {capacity:,}")
    load = Counter()
    where = {}                                         # room -> Counter of gateways
    if policy == "by-room-spill":
        sizes = Counter(members)
        start = {r: zlib.crc32(str(r).encode()) % gateways for r in sizes}
    for user, room in enumerate(members):
        if policy == "by-user":
            g = zlib.crc32(str(user).encode()) % gateways
        elif policy == "by-room":
            g = zlib.crc32(str(room).encode()) % gateways
        else:
            g = start[room]
            while load[g] >= capacity:                 # full: spill to the next gateway
                g = (g + 1) % gateways
        load[g] += 1
        where.setdefault(room, Counter())[g] += 1
    sizes = Counter(members)
    biggest = sizes.most_common(1)[0][0]
    weighted = sum(len(where[r]) * n for r, n in sizes.items()) / len(members)
    return max(load.values()), len(where[biggest]), weighted
```

*Steps.*

1. Run `python -m labs.ch65_voice_rooms.voice_lab`.
2. Compare the busiest gateway and the gateways a room message touches; compare per-phone traffic and the largest call for each topology; compare the show's egress three ways.
3. More gateways and a weaker uplink: `--gateways 80 --uplink-kbps 100`.
4. Paper step: in a five-person mesh call, say when a pair of phones needs a relay and when they can connect directly, and say whether the SFU lab case still needs relays.

*Results to expect.* Table 65.2 gives the results (from the lab, default seed).

**Table 65.2.** Lab results: placement, calls and a show

| Run | Result |
| --- | --- |
| Part A, biggest room | 24,559 listeners |
| Part A, by user | busiest gateway 4,192; biggest room touches 50 gateways; 43.7 on average |
| Part A, by room | busiest gateway 30,486; 1 gateway per room |
| Part A, by room with spill | busiest 5,000; biggest room touches 16; 6.6 on average |
| Part B, mesh / SFU / MCU, 10 people | phone sends 288 / 32 / 32 and receives 288 / 288 / 32 kbit/s; server codes 0 / 0 / 20 streams |
| Part B, largest call | mesh 8; SFU 32; MCU 500 (the lab's cap) |
| Part C, forward all 4 / loudest 2 / mix | 640 / 320 / 160 Mbit/s |
| `--gateways 80 --uplink-kbps 100` | by user: busiest 2,575; spill: biggest room on 8; mesh call: 4 people |

Spill placement keeps every gateway within capacity while room messages touch a few gateways instead of all of them; the SFU lets phones join calls four times larger than a mesh; mixing a show quarters its egress.

*When your result differs.* Room sizes use a fixed seed, so Table 65.2 must match exactly. If it differs, check that you left `--gateways` and `--uplink-kbps` at their defaults; only the last row changes them.

*Limits of the lab.* Placement is counted and Parts B and C are arithmetic, so no audio is sent. Lost packets, delay, reconnecting listeners and relay servers are left out.

*Check your work.*

- [ ] My numbers match the table.
- [ ] I can say why hashing rooms overloads a gateway.
- [ ] I can work out the largest mesh call by hand.
- [ ] I can say why the MCU's limit is the server.

## 65.8 Exercises and review questions: Recall call topologies, size a call, extend the lab

The answers are under Chapter 65 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. Why does a room message cost more when listeners are spread by user?
2. How do mesh, SFU and MCU differ in what each phone sends and receives?
3. How can a large show's egress be kept near one stream per listener?

*Apply*

4. Phones have a 100 kbit/s uplink and a 600 kbit/s downlink, and a voice stream is 32 kbit/s. What is the largest call in a mesh, and in an SFU?

*Extend the lab*

5. Place listeners room by room, biggest rooms first. How many gateways does the biggest room need now?
6. In 1,000 five-person mesh calls with 15% of people behind strict NATs, how much traffic goes through relays, and how much does an SFU carry?
7. How many show listeners can one server with 1 Gbit/s of egress feed in each mode?

*Diagnose*

8. A team chooses an SFU and says phones can join calls of any size, because each phone sends only one stream. Find the error.

*Interview question*

9. "Design a voice platform where community radio presenters host live shows with call-in listeners, and small groups hold voice meetings."

*Write your own*

10. Think of a meeting that your group could hold by phone. Count the people and estimate each phone's uplink and downlink. At 32 kbit/s a voice, work out the largest mesh and SFU calls, choose one, and find the data each phone uses in an hour.

## 65.9 Design record: A decision record for the voice platform

Two limits decide most of Table 65.3. A gateway holds 5,000 connections, so big rooms spill, and a room message touches 6.6 gateways on average instead of 43.7. A phone uploads 250 kbit/s, so a mesh stops at 8 people and group calls go through an SFU. The record uses the template in Appendix A.

**Table 65.3.** Decision record for the voice platform

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Placement | By room, spilling to the next gateway when full | Busiest gateway 5,000, biggest room on 16 gateways and 6.6 on average, against 43.7 when hashing by user (from the lab); placing the biggest rooms first puts the biggest on 5 (from the answer-key extensions) | Gateway capacity changes, or big shows are scheduled and can be reserved |
| Group call | An SFU | A phone sends 32 kbit/s and joins calls of up to 32, against 8 in a mesh (from the lab) | Calls grow past what a phone's downlink carries |
| Big show | One mixed stream, or the loudest two speakers | 160 or 320 Mbit/s for 5,000 listeners, against 640 forwarding all four speakers (from the lab) | Listeners need to mute or balance speakers themselves |
| Server size | Plan egress as listeners times streams each | One server with 1 Gbit/s feeds 31,250 listeners with a mix and 7,812 with all four speakers (from the answer-key extensions) | Listener counts or bit rates change |
| Relays | None for SFU calls, as long as every phone can reach the SFU | 1,000 five-person mesh calls with 15% of people behind strict NATs push 178 Mbit/s through relays (from the answer-key extensions) | A mesh is used for any call |

Both limits are the lab's assumptions. Measure your own gateways and your listeners' uplinks, then work the rows again.

## 65.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Real voice needs more than topology: a jitter buffer to smooth late packets, echo cancellation, loss concealment and a codec that adapts its bit rate to a weak uplink. Phones change network in the middle of a call, so a listener must be able to reconnect and rejoin the same room at once. Run SFUs in each region so that callers do not cross an ocean, and reserve gateway capacity before a scheduled show. Give listeners with poor data a phone-number dial-in bridged into the room. Moderation must be able to mute or remove a caller immediately, and a recording needs the consent your law and your community expect.

*Review checklist.*

- Are connections placed by room, with spill and room reserved for big shows?
- Do group calls use an SFU, not a mesh, on mobile data?
- Does a large show send one mix or the loudest few, not every speaker?
- Is egress sized as listeners times streams each?
- Can a caller be muted or removed at once?
- Can a listener on a weak connection join by dial-in?

*Failure stories.* Placing listeners by room with no spill put 30,486 connections on one gateway built for 5,000 (from the lab, default seed).

*Further reading.* Magnus Westerlund and Stephan Wenger, RFC 7667, on the Real-time Transport Protocol (RTP), *RTP Topologies*, 2015 (mixers and selective forwarding middleboxes). [Chapter 24](ch:24) covers long-lived connections and [Chapter 49](ch:49) covers streaming.

## 65.11 Summary: Place by room with spill, use an SFU for group calls and size a show by listeners times streams

- Place connections by room, with spill and room for big shows, so room messages touch few gateways.
- Use an SFU for group calls on mobile data; mix or pick the loudest speakers for large audiences.
- Size a show by listeners × streams per listener.
