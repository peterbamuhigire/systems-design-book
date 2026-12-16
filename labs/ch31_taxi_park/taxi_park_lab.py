"""Chapter 31 lab: assigning bays in a taxi park for buses, minibuses and boda-bodas.

The park has large bays (a bus or anything smaller), medium bays (a minibus
or a boda-boda) and small bays (boda-bodas only). Bays are numbered from the
entrance, and the large bays are nearest. Part A runs a day of arrivals with
two assignment strategies, swapped in through one interface (the Strategy
pattern). Part B runs the gate from many threads at once, with and without
a lock.
"""
import abc
import argparse
import enum
import heapq
import random
import threading
import time


class Size(enum.IntEnum):
    SMALL = 1        # boda-boda
    MEDIUM = 2       # minibus taxi
    LARGE = 3        # bus


VEHICLE_SIZE = {"boda": Size.SMALL, "minibus": Size.MEDIUM, "bus": Size.LARGE}


class Bay:
    def __init__(self, number, size):
        self.number, self.size, self.vehicle = number, size, None

    def fits(self, vehicle_size):
        return self.vehicle is None and self.size >= vehicle_size


class Strategy(abc.ABC):
    """Chooses a bay for a vehicle, and learns when a bay becomes free."""

    def __init__(self, bays):
        self.bays = bays

    @abc.abstractmethod
    def choose(self, vehicle_size):
        """Return a free bay that fits, or None."""

    def released(self, bay):
        pass


class FirstFit(Strategy):
    """The free bay nearest the entrance that fits: scans every bay."""

    def choose(self, vehicle_size):
        for bay in self.bays:
            if bay.fits(vehicle_size):
                return bay
        return None


class BestFit(Strategy):
    """The smallest size of free bay that fits; the nearest bay of that size.
    One min-heap of free bay numbers per size gives each answer in O(log n)."""

    def __init__(self, bays):
        super().__init__(bays)
        self.free = {s: [] for s in Size}
        for b in bays:
            heapq.heappush(self.free[b.size], b.number)

    def choose(self, vehicle_size):
        for size in Size:
            if size >= vehicle_size and self.free[size]:
                return self.bays[heapq.heappop(self.free[size])]
        return None

    def released(self, bay):
        heapq.heappush(self.free[bay.size], bay.number)


class Park:
    def __init__(self, layout=(("LARGE", 6), ("MEDIUM", 20), ("SMALL", 30)), strategy=FirstFit, locked=True):
        self.bays = []
        for name, count in layout:
            for _ in range(count):
                self.bays.append(Bay(len(self.bays), Size[name]))
        self.strategy = strategy(self.bays)
        self.lock = threading.Lock() if locked else None

    def arrive(self, vehicle, pause=0.0):
        """Assign a bay; `pause` widens the gap between choosing and taking it (Part B)."""
        if self.lock:
            with self.lock:
                return self._arrive(vehicle, pause)
        return self._arrive(vehicle, pause)

    def _arrive(self, vehicle, pause):
        bay = self.strategy.choose(VEHICLE_SIZE[vehicle.split("-")[0]])
        if bay is None:
            return None
        if pause:
            time.sleep(pause)
        if bay.vehicle is not None:
            bay.vehicle = bay.vehicle + "+" + vehicle        # two vehicles told to use one bay
        else:
            bay.vehicle = vehicle
        return bay

    def leave(self, bay):
        if self.lock:
            with self.lock:
                self._leave(bay)
        else:
            self._leave(bay)

    def _leave(self, bay):
        bay.vehicle = None
        self.strategy.released(bay)


def day(strategy, seed=31, hours=12):
    """Arrivals per hour and minutes parked, per vehicle type (a busy park day)."""
    rng = random.Random(seed)
    demand = {"boda": (40, 20), "minibus": (14, 45), "bus": (3, 90)}
    events = []
    for kind, (per_hour, stay) in demand.items():
        t = 0.0
        while True:
            t += rng.expovariate(per_hour / 60)
            if t >= hours * 60:
                break
            events.append((t, kind, rng.expovariate(1 / stay)))
    events.sort()
    park = Park(strategy=strategy)
    leaving, turned_away, served = [], {k: 0 for k in demand}, {k: 0 for k in demand}
    for n, (t, kind, stay) in enumerate(events):
        while leaving and leaving[0][0] <= t:
            _, _, bay = heapq.heappop(leaving)
            park.leave(bay)
        bay = park.arrive(f"{kind}-{n}")
        if bay is None:
            turned_away[kind] += 1
        else:
            served[kind] += 1
            heapq.heappush(leaving, (t + stay, n, bay))
    return turned_away, served


def gate_race(locked, threads=8, per_thread=3, pause=0.001):
    """Many gate attendants assign bays at once. Returns (vehicles assigned,
    bays occupied): any difference is vehicles sent to a bay already taken."""
    park = Park(layout=(("SMALL", 100),), strategy=FirstFit, locked=locked)
    barrier = threading.Barrier(threads)

    def attendant(i):
        barrier.wait()
        for k in range(per_thread):
            park.arrive(f"boda-{i}-{k}", pause)

    ts = [threading.Thread(target=attendant, args=(i,)) for i in range(threads)]
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    occupied = [b for b in park.bays if b.vehicle]
    return sum(len(b.vehicle.split("+")) for b in occupied), len(occupied)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 31 lab")
    ap.add_argument("--threads", type=int, default=8, help="gate attendants working at once in Part B (default 8)")
    args = ap.parse_args()

    print("Part A: a 12-hour day; 6 large, 20 medium and 30 small bays, large bays nearest the entrance")
    print("  strategy   turned away: bus  minibus  boda   (served: bus  minibus  boda)")
    for name, s in (("first fit", FirstFit), ("best fit", BestFit)):
        away, served = day(s)
        print(f"  {name:10} {away['bus']:16} {away['minibus']:8} {away['boda']:5}   "
              f"{served['bus']:12} {served['minibus']:8} {served['boda']:5}")

    print(f"\nPart B: {args.threads} attendants assign 3 boda-bodas each, all at once")
    for locked in (False, True):
        vehicles, bays = gate_race(locked, threads=args.threads)
        print(f"  {'with a lock   ' if locked else 'without a lock'}: {vehicles} vehicles in {bays} bays; "
              f"{vehicles - bays} sent to a bay already taken")
