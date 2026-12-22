"""Chapter 31 answer key, exercises 5 to 7. Run: python -m solutions.ch31_taxi_park.extensions"""
import threading
import time

from labs.ch31_taxi_park import taxi_park_lab as lab


class ReservedFirstFit(lab.FirstFit):
    """ex5: first fit, but the last 2 free large bays are kept for buses."""

    def choose(self, vehicle_size):
        free_large = sum(1 for b in self.bays if b.size == lab.Size.LARGE and b.vehicle is None)
        for bay in self.bays:
            if bay.fits(vehicle_size):
                if bay.size == lab.Size.LARGE and vehicle_size < lab.Size.LARGE and free_large <= 2:
                    continue
                return bay
        return None


def work_per_choice(n_bays=5000, arrivals=2000):
    """ex6: bays examined per choice by first fit, against heap operations by best fit,
    in a park of 5,000 small bays that fills up."""
    layout = (("SMALL", n_bays),)
    examined = 0
    p = lab.Park(layout=layout, strategy=lab.FirstFit)
    for i in range(arrivals):
        for bay in p.bays:
            examined += 1
            if bay.fits(lab.Size.SMALL):
                break
        p.arrive(f"boda-{i}")
    first = examined / arrivals
    best = 1 + 2 * (n_bays.bit_length())            # one pop: at most about 2 comparisons per level
    return first, best


def per_bay_locks(threads=8, per_thread=3, pause=0.001):
    """ex7: no park-wide lock. Each bay has its own lock; an attendant takes a
    bay only if it can lock it without waiting, and otherwise tries the next."""
    bays = [lab.Bay(i, lab.Size.SMALL) for i in range(100)]
    locks = [threading.Lock() for _ in bays]
    barrier = threading.Barrier(threads)
    retries = [0]
    guard = threading.Lock()

    def attendant(i):
        barrier.wait()
        for k in range(per_thread):
            for bay in bays:
                if bay.vehicle is None and locks[bay.number].acquire(blocking=False):
                    if bay.vehicle is None:          # check again now that we hold it
                        time.sleep(pause)
                        bay.vehicle = f"boda-{i}-{k}"
                        break
                    locks[bay.number].release()
                with guard:
                    retries[0] += 1

    ts = [threading.Thread(target=attendant, args=(i,)) for i in range(threads)]
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    taken = [b for b in bays if b.vehicle]
    return len(taken), retries[0]


if __name__ == "__main__":
    away, served = lab.day(ReservedFirstFit)
    print(f"ex5 first fit keeping 2 large bays for buses: turned away bus {away['bus']}, minibus {away['minibus']}, "
          f"boda {away['boda']}")
    first, best = work_per_choice()
    print(f"ex6 5,000 bays, 2,000 arrivals: first fit examines {first:,.0f} bays per choice on average; "
          f"a heap pop takes at most about {best} comparisons")
    taken, retries = per_bay_locks()
    print(f"ex7 a lock per bay, 8 attendants x 3: {taken} bays taken by 24 vehicles, {retries} bays passed over because "
          "they were taken or held")
