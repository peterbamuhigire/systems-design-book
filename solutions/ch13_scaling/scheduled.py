"""Chapter 13 answer key, step 6: autoscaling plus a scheduled scale-out at 16:45."""
import math

from labs.ch13_scaling import salary_day_lab as lab


def autoscale_with_schedule(target_util=0.75, boot_min=10, every_min=5, spare=1,
                            min_machines=3, schedule_at=16 * 60 + 45, schedule_for=3000):
    running, pending = min_machines, []
    machine_minutes, over, worst = 0, 0, 0.0
    floor_until = 17 * 60 + 30                       # keep the scheduled fleet until 17:30
    floor = math.ceil(schedule_for / (lab.SMALL_CAPACITY * target_util)) + spare
    for m in range(1440):
        running += sum(c for t, c in pending if t == m)
        pending = [(t, c) for t, c in pending if t > m]
        load = lab.load_at(m)
        if m == schedule_at:
            coming = sum(c for _, c in pending)
            if floor > running + coming:
                pending.append((m + boot_min, floor - running - coming))
        if m % every_min == 0:
            want = max(min_machines, math.ceil(load / (lab.SMALL_CAPACITY * target_util)) + spare)
            if schedule_at <= m < floor_until:
                want = max(want, floor)
            coming = sum(c for _, c in pending)
            if want > running + coming:
                pending.append((m + boot_min, want - running - coming))
            elif want < running:
                running = want
        cap = running * lab.SMALL_CAPACITY
        over += load > cap
        worst = max(worst, load / cap)
        machine_minutes += running + sum(c for _, c in pending)
    return {"cost": machine_minutes / 60 * lab.SMALL_PRICE, "overloaded_min": over,
            "worst_util": worst}


if __name__ == "__main__":
    base = lab.autoscale()
    sched = autoscale_with_schedule()
    print(f"reactive only:        cost {base['cost']:.0f}, overloaded {base['overloaded_min']} min, worst {base['worst_util']:.0%}")
    print(f"plus 16:45 schedule:  cost {sched['cost']:.0f}, overloaded {sched['overloaded_min']} min, worst {sched['worst_util']:.0%}")
