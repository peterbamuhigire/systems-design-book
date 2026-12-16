"""Chapter 19 answer key, exercises 4 to 6. Run: python -m solutions.ch19_data_replication.extensions"""
from labs.ch19_data_replication import sacco_log_lab as lab

if __name__ == "__main__":
    print("ex4 async loss grows with the transaction rate:")
    for rate in (25, 50, 100, 200):
        r = lab.run("async", rate=rate)
        print(f"  {rate:4} tx/s: {r['acknowledged_lost']:3} acknowledged transactions lost")
    print("ex5 promoting each follower in turn:")
    for mode in ("async", "semi-sync"):
        for f in lab.FOLLOWERS:
            print(f"  {mode:9} promote {f:12}: {lab.run(mode, promote=f)['acknowledged_lost']} acknowledged transactions lost")
    print("ex6 async loss by crash time:")
    for c in (10, 30, 50):
        print(f"  crash at {c:2} s: {lab.run('async', crash_at=c)['acknowledged_lost']} lost")
