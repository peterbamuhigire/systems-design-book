# F4 answer key

`python -m labs.f04_internet.exchange` prints four exchanges.

| Request | Status | Client should |
|---|---|---|
| /balance/amina | 200 | read the JSON body |
| /balance/nobody | 404 | stop; fix the address |
| /limited | 429 | wait Retry-After (30 seconds), then retry |
| /down | 503 | retry later with back-off (Retry-After 60) |

The server binds to 127.0.0.1 and the operating system picks the port.

Lab step 7: a DNS lookup adds one round trip to find the address; a TLS handshake adds one or
two more round trips before the first request is sent. Both come before the first byte of
the request, which is why a first visit is slower than the second.

## Exercises in the chapter

Exercise 1: it turns a name, such as `school.example`, into an IP address. Wrong answer: "it
opens the page". DNS gives only the address.

Exercise 2: an IP address picks a machine, and a port picks one program on it. Wrong answer:
"a port is part of the address of the machine".

Exercise 3: 4. Wrong answer: 5, which means that the server failed.

Exercise 4: read the status 429; read `Retry-After: 30`; wait 30 seconds; send the request once
more; if 429 comes again, wait again. Wrong answer: "fix the address". The address is right and
the client is asking too often.

Exercise 5: 1 + 2 = 3 seconds in all. If the service kept failing, the waits would be 1, 2, 4
and 8 seconds, so the wait after the fourth failure is 8 seconds. Wrong answer: 4 seconds,
which is the wait after the third.

Exercise 6: three round trips of 500,000 ns are 1,500,000 ns, which is 1.5 ms. Wrong answer:
0.5 ms, which counts only the connection.

*Try it with* in section F4.4: both give 404 in the lab, and the client should not retry.

## Write your own

A good answer has a method and a path on the first line, a status on the first line of each
reply, and a different next step for each of the three codes.

Sample: a student asks the exams office for a result.

```
GET /results/2026/candidate-14
Accept: printed slip
```

| Reply | What it says | What the student does |
|---|---|---|
| 200 OK | A slip with the mark, 64 | Reads it and leaves |
| 404 Not Found | No candidate 14 in this year | Checks the number and the year before asking again |
| 429 Too Many Requests, `Retry-After: 1800` | Too many people at the window | Comes back after 30 minutes |

Common mistake: asking again at once after the 404. The same wrong number gives the same answer.
