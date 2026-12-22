# Chapter 24 answer key: WebSockets

## Lab steps

- **Step 2.** The accept key for the RFC's example nonce `dGhlIHNhbXBsZSBub25jZQ==` is `s3pPLMBiTxaQ9kYGzzhZRbK+xOo=`, the value RFC 6455 gives. The unmasked frame for "Hello" is `81 05 48 65 6c 6c 6f`: 0x81 is FIN plus the text opcode, 0x05 the length, then the five bytes of "Hello", as in the RFC's section 5.7 example.
- **Step 3.** 5 of 5 handshakes accepted; every client received all 20 updates; each update frame is 30 bytes, 2 of them frame header.
- **Step 4.** Over 10 minutes with 500 buyers and 104 price changes: short polling every 2 s makes 150,000 HTTP requests (250 a second), moves 92.08 MB, and buyers see a new price 1.00 s after it changes (p50), 1.98 s at p99. Long polling makes 53,000 requests (88.3 a second), 33.88 MB, and a price arrives within one network trip (0.04 s p50, 0.06 s p99). WebSocket makes 500 requests (the handshakes), 2.48 MB, with the same 0.04 s and 0.06 s.
- **Step 5.** With `--poll-every 0.5`, short polling makes 600,000 requests (1,000 a second) and 362.08 MB to bring the lag down to 0.25 s p50 and 0.49 s p99, still slower than push, at four times the load.
- **Step 6.** With `--buyers 5000` every figure scales by ten: short polling 2,500 requests a second and 920.80 MB; long polling 883.3 a second; WebSocket 8.3 handshakes a second and 24.84 MB. Push's cost grows with buyers times updates; polling's with buyers times polls, whether or not anything changed.

## Recall

1. The client sends an HTTP GET with `Upgrade: websocket`, `Connection: Upgrade`, a random `Sec-WebSocket-Key` and `Sec-WebSocket-Version: 13`; the server answers `101 Switching Protocols` with `Sec-WebSocket-Accept`, the base64 SHA-1 of the key plus a fixed GUID. From then on, both sides send frames on the same TCP connection.
2. Client frames are masked so that a malicious page cannot make the bytes on the wire look like a request a confused proxy or cache would act on (cache poisoning). Servers' frames are not masked.
3. Each open connection holds memory and a socket on the server, and a load balancer must keep it pinned to one server: scaling and deploying become about connections, not requests. Clients reconnect, so the server needs heartbeats (ping and pong) and a way to resume.

## Apply

4. Short polling: 2,000 buyers × (300 s / 5 s) = 2,000 × 60 = 120,000 requests. WebSocket: 2,000 handshakes, then 60 changes × 2,000 buyers = 120,000 frames. The counts are alike. The bytes are not: 120,000 polls × 600 bytes of headers = 72 MB, against 120,000 frames × 42 bytes = 5.04 MB (the 42 bytes is the chapter's assumption for a frame). The common wrong answer is that a WebSocket sends fewer messages; with these numbers it sends as many, and the saving is in the headers and in the delay.

## Extend the lab

5. Measured with `python -m solutions.ch24_websockets.extensions`: a client that connects and never reads let 2,854 updates of 1 KB (2.9 MB) pile into the socket buffers before the server's send blocked. From that moment the broadcast loop stalls, and every other buyer stops getting prices. The figure depends on the machine's kernel buffer sizes; the stall does not. Give each client its own bounded queue and sending thread, and disconnect a client whose queue fills.
6. Measured: if every buyer's connection drops for 20 s every 2 minutes, a reconnect that starts fresh misses 8,634 of 52,000 updates (16.6%). Resuming from the last sequence number the buyer saw, with the server keeping the last 2 updates, misses 4,274 (8.2%); keeping the last 10 misses 266 (0.5%), almost all of them buyers still disconnected when the auction ended.
7. Measured for 50,000 buyers: short polling every 2 s needs 25,000 requests a second and 122.8 Mbit/s on average; WebSocket needs 83 handshakes a second and 3.3 Mbit/s. The WebSocket servers must instead hold 50,000 open connections, which is a memory and connection-count problem, not a request-rate one.

## Diagnose

8. A push cannot reach a connection that is down. In the lab a buyer whose link drops for 20 seconds misses updates unless the client resumes from its last sequence number and the server keeps recent updates to replay. Push saves requests; it does not guarantee delivery.

## Interview question

9. Buyers open a WebSocket to a fleet of connection servers behind a load balancer that supports long-lived connections. Bids go in as ordinary HTTP requests to the auction service, which records each accepted bid with a sequence number per lot and publishes it on a message bus (Chapter 26); every connection server subscribes and pushes the new price to its buyers. Each server keeps a bounded queue per buyer and drops buyers who fall behind. Clients send the last sequence number they saw when they reconnect, and the server replays from a short per-lot buffer or sends the current price. Heartbeats detect dead connections. A buyer whose network blocks WebSockets falls back to long polling. Measure connections per server, fan-out latency from bid to screen, and reconnect rate.

## Write your own

10. A good answer sends each change to every watcher, states the average delay of polling (half the interval), and lets the harm done by that delay decide.

    Sample: 60 patients watch a queue number that changes 20 times an hour, and each phone polls every 30 seconds. Polling makes 60 × 120 = 7,200 requests an hour, or 2 a second, and a change is seen 15 seconds late on average. A WebSocket needs 60 handshakes and 20 × 60 = 1,200 frames. The clinic chooses polling: two requests a second is a tiny load, 15 seconds does no harm, and there are no connections to keep alive.

    The common mistake is to choose the WebSocket because its count is lower, without asking whether anybody needs the change sooner.
