"""Chapter 61 lab: file sync for clinics with poor connectivity.

Health centres keep registers, reports and scanned forms in shared folders
that sync to the district over slow, metered links. Part A decides what to
upload after a small edit: fixed-size chunks or content-defined chunks.
Part B decides who may open a file: permissions copied onto every file, or
inherited from folders.
"""
import argparse
import hashlib
import random

# ---------------------------------------------------------------- Part A

_rng = random.Random(61)
GEAR = [_rng.getrandbits(32) for _ in range(256)]


def fixed_chunks(data, size=8192):
    return [data[i:i + size] for i in range(0, len(data), size)]


def cdc_chunks(data, mask_bits=13, min_size=2048, max_size=65536):
    """Content-defined chunking with a gear rolling hash: a chunk ends where the
    hash of the last bytes has its low `mask_bits` bits all zero (about every
    8 KB), so boundaries move with the content, not with offsets."""
    mask = (1 << mask_bits) - 1
    chunks, start, h = [], 0, 0
    for i, b in enumerate(data):
        h = ((h << 1) + GEAR[b]) & 0xFFFFFFFF
        length = i + 1 - start
        if (length >= min_size and h & mask == 0) or length >= max_size:
            chunks.append(data[start:i + 1])
            start, h = i + 1, 0
    if start < len(data):
        chunks.append(data[start:])
    return chunks


def to_upload(old, new, chunker):
    """Bytes the clinic must send: chunks of the new file the server lacks."""
    have = {hashlib.sha256(c).digest() for c in chunker(old)}
    new_chunks = chunker(new)
    return sum(len(c) for c in new_chunks if hashlib.sha256(c).digest() not in have), len(new_chunks)


def register(size=2_000_000, seed=610):
    rng = random.Random(seed)
    return bytes(rng.getrandbits(8) for _ in range(size))


def edited(data, at=10_000, insert=100, seed=611):
    rng = random.Random(seed)
    return data[:at] + bytes(rng.getrandbits(8) for _ in range(insert)) + data[at:]


# ---------------------------------------------------------------- Part B

def tree(clinics=20, departments=5, patients=50, files=4):
    """Folders as (path) -> parent, and the list of file paths."""
    parent, file_list = {"district": None}, []
    for c in range(clinics):
        cp = f"district/clinic{c}"
        parent[cp] = "district"
        for d in range(departments):
            dp = f"{cp}/dept{d}"
            parent[dp] = cp
            for p in range(patients):
                pp = f"{dp}/patient{p}"
                parent[pp] = dp
                for f in range(files):
                    fp = f"{pp}/file{f}.pdf"
                    parent[fp] = pp
                    file_list.append(fp)
    return parent, file_list


def can_read(user, path, parent, grants):
    """Inherited: walk up from the file until a folder grants or denies the user.
    Returns (allowed, lookups)."""
    lookups = 0
    while path is not None:
        lookups += 1
        rule = grants.get((path, user))
        if rule is not None:
            return rule == "allow", lookups
        path = parent[path]
    return False, lookups


def revoke(model, clinics=20, failure_after=0.6, checks=10_000, seed=612):
    """A nurse leaves clinic 3. With 'copied' permissions every file under the
    clinic holds its own copy of the grant, and the job that removes them stops
    part way. With 'inherited' permissions one grant is removed. Returns
    (records changed, files the nurse can still open, lookups for `checks`
    random access checks)."""
    parent, files = tree(clinics)
    clinic_files = [f for f in files if f.startswith("district/clinic3/")]
    rng = random.Random(seed)
    sample = [rng.choice(files) for _ in range(checks)]
    if model == "inherited":
        grants = {("district/clinic3", "nurse"): "allow"}  # one grant on the clinic folder
        grants.pop(("district/clinic3", "nurse"))         # revoking it changes one record
        changed = 1
        still = sum(can_read("nurse", f, parent, grants)[0] for f in clinic_files)
        lookups = sum(can_read("nurse", f, parent, grants)[1] for f in sample)
        return changed, still, lookups
    copies = {f: {"nurse"} for f in clinic_files}       # the grant copied onto each file
    stop = int(len(clinic_files) * failure_after)
    for f in clinic_files[:stop]:
        copies[f].discard("nurse")
    still = sum("nurse" in copies[f] for f in clinic_files)
    return stop, still, checks                          # one lookup per check


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 61 lab")
    ap.add_argument("--insert", type=int, default=100, help="bytes inserted into the register in Part A (default 100)")
    ap.add_argument("--failure-after", type=float, default=0.6,
                    help="share of files the copy-revoke job updates before it fails, Part B (default 0.6)")
    args = ap.parse_args()

    old = register()
    new = edited(old, insert=args.insert)
    print(f"Part A: a 2 MB register; {args.insert} bytes inserted near the start")
    for name, chunker in (("fixed 8 KB chunks", fixed_chunks), ("content-defined chunks", cdc_chunks)):
        sent, n = to_upload(old, new, chunker)
        print(f"  {name:22}: upload {sent:9,} bytes of {len(new):,} ({n} chunks in the file)")

    print("\nPart B: 20,000 files in 20 clinics; a nurse leaves clinic 3")
    for model in ("copied", "inherited"):
        changed, still, lookups = revoke(model, failure_after=args.failure_after)
        print(f"  {model:9}: {changed:5,} records changed; {still:4} files still open to the nurse; "
              f"{lookups:,} lookups for 10,000 access checks")
