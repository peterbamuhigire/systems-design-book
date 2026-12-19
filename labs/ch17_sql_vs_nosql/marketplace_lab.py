"""Chapter 17 lab: a farmers' produce marketplace, modelled two ways.

Relational: cooperatives, farmers and listings in separate tables, joined on
read. Document: each listing is one JSON document that embeds its farmer and
cooperative. We count the work for a listing page and for renaming a
cooperative, then crash the document rename halfway.
"""
import argparse
import collections
import json
import random
import sqlite3

COOPS = 40
FARMERS_PER_COOP = 50
LISTINGS_PER_FARMER = 4
CROPS = ["maize", "beans", "coffee", "matooke", "cassava", "sorghum", "groundnuts"]


def generate(seed=17):
    rng = random.Random(seed)
    coops = [(c, f"Cooperative {c:02d}", rng.choice(["Mbale", "Lira", "Masaka", "Kasese"]))
             for c in range(COOPS)]
    farmers, listings = [], []
    for c in range(COOPS):
        for f in range(FARMERS_PER_COOP):
            fid = c * FARMERS_PER_COOP + f
            farmers.append((fid, f"Farmer {fid:04d}", c))
            for _ in range(LISTINGS_PER_FARMER):
                listings.append((len(listings), fid, rng.choice(CROPS),
                                 rng.randrange(1, 50) * 100, rng.randrange(800, 4000)))
    return coops, farmers, listings


def relational(coops, farmers, listings):
    db = sqlite3.connect(":memory:")
    db.executescript("""
        CREATE TABLE coops (id INTEGER PRIMARY KEY, name TEXT, district TEXT);
        CREATE TABLE farmers (id INTEGER PRIMARY KEY, name TEXT, coop_id INTEGER REFERENCES coops(id));
        CREATE TABLE listings (id INTEGER PRIMARY KEY, farmer_id INTEGER REFERENCES farmers(id),
                               crop TEXT, kg INTEGER, price_ugx INTEGER);""")
    db.executemany("INSERT INTO coops VALUES (?, ?, ?)", coops)
    db.executemany("INSERT INTO farmers VALUES (?, ?, ?)", farmers)
    db.executemany("INSERT INTO listings VALUES (?, ?, ?, ?, ?)", listings)
    return db


def documents(coops, farmers, listings):
    """One JSON document per listing, with its farmer and cooperative copied in."""
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE docs (id INTEGER PRIMARY KEY, body TEXT)")
    coop = {c[0]: c for c in coops}
    farmer = {f[0]: f for f in farmers}
    rows = []
    for lid, fid, crop, kg, price in listings:
        f = farmer[fid]; c = coop[f[2]]
        rows.append((lid, json.dumps({"crop": crop, "kg": kg, "price_ugx": price,
                                      "farmer": {"id": fid, "name": f[1]},
                                      "coop": {"id": c[0], "name": c[1], "district": c[2]}})))
    db.executemany("INSERT INTO docs VALUES (?, ?)", rows)
    return db


def listing_page_sql(db, lid):
    return db.execute("""SELECT l.crop, l.kg, l.price_ugx, f.name, c.name, c.district
                         FROM listings l JOIN farmers f ON f.id = l.farmer_id
                         JOIN coops c ON c.id = f.coop_id WHERE l.id = ?""", (lid,)).fetchone()


def listing_page_doc(db, lid):
    d = json.loads(db.execute("SELECT body FROM docs WHERE id = ?", (lid,)).fetchone()[0])
    return (d["crop"], d["kg"], d["price_ugx"], d["farmer"]["name"], d["coop"]["name"], d["coop"]["district"])


def rename_sql(db, coop_id, new_name):
    cur = db.execute("UPDATE coops SET name = ? WHERE id = ?", (new_name, coop_id))
    db.commit()
    return cur.rowcount


def rename_docs(db, coop_id, new_name, crash_after=None):
    """Rewrite every document that embeds the cooperative, one at a time, as a
    document store without multi-document transactions would. `crash_after`
    stops the job after that many documents."""
    ids = [r[0] for r in db.execute(
        "SELECT id FROM docs WHERE json_extract(body, '$.coop.id') = ?", (coop_id,))]
    done = 0
    for i in ids:
        if crash_after is not None and done == crash_after:
            break
        db.execute("UPDATE docs SET body = json_set(body, '$.coop.name', ?) WHERE id = ?",
                   (new_name, i))
        db.commit()                                    # each document saved on its own
        done += 1
    return done, len(ids)


def names_seen(db, coop_id):
    """How many of the cooperative's listings show each name."""
    return collections.Counter(r[0] for r in db.execute(
        "SELECT json_extract(body, '$.coop.name') FROM docs WHERE json_extract(body, '$.coop.id') = ?",
        (coop_id,)))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Chapter 17 lab")
    ap.add_argument("--crash-after", type=int, default=80,
                    help="documents rewritten before the rename job crashes (default 80)")
    args = ap.parse_args()
    coops, farmers, listings = generate()
    sql, doc = relational(coops, farmers, listings), documents(coops, farmers, listings)
    print(f"{COOPS} cooperatives, {len(farmers):,} farmers, {len(listings):,} listings\n")

    print("Part A: one listing page")
    print(f"  relational: 1 query joining 3 tables  -> {listing_page_sql(sql, 1234)}")
    print(f"  document:   1 read of 1 document      -> {listing_page_doc(doc, 1234)}")
    print(f"  same answer: {listing_page_sql(sql, 1234) == listing_page_doc(doc, 1234)}")

    print("\nPart B: Cooperative 07 renames itself")
    n = rename_sql(sql, 7, "Elgon Hills Growers")
    print(f"  relational: {n} row updated; every listing page shows the new name at once")
    done, total = rename_docs(doc, 7, "Elgon Hills Growers")
    print(f"  document:   {done} of {total} documents rewritten")

    print(f"\nPart C: the document rename again, crashing after {args.crash_after} documents")
    doc = documents(coops, farmers, listings)
    done, total = rename_docs(doc, 7, "Elgon Hills Growers", crash_after=args.crash_after)
    print(f"  {done} of {total} rewritten; names now shown for Cooperative 07's listings:")
    for name, count in sorted(names_seen(doc, 7).items()):
        print(f"    {name:22} {count} listings")
