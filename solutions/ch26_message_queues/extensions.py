"""Chapter 26 answer key, exercises 5 to 7, and the settings chosen in Table 26.3. Run: python -m solutions.ch26_message_queues.extensions"""
from labs.ch26_message_queues import reminder_queue_lab as lab

if __name__ == "__main__":
    for hb in (False, True):
        r = lab.run(visibility=30, heartbeat=hb)
        print(f"ex5 visibility 30 s, {'with heartbeats' if hb else 'no heartbeat   '}: {lab.fmt(r)}")
    for w in range(10, 31):
        r = lab.run(workers=w)
        if r["drained_min"] <= 10:
            print(f"ex6 fewest workers to send every reminder within 10 minutes: {w} ({r['drained_min']:.1f} min)")
            break
    for v in (30, 300):
        r = lab.run(visibility=v, crash_rate=0.10)
        print(f"ex7 10% of jobs crash, visibility {v:3} s: {lab.fmt(r)}")
    print(f"Table 26.3, 20 workers with heartbeats: {lab.fmt(lab.run(workers=20, heartbeat=True))}")
