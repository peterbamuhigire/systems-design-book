"""Chapter 23 answer key, exercises 5 to 7. Run: python -m solutions.ch23_proxy.extensions"""
import collections
import urllib.error

from labs.ch23_proxy import results_proxy_lab as lab


class CookieKeyedHandler(lab.ProxyHandler):
    """ex5: cache by URL *and* cookie, as a Vary: Cookie response requires."""
    def do_GET(self):
        orig = self.path
        key = orig + "|" + (self.headers.get("Cookie") or "")
        body = self.fresh(key)
        if body is None:
            body = self.fetch(key)
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


class StaleIfErrorHandler(lab.ProxyHandler):
    """ex7: keep expired entries; if the origin fails, serve the stale copy."""
    def do_GET(self):
        key = self.path
        body = self.fresh(key)
        if body is None:
            try:
                body = self.fetch(key)
            except (urllib.error.URLError, ConnectionError):
                old = self.server.cache.get(key)
                if old is None:
                    self.send_error(502)
                    return
                body = old[1]
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def replay(proxies, origin, clock, step=0.5, check_wrong=True):
    sent, wrong = collections.Counter(), 0
    for i, (path, student) in enumerate(lab.morning()):
        url = proxies[i % len(proxies)]                     # round robin across proxies
        body = lab.get(url + path, cookie=f"student={student}")
        sent[path.split("/")[1]] += 1
        if path == "/my-results" and body != f"results for {student}":
            wrong += 1
        clock.t += step
    return sent, origin.hits, wrong


def ex5():
    origin = lab.Origin(delay=0.0)
    ou = lab.start(origin)
    clock = lab.FakeClock()
    proxy = lab.Proxy(ou, ignore_cache_control=True, clock=clock)
    proxy.RequestHandlerClass = CookieKeyedHandler
    pu = lab.start(proxy)
    try:
        return replay([pu], origin, clock)
    finally:
        proxy.shutdown(); origin.shutdown()


def ex6(n_proxies=3):
    origin = lab.Origin(delay=0.0)
    ou = lab.start(origin)
    clock = lab.FakeClock()
    proxies = [lab.Proxy(ou, clock=clock) for _ in range(n_proxies)]
    urls = [lab.start(p) for p in proxies]
    try:
        return replay(urls, origin, clock)
    finally:
        for p in proxies:
            p.shutdown()
        origin.shutdown()


def ex7():
    """Warm the cache, stop the origin, move the clock past every pass list's
    max-age, and ask for every faculty's pass list."""
    origin = lab.Origin(delay=0.0)
    ou = lab.start(origin)
    clock = lab.FakeClock()
    results = {}
    for name, handler in (("plain proxy", lab.ProxyHandler), ("stale-if-error proxy", StaleIfErrorHandler)):
        proxy = lab.Proxy(ou, clock=clock)
        proxy.RequestHandlerClass = handler
        pu = lab.start(proxy)
        for f in lab.FACULTIES:
            lab.get(pu + "/pass-list/" + f)
        results[name] = (proxy, pu)
    origin.shutdown(); origin.server_close()
    clock.t += 120
    out = {}
    for name, (proxy, pu) in results.items():
        ok = 0
        for f in lab.FACULTIES:
            try:
                lab.get(pu + "/pass-list/" + f)
                ok += 1
            except urllib.error.URLError:
                pass
        proxy.shutdown()
        out[name] = ok
    return out


if __name__ == "__main__":
    sent, hits, wrong = ex5()
    print(f"ex5 key by URL + cookie: my-results {hits['my-results']} of {sent['my-results']} to origin; "
          f"results pages answered with someone else's results: {wrong}")
    sent, hits, _ = ex6()
    print(f"ex6 three proxies, round robin: pass lists {hits['pass-list']} of {sent['pass-list']} to origin "
          f"(one proxy: 48); logo {hits['logo.png']}")
    for name, ok in ex7().items():
        print(f"ex7 origin down, entries expired: {name}: {ok} of {len(lab.FACULTIES)} pass lists served")
