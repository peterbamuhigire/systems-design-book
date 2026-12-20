# F4 answer key

`python -m labs.f04_internet.exchange` prints four exchanges.

| Request | Status | Client should |
|---|---|---|
| /balance/amina | 200 | read the JSON body |
| /balance/nobody | 404 | stop; fix the address |
| /limited | 429 | wait Retry-After (30 seconds), then retry |
| /down | 503 | retry later with back-off (Retry-After 60) |

The server binds to 127.0.0.1 and the operating system picks the port.

Exercise 7: a DNS lookup adds one round trip to find the address; a TLS handshake adds one or
two more round trips before the first request is sent. Both come before the first byte of
the request, which is why a first visit is slower than the second.
