"""Chapter 82 lab: leak one school's data to another, then prove the fix."""
import copy

PUPILS = [
    {"id": 1, "tenant": "school_a", "name": "Amina"},
    {"id": 2, "tenant": "school_a", "name": "Brian"},
    {"id": 3, "tenant": "school_b", "name": "Chipo"},
    {"id": 4, "tenant": "school_b", "name": "Dawit"},
]
MODELS = {
    "shared tables": "one set of tables, a tenant column on every row; cheapest, weakest wall",
    "separate schemas": "one database, one schema per tenant; middle cost and isolation",
    "separate databases": "one database per tenant; strongest wall, highest cost and effort",
}


def cache_key(tenant, name):
    return f"{tenant}:{name}"


class ResultsSystem:
    def __init__(self, leaky):
        self.leaky = leaky
        self.cache = {}

    def query_pupils(self, tenant):
        if not tenant:
            raise ValueError("tenant context required")
        return [copy.copy(p) for p in PUPILS if p["tenant"] == tenant]

    def pupil_list(self, tenant):
        """Cached read path. The leaky build forgets the tenant in the key."""
        if not tenant:
            raise ValueError("tenant context required")
        key = "pupil_list" if self.leaky else cache_key(tenant, "pupil_list")
        if key not in self.cache:
            self.cache[key] = self.query_pupils(tenant)
        return self.cache[key]

    def job_summary(self, tenant):
        return self.query_pupils(tenant)

    def export(self, tenant):
        return self.query_pupils(tenant)


def isolation_suite(build):
    """Run every read path as each tenant after the other has warmed it. Return failures, one per path."""
    paths = {"query": lambda s, t: s.query_pupils(t), "cache": lambda s, t: s.pupil_list(t),
             "job": lambda s, t: s.job_summary(t), "export": lambda s, t: s.export(t)}
    failures = {}
    tenants = ("school_a", "school_b")
    for a in tenants:
        b = tenants[1] if a == tenants[0] else tenants[0]
        for name, read in paths.items():
            system = ResultsSystem(leaky=build.leaky)
            read(system, a)
            seen = {p["tenant"] for p in read(system, b)}
            if seen != {b} and name not in failures:
                failures[name] = f"{name}: {b} saw rows of {sorted(seen - {b})}"
    return [failures[n] for n in paths if n in failures]


class TenantLimiter:
    def __init__(self, per_tenant):
        self.per_tenant = per_tenant
        self.used = {}

    def allow(self, tenant):
        self.used[tenant] = self.used.get(tenant, 0) + 1
        return self.used[tenant] <= self.per_tenant


class TenantNumbers:
    def __init__(self):
        self._n = {}

    def issue(self, tenant, doc_type):
        key = (tenant, doc_type)
        self._n[key] = self._n.get(key, 0) + 1
        return self._n[key]


def advise(customers, high_risk):
    if high_risk:
        return "separate databases"
    return "shared tables" if customers >= 100 else "separate schemas"


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--build", choices=("both", "leaky", "fixed"), default="both", help="which build to test")
    ap.add_argument("--limit", type=int, default=3, help="calls each tenant may make")
    ap.add_argument("--calls", type=int, default=5, help="calls the noisy tenant makes")
    ap.add_argument("--customers", type=int, default=500, help="customers for the model advice")
    ap.add_argument("--high-risk", action="store_true", help="customer data is high risk")
    args = ap.parse_args()
    builds = {"both": (True, False), "leaky": (True,), "fixed": (False,)}[args.build]
    for leaky in builds:
        build = "leaky" if leaky else "fixed"
        failures = isolation_suite(ResultsSystem(leaky=leaky))
        print(f"{build} build: {len(failures)} isolation failure(s)", *failures)
    lim = TenantLimiter(args.limit)
    print("noisy tenant:", [lim.allow("school_a") for _ in range(args.calls)], "| quiet tenant:", lim.allow("school_b"))
    nums = TenantNumbers()
    print("numbers:", [nums.issue("school_a", "report") for _ in range(3)], [nums.issue("school_b", "report") for _ in range(2)])
    risk = "high" if args.high_risk else "normal"
    print(f"advice for {args.customers} customers, {risk} risk:", advise(args.customers, args.high_risk))
