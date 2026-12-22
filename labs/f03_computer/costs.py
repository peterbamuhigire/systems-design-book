"""Chapter F3 lab: what memory, disk and network cost, and what that looks like in human time.

The measured network figure is a loopback round trip: it never leaves the machine, so
it can come out faster than a disk write on some computers. A real wire is slower.

Default output is fixed (nominal figures scaled so 1 ns is 1 s). Use --measure to
time your own machine; measured numbers vary, so they are never part of the default.
"""
import argparse
import os
import socket
import sys
import tempfile
import threading
import time

# Nominal order-of-magnitude costs in nanoseconds (round figures for teaching).
NOMINAL_NS = {"memory": 100, "disk": 100_000, "network": 500_000}


def scaled_table():
    """Return [(name, seconds)] where 1 ns of machine time is 1 s of human time."""
    return [(k, v) for k, v in NOMINAL_NS.items()]


def _median(values):
    values = sorted(values)
    return values[len(values) // 2]


def _memory_once(buf, i):
    t = time.perf_counter_ns()
    buf[i % len(buf)] += 1
    return time.perf_counter_ns() - t


def _disk_once(path, data):
    t = time.perf_counter_ns()
    with open(path, "wb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())               # without this the write may stop in the memory cache
    with open(path, "rb") as f:
        f.read()
    return time.perf_counter_ns() - t


def _network_once(port):
    t = time.perf_counter_ns()
    with socket.create_connection(("127.0.0.1", port), timeout=5) as c:
        c.sendall(b"x")
        c.recv(1)
    return time.perf_counter_ns() - t


def measure(repeats=200):
    """Median nanoseconds for one memory update, one file write and read, one loopback connection and reply."""
    buf = [0] * 1024
    srv = socket.socket()
    srv.bind(("127.0.0.1", 0))
    srv.listen(8)

    def echo():
        while True:
            try:
                conn, _ = srv.accept()
            except OSError:
                return
            with conn:
                data = conn.recv(1)
                if data:
                    conn.sendall(data)

    threading.Thread(target=echo, daemon=True).start()
    port = srv.getsockname()[1]
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "probe.bin")
        data = b"x" * 4096
        mem = [_memory_once(buf, i) for i in range(repeats)]
        disk = [_disk_once(path, data) for _ in range(repeats)]
        net = [_network_once(port) for _ in range(repeats)]
    srv.close()
    return {"memory": max(1, _median(mem)), "disk": _median(disk), "network": _median(net)}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Scaled access times for memory, disk and network.")
    ap.add_argument("--measure", action="store_true", help="also time this machine (values vary)")
    args = ap.parse_args(argv)
    print("Nominal costs, scaled so 1 nanosecond is 1 second")
    for name, ns in scaled_table():
        print(f"  {name:<8} {ns:>9,} s  (about {ns / 86400:.2f} days)")
    if args.measure:
        print("Measured on this machine (median nanoseconds)")
        for name, ns in measure().items():
            print(f"  {name:<8} {ns:>12,} ns")


if __name__ == "__main__":
    main(sys.argv[1:])
