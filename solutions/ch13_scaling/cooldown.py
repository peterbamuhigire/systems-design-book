"""Chapter 13 answer key, exercise 5: a 15-minute scale-in cooldown."""
import math

from labs.ch13_scaling import salary_day_lab as lab


def autoscale_actions(cooldown_min=0, target_util=0.75, boot_min=10, every_min=5, spare=1, min_machines=3):
    running, pending, last_out = min_machines, [], -10**9
    machine_minutes = over = actions = 0
    for m in range(1440):
        running += sum(c for t, c in pending if t == m)
        pending = [(t, c) for t, c in pending if t > m]
        load = lab.load_at(m)
        if m % every_min == 0:
            want = max(min_machines, math.ceil(load / (lab.SMALL_CAPACITY * target_util)) + spare)
            coming = sum(c for _, c in pending)
            if want > running + coming:
                pending.append((m + boot_min, want - running - coming)); actions += 1; last_out = m
            elif want < running and m - last_out >= cooldown_min:
                running = want; actions += 1
        over += load > running * lab.SMALL_CAPACITY
        machine_minutes += running + sum(c for _, c in pending)
    return {"actions": actions, "cost": machine_minutes / 60, "overloaded_min": over}


if __name__ == "__main__":
    for cd in (0, 15):
        r = autoscale_actions(cd)
        print(f"cooldown {cd:>2} min: {r['actions']} scaling actions, cost {r['cost']:.0f}, overloaded {r['overloaded_min']} min")
