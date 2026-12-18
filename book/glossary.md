# Glossary

**Accidental complexity.** Difficulty that comes from the way we chose to build, not from the problem itself (Chapter F2).

**Bit and byte.** A bit is one binary digit, 0 or 1; a byte is eight bits and holds 256 values (Chapter F3).

**Boundary.** The line that separates a system from its environment; inside it are the parts you design and answer for (Chapter F1).

**Cache.** A small, fast store that keeps a copy of recently used data so the next request for it is quick (Chapter F3).

**Capacity.** The highest throughput a system can sustain (Chapter 2).

**Component.** One part of a system that you can name and point at (Chapter F1).

**Coordinated omission.** A load-testing error: the tester waits for each reply before sending the next request, so it sends fewer requests exactly when the server is slow and under-reports latency (Chapter 2).

**Core.** One unit inside a processor that follows one stream of instructions at a time (Chapter F3).

**Decision record.** A short note of what was chosen, what else was considered, why, and what would reverse it (Chapter F2).

**Disk.** Storage that keeps data without power; large and slow compared with memory (Chapter F3).

**Essential complexity.** Difficulty that belongs to the problem itself and cannot be designed away (Chapter F2).

**Failure.** The moment a component stops doing what its interface promises (Chapter F1).

**Feedback loop.** A chain in which a system's output comes back to change its input; it steadies the system when it shrinks a gap and makes it run away when it widens one (Chapter F1).

**Flow.** The movement of a message, a sum of money or a file between two components (Chapter F1).

**Hexadecimal.** Numbers written in base 16 with the digits 0 to 9 and a to f; two digits stand for one byte (Chapter F3).

**Input and output.** An input crosses a system's boundary inward; an output crosses it outward (Chapter F1).

**Interface.** The agreed way for one component to ask another for something (Chapter F1).

**Latency.** The time one request takes, from arrival until its response leaves; service time plus waiting time (Chapters F3 and 2).

**Lifecycle.** The stages software passes through from idea to retirement, each ending in a gate (Chapter F2).

**Little's Law.** In a stable system, the average number of requests inside it equals the arrival rate times the average time each spends inside: L = λW (Chapter 2).

**Load shedding.** Rejecting some requests early, when a queue is too long for them to meet their deadline, to protect the requests that can still succeed (Chapter 2).

**Lock.** A device that lets one thread at a time work on a shared value, which prevents a race (Chapter F3).

**Memory.** Fast, small storage for the data the processor is working on now; it forgets when the power goes off (Chapter F3).

**Percentile.** The value that a stated share of observations beat; p99 is the latency that 99% of requests beat (Chapter 2).

**Processor.** The part of a computer that carries out instructions (Chapter F3).

**Quality attribute.** A property of a system as a whole, such as speed, safety or ease of change (Chapter F2).

**Race condition.** A fault in which the result depends on which thread runs first; a lost update is one kind (Chapter F3).

**Requirement.** A statement of what a system must do or be (Chapter F2).

**Stakeholder.** Anybody affected by a system or able to affect it (Chapter F2).

**System.** A set of parts that work together to do something no part does alone (Chapter F1).

**Tail amplification.** The effect by which a request that must wait for many servers is as slow as the slowest, so rare slow responses become common (Chapter 2).

**Target.** A number that says how good a quality must be, with a measure that says how it will be checked (Chapter F2).

**Testable requirement.** A requirement with a verb and a number, so that a test can pass or fail it (Chapter F2).

**Thread.** One stream of work inside a running program; threads share the program's memory (Chapter F3).

**Throughput.** How many requests a system completes per second (Chapter 2).

**UTF-8.** The common way to turn text into bytes; plain English letters take one byte and accented letters two or more (Chapter F3).

**Utilisation.** The fraction of time a server is busy: throughput divided by capacity (Chapter 2).
