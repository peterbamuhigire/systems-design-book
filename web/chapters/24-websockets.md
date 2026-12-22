---
title: "WebSockets"
description: "A buyer who sees the price two seconds late bids against a price that is gone. Choose a way to push updates and measure what it costs, with a lab."
chapter: 24
part: 2
needs: [2, 16]
read_minutes: 90
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter 2](ch:2) (latency and throughput are measured, and a percentile describes the slow end) and [Chapter 16](ch:16) (a load balancer decides which server takes a connection). You will meet: short polling, long polling, server-sent events, WebSocket, WebSocket frame, heartbeat. Time: about 1.5 hours to read, 1 hour for the lab.*

![In a coffee exporter's room three buyers follow an online auction, two on phones and one on a laptop. One of them picks up a bean. A screen on the wall shows the price as bars. On the long table in front of them stands an orange tray of pale green, unroasted coffee beans. Full sacks of coffee lean against the wall.](../images/ch24-opening.svg)

**Opening picture.** The beans stay still while their price moves. A buyer who sees it two seconds late bids against a price that has already gone.

## 24.1 The problem: A buyer who sees the price two seconds late bids against a price that is gone

A coffee exchange runs its weekly auction online. Lots of graded coffee come up one after another, and 500 buyers from exporters and roasters watch the price of each lot move as bids arrive, a hundred or so changes in ten minutes. A buyer who sees a price two seconds late bids against a price that is already gone.

The web was built for the browser to ask and the server to answer. Asking every two seconds is slow and wasteful; asking and waiting is better; a connection the server can write to whenever a price changes is what the problem needs. This chapter builds that connection by hand, then measures all three. The question: when is a connection the server can write to worth its cost?

## 24.2 Learning goals: Choose a way to push updates and measure what it costs

By the end of this chapter you will be able to:

- compare short polling, long polling, server-sent events and WebSockets for server-to-client updates;
- carry out the WebSocket opening handshake and read and write frames;
- measure requests, bytes and delay for each approach;
- handle the problems long-lived connections bring: slow clients, reconnects, heartbeats;
- plan the servers for many open connections.

## 24.3 Core ideas: Push replaces repeated asking, and moves the cost to open connections

**Short polling.** The client asks every few seconds. Simple and stateless, but a change waits on average half a polling interval, and most requests return nothing new.

**Long polling.** The client asks, and the server holds the request open until something changes (or a timeout passes), answers, and the client asks again at once. Updates arrive within one network trip, but each still costs a full Hypertext Transfer Protocol (HTTP) request and response.

**Server-sent events.** Server-sent events (SSE) keep one HTTP response open and stream text events down it. One direction only, server to client, and simple.

**WebSocket.** A WebSocket turns one Hypertext Transfer Protocol (HTTP) connection into a two-way channel. The client sends a GET with `Upgrade: websocket` and a random `Sec-WebSocket-Key`; the server answers `101 Switching Protocols` with `Sec-WebSocket-Accept`. That value is the base64 SHA-1 of the key joined to a fixed globally unique identifier (GUID), and it proves that the server understood the request. After that, both sides send frames on the same Transmission Control Protocol (TCP) connection.

**WebSocket frame.** A frame is one message on the connection. The first byte holds the final-fragment (FIN) bit and an opcode (1 text, 2 binary, 8 close, 9 ping, 10 pong). The second holds a mask bit and the length, extended to 2 or 8 more bytes for longer payloads. A short server message costs 2 bytes of header. Clients must mask their frames with a random 4-byte key; servers must not.

*The cost of connections.* Every open connection holds a socket and memory on a server, and a load balancer must keep it on that server. A client that stops reading fills its buffers, and a careless server blocks on it. Connections drop and must be resumed.

**Heartbeat.** A heartbeat is a ping sent on a quiet connection at fixed intervals. If the pong does not come back in time, the server closes the connection and frees its memory, instead of waiting hours for the operating system to notice.

Figure 24.1 shows the messages between one buyer and the auction server, with time running downwards.

![Time runs downwards between a buyer's browser and the auction server. First, over HTTP: the browser sends GET /prices with Upgrade: websocket and a random Sec-WebSocket-Key; the server answers 101 Switching Protocols with Sec-WebSocket-Accept, worked out from the key. The connection then stays open, and the server pushes each new price as one short frame, 4,200, 4,225, 4,250 UGX/kg, without being asked.](../images/ch24-figure-24-1.svg)

**Figure 24.1.** One HTTP upgrade, then the server pushes every price down the same connection. There is one request at the top, and every price below it arrives without another. Source: section 24.3.

After one round trip of HTTP, each price costs one short frame and arrives as soon as the server writes it.

*Takeaway.* Push replaces repeated asking with one open connection per buyer, so updates arrive at once and the cost moves to holding connections.

## 24.4 Worked example: Five hundred buyers need 150,000 polls or 500 handshakes

Five hundred buyers, a 10-minute auction, 104 price changes. Short polling every 2 seconds: 500 × 300 = 150,000 requests, of which about three in ten bring a new price, and each price is seen on average 1 second late. A WebSocket: 500 handshakes, then 104 × 500 = 52,000 frames of about 42 bytes, and each price arrives within one network trip. The 42 bytes are an assumed 40-byte price message and its 2-byte header; the message in the live lab is shorter, so its frame is 30 bytes. Table 24.1 sets the three methods side by side.

**Table 24.1.** Short polling, long polling and WebSocket for 500 buyers: requests, megabytes and delay

| Method | HTTP requests | Megabytes | Price seen after, p50 / p99 |
| --- | --- | --- | --- |
| Short polling, every 2 s | 150,000 | 92.08 | 1.00 s / 1.98 s |
| Long polling | 53,000 | 33.88 | 0.04 s / 0.06 s |
| WebSocket | 500 | 2.48 | 0.04 s / 0.06 s |

Count messages first, then waiting time:

1. *Polling.* 500 buyers × 300 polls (10 minutes at one every 2 seconds) = 150,000 requests.
2. *Lateness.* Each price is seen about 1 second late on average.
3. *WebSocket.* 500 handshakes, then 104 × 500 = 52,000 frames of about 42 bytes.
4. *Delay.* Each price arrives within one network trip.

*Try it with.* The auction has 1,000 buyers. How many requests does short polling need, and how many frames does a WebSocket need?

## 24.5 Trade-offs: Polling is simple, push is fast, and connections change how you scale

- *Poll when updates are rare or delay does not matter.* A dashboard refreshed every minute needs nothing more.
- *SSE when only the server talks.* It is plain HTTP, passes most proxies, and reconnects by itself. Choose it when the client has nothing to send.
- *WebSockets for fast, two-way traffic.* Each open connection holds memory on a server. That is worth paying when both sides talk often or latency matters, as in an auction.
- *Connections change how you scale.* Plan for connections per server, sticky routing, draining connections before a deploy, and a reconnect storm when a server restarts.

## 24.6 Common mistakes: Four ways a live connection fails its users

- *Writing to every client in one loop.* One slow client blocks everyone; give each a queue.
- *No resume.* A phone that drops for 20 seconds misses every price in between; send sequence numbers.
- *No heartbeat.* Dead connections stay open until the operating system notices, sometimes hours later.
- *Trusting the connection for authorisation forever.* Check tokens at connect time and when they expire.

## 24.7 The lab: Build the handshake and frames, then compare three ways to deliver prices

*Goal.* Implement the WebSocket handshake and frame format from RFC 6455 with plain sockets, check them against the RFC's examples, and push prices to five real clients on your machine. Then simulate a 10-minute auction for 500 buyers by short polling, long polling and WebSocket.

*Setup.* Python 3.11 or later, standard library only. The full file is `labs/ch24_websockets/auction_ws_lab.py` in the companion repository. Part A opens a server on a free port on 127.0.0.1 and closes it at the end. Part B is a simulation with fixed seeds; it assumes 600 bytes of HTTP headers per request and response together.

The accept key is one line of the RFC turned into code:

```python
def accept_key(client_key):
    """Sec-WebSocket-Accept for a client's Sec-WebSocket-Key (RFC 6455, section 4.2.2)."""
    return base64.b64encode(hashlib.sha1((client_key + GUID).encode()).digest()).decode()
```

A frame is a header of 2 to 14 bytes and the payload:

```python
def encode_frame(payload, opcode=0x1, mask=False):
    """One final frame. Clients must mask what they send; servers must not."""
    head = bytes([0x80 | opcode])
    n = len(payload)
    mbit = 0x80 if mask else 0
    if n < 126:
        head += bytes([mbit | n])
    elif n < 65536:
        head += bytes([mbit | 126]) + struct.pack("!H", n)
    else:
        head += bytes([mbit | 127]) + struct.pack("!Q", n)
    if mask:
        key = os.urandom(4)
        payload = bytes(b ^ key[i % 4] for i, b in enumerate(payload))
        head += key
    return head + payload
```

*Steps.*

1. Run `python -m labs.ch24_websockets.auction_ws_lab`.
2. In Part A, compare the accept key with the RFC's value, and read the "Hello" frame byte by byte: what do 0x81 and 0x05 mean?
3. Check the live run: how many handshakes succeeded, did every client get every update, and how big is each frame?
4. In Part B, compare requests, megabytes and delay for the three methods.
5. Poll four times as often: `--poll-every 0.5`. What does it cost to bring short polling's delay down?
6. Ten times the buyers: `--buyers 5000`. Which costs grow, and with what?

*Results to expect.* Table 24.2 gives the results (from the lab; Part A is a live run on your machine, Part B a simulation with fixed seeds).

**Table 24.2.** Lab results: handshake key, frame size and the three delivery methods

| Run | Result |
| --- | --- |
| A: RFC example | accept key s3pPLMBiTxaQ9kYGzzhZRbK+xOo=; "Hello" frame 81 05 48 65 6c 6c 6f |
| A: live | 5 of 5 handshakes; 20 of 20 updates at every client; 30 bytes per frame |
| B: default, 500 buyers | short polling 150,000 requests, 92.08 MB, 1.00 s / 1.98 s; long polling 53,000, 33.88 MB, 0.04 s / 0.06 s; WebSocket 500, 2.48 MB, 0.04 s / 0.06 s |
| B: `--poll-every 0.5` | short polling 600,000 requests, 362.08 MB, 0.25 s / 0.49 s |
| B: `--buyers 5000` | short polling 920.80 MB; WebSocket 24.84 MB |

Push delivers every price within one network trip at a small fraction of polling's traffic. Polling can only buy lower delay with more requests, most of which find nothing new.

*When your result differs.* Part A runs on your machine: the handshake and frame bytes must match the RFC examples exactly, while port numbers and times differ. Part B has fixed seeds, so its request counts must match the table.

*Limits of the lab.* Part A uses five clients on one machine with no proxies and no dropped connections. Part B assumes 600 bytes of headers per request and no Transport Layer Security (TLS) cost. Real networks add both.

*Check your work.*

- [ ] My Part A output matches the RFC's values and my Part B numbers match the table.
- [ ] I can work out the accept key's steps by hand: join, SHA-1, base64.
- [ ] I can decode the first two bytes of any short frame.
- [ ] I can say why long polling still makes 53,000 requests.

## 24.8 Exercises: Recall the handshake, count the cost, extend the lab

The answers are under Chapter 24 in the free answers book, *Systems Design by Doing: Answers to the Questions*.

*Recall*

1. Describe the WebSocket opening handshake.
2. Why must clients mask their frames?
3. What does keeping connections open cost the server side?

*Apply*

4. An auction lasts 5 minutes for 2,000 buyers, with 60 price changes. Short polling asks every 5 seconds. How many requests does it make, and how many frames does a WebSocket send? Then compare the bytes, taking 600 bytes of headers per poll and about 42 bytes per frame.

*Extend the lab*

5. Connect one client that never reads, and keep broadcasting 1 KB updates. How many go out before the server's send blocks, and what happens to the other buyers then?
6. Every buyer's connection drops for 20 seconds every 2 minutes. How many updates are missed if a reconnect starts fresh? If the client resumes from its last sequence number and the server keeps the last 2 or 10 updates?
7. Scale the simulation to 50,000 buyers. How many requests a second and how much bandwidth does each method need?

*Diagnose*

8. A team replaces polling with WebSockets and says: "The server now pushes each update, so no client can miss one." Buyers on mobile links still miss prices. Find the error.

*Interview question*

9. "Design live prices for an online coffee auction with 50,000 buyers watching and a few hundred bidding. Bids must be fair, and every buyer must see each price within a second."

*Write your own*

10. Pick something that people keep checking, such as a clinic queue number, a bus arrival or a football score. Estimate the watchers, the changes an hour and a polling interval. Compute the requests an hour by short polling and the frames by WebSocket, then choose one and defend it.

## 24.9 Design record: A delivery method record for the auction

For the auction, lateness decides. Polling every 2 s showed a price 1.00 s late at the median, and push took 0.04 s for a fraction of the bytes, so Table 24.3 (template in Appendix A) chooses a WebSocket. Its other four rows deal with what an open connection adds: slow readers, drops, dead links and networks that block it. In your own record, first write how late an update may be. If the answer is a minute, keep polling, and those four rows disappear.

**Table 24.3.** Delivery method record for the coffee auction

| Decision | Choice | Cost and evidence | Revisit when |
| --- | --- | --- | --- |
| Price updates | WebSocket | 500 requests and 2.48 MB against 150,000 and 92.08 MB for polling every 2 s (from the lab, Part B) | The buyers' networks block WebSockets |
| Fallback | Long polling | 53,000 requests, 0.04 s median delay (from the lab) | Fewer than 1 buyer in 100 needs it |
| Slow clients | A bounded queue per buyer; disconnect when it fills | One client that never read stalled the broadcast once its socket buffers filled: after 2,854 updates on the author's machine, fewer on others (from `solutions/ch24_websockets/extensions.py`) | Queue limits drop honest buyers |
| Reconnect | Resume from the last sequence number, 10 updates kept | 0.5% of updates missed against 16.6% for a fresh start (from the extensions) | Drops last longer than the buffer |
| Dead connections | Heartbeat, with a reconnect delay that varies at random | Not measured in the lab (assumption) | Restarts cause a reconnect storm |

## 24.10 Notes for practitioners: What production adds to this chapter

*Skippable on a first reading.*

*Production realities.* Production WebSocket servers use a tested library rather than hand-built frames, and sit behind a load balancer that allows long-lived connections and idle timeouts longer than the heartbeat. Plan connections per server, draining before a deploy, and authentication that is checked again when a token expires. Compressed messages, message size limits and per-client rate limits are common additions.

*Review checklist.*

- Is the choice between polling, SSE and WebSocket made from update rate and delay needs?
- Does each client have its own bounded send queue?
- Can a client resume from a sequence number?
- Is there a heartbeat, and a limit on idle time?
- Does a reconnect wait a random time, with a growing limit?
- Is the token checked at connect time and again on expiry?
- Is the number of open connections per server measured?

*Failure stories.* A restart that drops every connection makes every client reconnect at once. RFC 6455 section 7.2.3 tells clients to wait a random delay before reconnecting and to back off if the attempt fails, for exactly this reason. Source: Ian Fette and Alexey Melnikov, RFC 6455, 2011; the section was read in December 2026.

*Further reading.* RFC 8441 on bootstrapping WebSockets with HTTP/2, and the HTML Standard's section on server-sent events.

## 24.11 Summary: Push delivers each update in one network trip, at the price of open connections

- Polling trades delay for requests; long polling removes the delay but not the requests; WebSockets remove both after one handshake.
- The handshake is an HTTP upgrade proved by a hashed key; after it, frames carry 2 to 14 bytes of header.
- Open connections move the problems to memory, slow clients, reconnects and heartbeats.
- Give every client its own bounded queue, and resume by sequence number.

Further reading: Ian Fette and Alexey Melnikov, RFC 6455, "The WebSocket Protocol", IETF, 2011. Ilya Grigorik, *High Performance Browser Networking*, O'Reilly, 2013, the chapters on WebSocket and server-sent events.
