# Appendices

Appendix A (templates) and Appendices E and F follow in later tasks. Appendix B, the glossary, is kept in `book/glossary.md`. This file holds Appendices C, D and G. Each covers the converted chapters (F1 to F10 and Chapter 2) and grows as more chapters are converted.

## Appendix C: Symbols and formulas

Each symbol is named, and each formula is given in words first. Chapter numbers show where the book first uses it.

**Table C.1.** Symbols used in the converted chapters

| Symbol | Name | Meaning | Unit | Chapter |
| --- | --- | --- | --- | --- |
| n | n | Count or size of the input | items | F8, F10 |
| p | p | A probability (0 to 1) or a percentile rank (p50, p99) | none, or per cent | F10, 2 |
| λ | lambda | Arrival rate | requests per second | F10, 2 |
| W | W | Average time one request spends in the system | seconds | F10, 2 |
| L | L | Average number of requests in the system | requests | F10, 2 |
| ρ | rho | Utilisation: the share of time the server is busy | none, 0 to 1 | 2 |
| S | S | Service time: how long one request takes with no waiting | seconds | 2 |
| C_s | C sub s | Coefficient of variation of service time (standard deviation divided by mean) | none | 2 |
| σ | sigma | Share of work that waits in line | none, 0 to 1 | F10, 1 |
| log2 | log base 2 | How many halvings reach 1 | none | F8, F10 |
| O(n) | big-O of n | How the cost of a job grows with the input size | none | F8 |

**Table C.2.** Formulas used in the converted chapters

| Formula | In words | Chapter |
| --- | --- | --- |
| mean = (sum of the values) / n | Add the values and divide by how many there are | F10 |
| median = middle value of the sorted list | Half the values lie below it and half above | F10 |
| rank = ceil(p/100 × n) | Nearest-rank percentile: sort the values and read the value at this place | F10 |
| 2^k and log2 | k doublings, and the number of halvings that reach 1 | F8, F10 |
| P(all) = p1 × p2 × ... × pk | The chance that independent events all happen is the product of their chances | F10 |
| capacity = workers × 1,000 / ms per request | Requests per second that a pool of equal workers can serve | F10 |
| L = λW | Little's Law: requests in the system equal arrival rate times time in the system | F10, 2 |
| ρ = throughput / capacity | Utilisation is the share of capacity in use | 2 |
| W = S / (1 − ρ) | Mean latency of a single server with random arrivals and service times | 2 |
| p99 = ln(100) × S / (1 − ρ), about 4.6 S / (1 − ρ) | The latency that 99 requests in 100 beat, for the same server | 2 |
| Wq = ρS / (1 − ρ) × (1 + C_s²) / 2 | Pollaczek–Khinchine: mean wait for any service-time spread | 2 |
| P(at least one slow) = 1 − (1 − q)^N | Tail amplification when a request waits for N servers, each slow with chance q | 2 |
| bytes in UTF-8 | One byte for a plain English letter; two to four for other characters | F3 |
| 1 KB = 1,000 bytes; 1 KiB = 1,024 bytes | Decimal and binary byte units, and the same pattern for MB and MiB, GB and GiB | F3 |

## Appendix D: Numbers to know

Every number has a basis and a date. The basis says whether it was measured, derived or assumed. A rounded figure for teaching is an assumption: measure your own machine before you plan from it. Nothing here is a vendor figure or a benchmark.

**Table D.1.** Numbers carried from the converted chapters

| Number | Value | Basis | Source in this book | Date |
| --- | --- | --- | --- | --- |
| Memory access | 100 ns | Assumption: round figure for teaching | Table F3.1, `labs/f03_computer/costs.py` | 18 Dec 2026 |
| Disk access | 100,000 ns | Assumption: round figure for teaching | Table F3.1, `labs/f03_computer/costs.py` | 18 Dec 2026 |
| Network access | 500,000 ns | Assumption: round figure for teaching | Table F3.1, `labs/f03_computer/costs.py` | 18 Dec 2026 |
| Disk against memory | 1,000 times | Derived: 100,000 / 100 | Table F3.2 | 18 Dec 2026 |
| Values in one byte | 256 | Derived: 2^8 | Chapter F3 | 18 Dec 2026 |
| 2^10 | 1,024 | Derived | Chapter F10 | 18 Dec 2026 |
| Halvings of a million items | about 20 | Derived: 2^20 is just over a million | Chapter F10 | 18 Dec 2026 |
| Counter after two threads add 100 each, no lock | 100 of 200 | Measured in the lab with a forced order | Chapter F3, `labs/f03_computer/races.py` | 18 Dec 2026 |
| Capacity of 8 workers at 40 ms | 200 requests per second | Derived, checked by seeded simulation | Table F10.2 | 18 Dec 2026 |
| Requests in flight at 2,000 per second and 50 ms | 100 | Derived: L = λW | Chapter 2 | 18 Dec 2026 |
| p99 at ρ = 0.9 and S = 10 ms | about 461 ms | Derived from the formulas in Appendix C | Table 2.1 | 18 Dec 2026 |
| Chance one of 100 servers is slow, each slow 1% of the time | 63% | Derived: 1 − 0.99^100 | Chapter 2 | 18 Dec 2026 |
| Five steps that each succeed 99 times in 100 | about 95 in 100 | Derived: 0.99^5 | Chapter F10 | 18 Dec 2026 |

Recheck rule: a measured or derived number stays valid while its lab output and formula do. An assumed number is rechecked whenever the book names a real machine or service.

## Appendix G: Diagram vocabulary

Every diagram in the book uses only these shapes and arrows. The full rules are in `figures/STYLE.md` section 7.

**Table G.1.** Which diagram answers which question

| Diagram | Question it answers | Use it for |
| --- | --- | --- |
| Context | Who and what does the system touch? | The boundary of one system |
| Container and component | What are the parts, and how are they wired? | Zooming in, one level at a time |
| Sequence | In what order do the parts talk? | One request or one failure, step by step |
| State | What can this thing be, and what moves it between states? | Orders, accounts, connections |
| Activity | What are the steps and the choices in a process? | Workflows and rules |
| Data | What facts are stored, and how do they relate? | Tables and keys |
| Deployment | Where does each part run? | Machines, regions, networks |

**Table G.2.** Things and their shapes

| Thing | Shape | Fill |
| --- | --- | --- |
| Person or user | Circle head and shoulders, or labelled stick figure | White |
| Client (browser, phone, device) | Rounded rectangle with a slanted top-left corner | Light grey |
| Service or process | Rounded rectangle | Light grey |
| Data store (database, file, cache) | Cylinder | Light grey |
| Queue or log | Wide rectangle divided into slots | Light grey |
| External system (not owned by us) | Rectangle with a double outline | White |
| The highlighted component | As its kind | Pale blue |
| The failed or slow component | As its kind | Pale orange |

**Table G.3.** Links and their arrows

| Link | Arrow |
| --- | --- |
| Request | Solid line, filled head |
| Response | Dashed line, open head |
| Asynchronous message | Solid line, open head, small envelope mark at the middle |
| Data copy or replication | Double line, filled head |
| Time or order (sequence) | Vertical lifelines; numbered steps in a circle |

Rules: a legend appears when more than three kinds of thing or link appear; a component has one name in the diagram, the text and the glossary; the level (context, container, component) is stated in the caption; time flows left to right, or top to bottom in a sequence; a trust boundary, network boundary or region is a dashed outline with its name at top left; no decoration.
