"""Chapter 17 answer key, exercise 6: 10,000 listing pages in each model."""
import random
import time

from labs.ch17_sql_vs_nosql import marketplace_lab as lab

if __name__ == "__main__":
    coops, farmers, listings = lab.generate()
    sql, doc = lab.relational(coops, farmers, listings), lab.documents(coops, farmers, listings)
    ids = [random.Random(6).randrange(len(listings)) for _ in range(10_000)]
    for name, fn, db in (("relational join", lab.listing_page_sql, sql), ("document read", lab.listing_page_doc, doc)):
        t = time.perf_counter()
        for i in ids:
            fn(db, i)
        print(f"{name:16} {(time.perf_counter() - t) / len(ids) * 1e6:6.1f} microseconds per page")
