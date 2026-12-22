---
title: "How the internet carries a request"
description: "A parent taps check balance and the page does not load. Follow a request, read an address and read the reply, then test it in a lab you run yourself."
chapter: F4
part: 0
needs: [F1, F3]
read_minutes: 120
lab_minutes: 60
updated: 2026-12-23
---

*Needs: [Chapter F1](ch:F1) (a system has parts and flows); [Chapter F3](ch:F3) (latency and bytes). You will meet: client, server, Internet Protocol (IP) address, port, Domain Name System (DNS), Transmission Control Protocol (TCP), Transport Layer Security (TLS), HyperText Transfer Protocol (HTTP), method, header, status code, JSON. Time: about 2 hours to read, 1 hour for the lab.*

![A father sits on a wooden bench on the veranda of his home with a school bag beside him. He holds up a phone that shows only an empty circle. Far away, a phone mast stands on a hill.](../images/chf04-opening.svg)

**Opening picture.** The circle turns and says nothing. The fault could be here, at the mast or at the school, and each needs a different answer.

## F4.1 The problem: A parent taps "check balance" and the page does not load

A parent opens the school's app to see a child's fee balance. The screen spins for ten seconds and then says "Something went wrong". The parent cannot tell what failed. The phone may have no signal. The school's name may not have been found. The school's computer may be down, or it may be turning away callers because too many are asking at once.

Each of those causes needs a different reaction. A parent with no signal should move to a better spot. A school with a crashed computer should be told. An app that is being turned away should wait and ask again. To react well, you must know the steps that one request goes through and what each step can say back.

What happens between the tap and the page, and which code in the reply tells the app to wait, to ask again or to stop?

## F4.2 Learning goals: Follow a request, read an address and read the reply

By the end of this chapter you will be able to:

- Follow one web request from a browser to a server and back, naming each step.
- Read an IP address, a port and a URL.
- Say what DNS, TCP and TLS each add to the time of a first visit, in one sentence each.
- Read a raw HTTP request and reply and name the method, the headers, the status code and the body.
- Explain why 404, 429 and 503 differ and what a client should do on each.

## F4.3 Core ideas: A request is a short text message that crosses four steps first

**Client and server.** A client is a program that asks for something. A server is a program that waits for asks and answers them. A browser is a client. The school's computer is a server. One machine can be both, as you will see when the lab runs both on your own computer.

Think of the post. You write a letter and the post office carries it to a street address. The building has many flats, so the letter also carries a flat number. If you only know the name of the person, you look the address up in a directory. For a letter that matters, you pay for a registered letter, so that both ends know it arrived. You also seal it in an envelope, so that no one in between can read it. Each part of that story has a counterpart on the internet.

**IP address.** The number that names one machine on a network, as a street address names one building. An address such as `192.168.1.20` is four numbers from 0 to 255. The address `127.0.0.1` is special. It always means "this machine", and traffic sent to it never leaves the machine. The lab uses it so that nothing goes out over the internet.

**Port.** A number that picks one program on a machine, as a flat number picks one home in a building. A web server usually listens on port 80 for plain requests and port 443 for secure ones. A web address is also called a URL, short for Uniform Resource Locator. It can name a port after a colon, as in `http://127.0.0.1:8000`.

**DNS.** The Domain Name System, which turns a name such as `school.example` into an IP address. It is the directory. Your browser asks it first, because people remember names and machines need numbers.

**TCP.** The Transmission Control Protocol, which opens a connection between two machines and makes sure that every byte arrives, in order, or tells you that it did not. It is the registered letter. Opening a connection costs one round trip, which is the time for a message to go across and come back.

**TLS.** Transport Layer Security, which scrambles the bytes on the wire so that only the two ends can read them, and proves that the server is the one the address says. It is the sealed envelope. It costs one or two more round trips for its handshake.

Put the four steps in order. The browser asks DNS for the address. It opens a TCP connection to that address and port. It runs the TLS handshake. Only then does it send the request. Figure F4.1 draws this path. Each step takes time, which is why a first visit to a site is slower than the second.

![Three columns with time running down the page: the browser, the DNS server and the web server. Step 1, the browser asks DNS for the address of school.example and gets an IP address. Step 2, it opens a TCP connection to the web server. Step 3, the two agree keys in the TLS handshake. Step 4, it sends GET /balance/amina and the reply comes back. Steps 1 to 3 are set-up; no part of the page moves until step 4.](../images/chf04-figure-4-1.svg)

**Figure F4.1.** Path of one request from browser to server and back. The first three steps only prepare the way; the page itself moves in step 4. Source: section F4.3.

**HTTP.** The HyperText Transfer Protocol, the set of rules for the request and the reply that cross the connection. In version 1.1, which this chapter uses, both are plain text with a fixed shape. A request has a start line, some header lines, a blank line and sometimes a body. A reply has a status line, header lines, a blank line and a body.

**Method.** The first word of a request, which says what the client wants done. `GET` means read this. `POST` means create or send this. `PUT` replaces something and `DELETE` removes it. A `GET` must not change anything on the server, so it is safe to repeat.

**Header.** One line of extra information, written as a name, a colon and a value. `Accept: application/json` tells the server what kind of body the client can read. `Content-Length: 45` says how many bytes the body holds. `Retry-After: 30` tells the client to wait thirty seconds.

**Status code.** A three-digit number at the top of a reply that says what happened. The first digit gives the family. A 2 means success. A 3 means look somewhere else. A 4 means the request was wrong, so repeating it unchanged will not help. Code 429 is different: it asks the client to wait. A 5 means the server failed, so trying again later may help. Table F4.1 lists the codes that this chapter uses.

**Table F4.1.** Common HTTP status codes and what a client does

| Code | Name | Meaning | What a client does |
| --- | --- | --- | --- |
| 200 | OK | The request worked | Read the body |
| 404 | Not Found | Nothing lives at this address | Stop and fix the address |
| 429 | Too Many Requests | You are asking too often | Wait as long as `Retry-After` says, then retry |
| 503 | Service Unavailable | The server cannot answer now | Retry later, with longer waits each time |

**JSON.** JavaScript Object Notation, a text format for data. It writes a set of named values inside curly braces, as in `{"student": "amina", "balance_minor": 120000}`. Many web services send their data this way, because people and programs can both read it. The name `balance_minor` follows the book's rule that money is a whole number in minor units, so 120000 is 1,200.00 when the minor unit is one hundredth of the currency.

*Takeaway.* A request crosses four steps before it is read, so read the status code first and retry only when the code says the fault may pass.

## F4.4 Worked example: One fee-balance request, line by line

The school keeps a fee balance for each student. The app asks for the balance of a student named amina. Figure F4.2 labels the exchange. Read it in order.

![Two blocks of plain text, one above the other, with each line named on the right. The request holds the start line GET /balance/amina HTTP/1.1, two header lines and the blank line that ends the headers. The reply holds the status line HTTP/1.1 200 OK, two header lines, a blank line and a JSON body with the balance of 120000 minor units.](../images/chf04-figure-4-2.svg)

**Figure F4.2.** A raw HTTP request and reply, labelled. The blank line is what tells the program reading the text that the headers have ended. Source: section F4.4.

The browser has the address `http://school.example/balance/amina`. The exchange goes like this:

1. *Name.* It asks DNS for the IP address of `school.example`.
2. *Connect.* It opens a connection to that address. On a real site the address would begin `https://` and the TLS handshake would come next.
3. *Ask.* It sends the request:

```text
GET /balance/amina HTTP/1.1
Host: school.example
Accept: application/json
```

The first line is the start line. `GET` is the method. `/balance/amina` is the path, which names the thing wanted. `HTTP/1.1` is the version of the rules. The two lines after it are headers. The blank line that ends them tells the server that the request is over.

4. *Answer.* The server finds amina and answers:

```text
HTTP/1.1 200 OK
Content-Type: application/json
Content-Length: 45

{"balance_minor": 120000, "student": "amina"}
```

The first line is the status line, with the status code 200. The headers say that the body is JSON and is 45 bytes long. After the blank line comes the body. The app reads `balance_minor`, divides by 100 and shows 1,200.00.

Now ask for a student who does not exist. The server answers `404 Not Found`. The request was well formed, but nothing lives at that address. Asking again will give the same answer, so the client must stop and fix the address. Ask too often and the server answers `429 Too Many Requests` with `Retry-After: 30`, so wait thirty seconds. If the server is down for repair, it answers `503 Service Unavailable` with `Retry-After: 60`. Waiting helps in both cases. Only the 404 is a mistake that waiting cannot cure.

*Try it with.* Ask for `/balance/neema` and `/balance/nobody`. Which status comes back for each, and should the client retry?

## F4.5 Trade-offs: Every extra step buys safety and costs time

- *Use a name (DNS).* You gain: People can remember the address, and the owner can move the server. You pay: One extra lookup before the first request. Choose this when the case is: every public service.
- *Use a secure connection (TLS).* You gain: No one in between can read or change the bytes. You pay: One or two extra round trips on a new connection. Choose this when the case is: anything with a login, a name or money in it, which is nearly everything.
- *Open a new connection for each request.* You gain: Simple code. You pay: The connection and handshake cost repeat every time. Choose this when the case is: rare requests.
- *Keep a connection open and reuse it.* You gain: The set-up cost is paid once. You pay: The server holds memory for each open connection. Choose this when the case is: many requests close together.
- *Retry at once on a failure.* You gain: A short blip is hidden from the user. You pay: A struggling server gets more load and may fall over. Choose this when the case is: nothing; wait first.

## F4.6 Common mistakes: Four ways to misread a reply

- *Retrying a 404.* The symptom is a client that sends the same wrong address again and again. The fix is to treat every 4xx code except 429 as "fix the request".
- *Retrying a 429 or 503 at once.* The symptom is a flood of requests that makes the overload worse. The fix is to wait for `Retry-After`, or, when it is missing, to wait a little longer after each failure.
- *Reading the body without the status.* The symptom is an app that tries to read a balance from an error message. The fix is to check the status code first.
- *Putting money in a JSON number with a decimal point.* The symptom is a balance that shows 1199.9999. The fix is to send whole numbers in minor units and name the field to say so.

## F4.7 The lab: Run a local server and read four raw exchanges

*Goal.* Start a small web server and a client on your own machine, print each request and reply, and provoke a 404, a 429 and a 503 on purpose.

*Setup.* Python 3.11 or later, no extra packages, no internet. The code is `labs/f04_internet/exchange.py`. The server listens only on `127.0.0.1`, and the operating system picks a free port, so the lab never touches a real network and never clashes with another program.

*Steps.*

1. Run `python -m labs.f04_internet.exchange`. It prints four exchanges.
2. Find the method and the path in the first line of each request.
3. Find the status line of each reply. Match each code to Table F4.1.
4. Find the `Retry-After` header in the 429 and the 503 replies. Note the two values.
5. Read the body of each reply. Find the one that has a balance in it.
6. Find the `Host` line in a request. It prints `<loopback>:<port>`, because the port changes on every run. `<loopback>` stands for `127.0.0.1` and `<port>` for the number that the system picked. Write the address as a URL, with 8000 as an example port.
7. The lab has no DNS lookup and no TLS handshake. Say what each would add to a first visit.

*Results to expect.* The four exchanges give these statuses, and the first one carries a balance in its body:

```text
--- /balance/amina -> 200
  {"balance_minor": 120000, "student": "amina"}
--- /balance/nobody -> 404
  {"error": "not found"}
--- /limited -> 429
  {"error": "too many requests"}
--- /down -> 503
  {"error": "service unavailable"}
```

The 429 reply carries `Retry-After: 30` and the 503 reply carries `Retry-After: 60`. The program also prints the lines of each request and reply. It leaves out three headers that the library adds, `Accept-Encoding`, `Server` and `Date`, because they change with the day or with your version of Python. The rest is the same on every run.

*When your result differs.* The four statuses and the two `Retry-After` values must match on every run. The operating system picks a free port, so a clash is unlikely. If a reply differs, you most likely edited the server file; restore it.

*Limits of the lab.* Everything runs on one machine. The lab has no real DNS, no TLS and no distance, so it cannot show lost packets, a slow link or an expired certificate.

*Check your work.* You have finished the lab when you can answer yes to each:

- [ ] I can point to the method, the path and a header in a request.
- [ ] I can say which of the four replies a client should never retry unchanged.
- [ ] I can say how long a client waits after the 429 and after the 503.
- [ ] I can say why the lab uses `127.0.0.1`.

## F4.8 Exercises: Recall the steps, read a reply, plan a retry

*Recall*

1. What does DNS do, in one sentence?
2. What is the difference between an IP address and a port?
3. Which digit family means "the client made a mistake"?

*Apply*

4. A reply begins `HTTP/1.1 429 Too Many Requests` and has `Retry-After: 30`. Write what the client does, step by step.

*Extend*

5. A client calls a service that answers 503 twice, then 200. It waits 1 second, then 2 seconds. How long does it wait in all? If the service kept failing and the wait doubled each time, how long would the client wait after the fourth failure in a row?
6. Using Table F3.1, a first visit needs one lookup, one connection round trip and one handshake round trip on a link that takes 500,000 nanoseconds for each. Estimate the set-up time before the request is sent, in milliseconds.

*Write your own*

7. Think of an errand where you ask an office for something, such as a form or an exam result. Write the request and the reply in the shape of Figure F4.2. Write replies for 200, 404 and 429, and say what to do after each.

The answers are under Chapter F4 in the free answers book, *Systems Design by Doing: Answers to the Questions*. Each states the answer, then the common wrong answer and why it is wrong.

## F4.9 Design record: A retry rule for each status code

This **decision record** (template in Appendix A) fixes what the school's app does with each reply, so that no developer has to guess during an outage. In the lab the 429 came with a wait of 30 seconds and the 503 with 60. The 404 came with none, and so Table F4.2 tells the app to stop.

**Table F4.2.** Retry rule for the fee-balance app

| Status | Decision | Reason | Revisit when |
| --- | --- | --- | --- |
| 200 | Show the balance | The request worked | Never |
| 404 | Show "student not found"; do not retry | The address is wrong, and waiting cannot fix it | The address scheme changes |
| 429 | Wait `Retry-After` seconds, then retry once | The server asked us to slow down | The server's limit changes |
| 503 | Retry after `Retry-After` seconds, doubling the wait up to three tries | The server is down and may return | Outages last longer than one minute |

For your own client, list the codes that your service returns and set the number of tries by how long your user will wait. Three retries that start at 60 seconds and double each time take 60 + 120 + 240 = 420 seconds. A report that runs at night can wait seven minutes; a parent at a school gate will not.

## F4.10 Notes for practitioners: Timeouts, retries and certificates in production

Skippable on a first reading.

*Production realities.* Real requests also fail with no status code at all: the name does not resolve, the connection is refused or the reply never comes. Set a timeout on every call, because a call with no timeout can wait for ever. Certificates for TLS expire, and an expired one stops every client that checks it, all on the same day. Many clients retrying together after an outage can knock the server down again, so add a small random delay to each wait.

*Review checklist.*

- Does every outgoing call have a timeout?
- Does the client treat 4xx and 5xx codes differently?
- Does it honour `Retry-After`?
- Is the number of retries limited?
- Is any money sent as a decimal fraction rather than a whole number in minor units?
- Does anyone watch the expiry date of each certificate?

*Failure stories.* The "Something went wrong" screen is a teaching case: it hid a 404, a 429 and a 503 behind the same words. [Chapter 5](ch:5) cites published accounts from two companies of how they turn callers away under load.

*Further reading.* Chapter 5 on rate limiting, [Chapter 6](ch:6) on API design and [Chapter 23](ch:23) on proxies.

## F4.11 Summary: Know the four steps and read the code before you retry

- A first request goes through a name lookup, a connection and a handshake before any part of the page moves.
- An IP address picks a machine and a port picks a program on it.
- In HTTP version 1.1 a request and a reply are plain text: start line, headers, a blank line and a body.
- The first digit of a status code says who must act: 4 means fix the request (except 429, which means slow down), 5 means wait.
- Honour `Retry-After` and never retry a 404 unchanged.
