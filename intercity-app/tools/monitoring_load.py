"""Generate real HTTP traffic against local app, not synthetic metrics."""
import concurrent.futures
import time
import urllib.request

def load(_):
    for i in range(60):
        with urllib.request.urlopen("http://127.0.0.1:8080/health", timeout=5) as r:
            assert r.status == 200
        time.sleep(0.15)

with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
    list(pool.map(load, range(5)))
print("300 actual HTTP health requests completed.")
print(urllib.request.urlopen("http://127.0.0.1:8080/metrics").read().decode())
