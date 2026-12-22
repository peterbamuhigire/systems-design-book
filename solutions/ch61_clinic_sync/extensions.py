"""Chapter 61 answer key, exercises 5 to 7. Run: python -m solutions.ch61_clinic_sync.extensions"""
import hashlib

from labs.ch61_clinic_sync import sync_lab as lab


def average_sizes(bits=(11, 13, 15)):
    """ex5: average chunk size about 2 KB, 8 KB and 32 KB."""
    old = lab.register()
    new = lab.edited(old)
    out = []
    for b in bits:
        chunker = lambda d, b=b: lab.cdc_chunks(d, mask_bits=b, min_size=(1 << b) // 4, max_size=(1 << b) * 8)
        sent, n = lab.to_upload(old, new, chunker)
        out.append((1 << b, sent, n))
    return out


def dedup(clinics=20, size=1_000_000):
    """ex6: every clinic holds the same guideline document with its own name
    stamped on the first page. Unique bytes the district stores."""
    base = lab.register(size, seed=613)
    copies = [f"Health centre {c:02d}\n".encode() * (c % 3 + 1) + base for c in range(clinics)]
    out = []
    for name, chunker in (("whole files", lambda d: [d]), ("fixed 8 KB", lab.fixed_chunks), ("content-defined", lab.cdc_chunks)):
        unique = {}
        for d in copies:
            for c in chunker(d):
                unique[hashlib.sha256(c).digest()] = len(c)
        out.append((name, sum(unique.values())))
    return out


def confidential():
    """ex7: the nurse works at clinic 4; patient 7's folder in its dept 0 is
    marked confidential with a deny rule for the nurse."""
    parent, files = lab.tree()
    grants = {("district/clinic4", "nurse"): "allow", ("district/clinic4/dept0/patient7", "nurse"): "deny"}
    clinic = [f for f in files if f.startswith("district/clinic4/")]
    open_ = sum(lab.can_read("nurse", f, parent, grants)[0] for f in clinic)
    other = sum(lab.can_read("nurse", f, parent, grants)[0] for f in files if f.startswith("district/clinic5/"))
    return len(clinic), open_, other


if __name__ == "__main__":
    for avg, sent, n in average_sizes():
        print(f"ex5 average chunk about {avg // 1024} KB: upload {sent:,} bytes; {n} chunks to list")
    for name, stored in dedup():
        print(f"ex6 20 clinics' copies stored as {name}: {stored:,} bytes")
    n, open_, other = confidential()
    print(f"ex7 the nurse can open {open_} of clinic 4's {n} files (the confidential folder's 4 are denied); "
          f"{other} files at clinic 5")
