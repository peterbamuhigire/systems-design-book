# Chapter 20 answer key: Data redundancy

## Lab steps

- **Step 2.** 145,569 bytes of records; disk 2 deleted, rebuilt, and the records read back identical to the original (True).
- **Step 3.** With `--lose 4` the parity disk itself is rebuilt from the four data disks, and the records are again identical.
- **Step 4.** With `--lose 1,3` the rebuild fails: one XOR equation cannot recover two unknowns.
- **Step 5.** For 1,800 disks at a 2% annual failure rate and 24 h repairs: 3 copies, 1.08e-07 loss events a year (one every 9.25 million years), 200% extra storage; 4+1 parity, 7.89e-03 (one every 127 years), 25% extra; 6+3 erasure, 3.32e-10 (one every 3 billion years), 50% extra.
- **Step 6.** With `--repair-hours 168`, 4+1 parity loses data about once every 18 years; 3 copies once every 188,811 years.
- **Step 7.** Simulated over formula, for 4+1 parity: 0.85 at 300% AFR, 0.95 at 100%, 1.01 at 30%. The formula slightly overstates loss when failures are frequent (it ignores time disks spend already down) and converges as failures become rarer, so at the real 2% rate it can be trusted, provided failures are independent.

## Recall

1. The parity block is the XOR of the data blocks, so XOR of all the surviving blocks gives back the missing one. Any one missing block (data or parity) is one unknown in one equation.
2. 3 copies: 200% extra; 4+1 parity: 25%; 6+3 erasure: 50%.
3. Data is lost when more disks fail during one repair window than the scheme survives. The loss rate grows with the repair time to the power of the number of failures tolerated, so faster repairs help the stronger schemes most.

## Apply

4. Raw disk: three copies need 10 + 200% of 10 = 30 TB and survive 2 failures; 4+1 parity needs 10 × 5 / 4 = 12.5 TB and survives 1; 6+3 erasure coding needs 10 × 9 / 6 = 15 TB and survives 3. The common wrong answer reads "200% extra" as 200% in total and gives 20 TB for three copies; extra storage is added to the original.

## Extend the lab

5. Measured with `python -m solutions.ch20_data_redundancy.extensions`: halving repairs from 24 to 12 h cuts the loss rate 4x for 3 copies, 2x for 4+1 parity and 8x for 6+3 erasure.
6. Rebuilding one failed 8 TB disk reads 8 TB from 1 disk for 3 copies, 32 TB from 4 disks for 4+1 parity and 48 TB from 6 disks for 6+3 erasure. Erasure coding saves storage but costs network and disk time on every repair, which lengthens the repair window.
7. Measured: for 4+1 parity at 30% AFR and 72 h repairs, the formula gives 0.0148 loss events per group-year and the independent simulation 0.0150. If survivors fail 10 times faster during a rebuild (same batch, rebuild stress), the simulation gives 0.1391, 9.4 times the formula. Correlated failures break the independence assumption; spread each group across batches, enclosures and racks.

## Diagnose

8. Redundancy protects against disks dying, not against bad writes. A deletion, a corrupted record or ransomware encryption is copied faithfully to every block, so all nine pieces carry the damage. Disks bought together can also fail together during a rebuild, which the lab's correlated run shows (9.4 times the formula). Keep independent, versioned backups as well.

## Interview question

9. Separate the two jobs: redundancy keeps the service running through disk failures; backups recover from deletion, corruption and ransomware, which redundancy copies faithfully. For the records store, use erasure coding such as 6+3 across at least nine failure domains (disks in different enclosures or racks), which beats three copies on durability at a quarter of the extra storage, and keep a small, hot set (recent admissions) as three copies for fast reads. Keep repair time short with automatic rebuilds and spare capacity, and run a scrubber that reads every block regularly so silent errors are found while redundancy remains. Take daily immutable backups to a second site, encrypt everything (patient data), and test a restore every quarter. Report durability as the formula's estimate with its assumptions stated, not as a guarantee.

## Write your own

10. A good answer adds the overhead to the original size, puts no two copies where one event can take both, and knows that copies are not backups.

    Sample: a small clinic has 80 GB. Three copies need 240 GB, and 4+1 parity needs 80 × 5 / 4 = 100 GB. The clinic keeps one copy on the office computer, one on a disk at the district office and one with a cloud provider. A fire takes only one of them. If the copies follow every change at once, a file deleted by mistake disappears from all three, so the clinic also keeps a weekly backup that is never overwritten for a month.

    The common mistake is three copies in one building: three disks, but a single failure domain.
