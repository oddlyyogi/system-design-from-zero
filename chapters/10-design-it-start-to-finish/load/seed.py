import json
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor

BASE = "http://app:8000"  # straight to the app, past the rate limit
COUNT = int(sys.argv[1]) if len(sys.argv) > 1 else 10_000


def create(i):
    body = json.dumps({"url": f"https://example.com/page/{i}"}).encode()
    headers = {"Content-Type": "application/json"}
    url = f"{BASE}/links"
    req = urllib.request.Request(url, data=body, headers=headers)
    with urllib.request.urlopen(req) as resp:
        return json.load(resp)["code"]


with ThreadPoolExecutor(max_workers=8) as pool:
    codes = list(pool.map(create, range(COUNT)))

with open("/load/codes.txt", "w") as f:
    f.write("\n".join(codes))
print(f"created {len(codes)} links, first {codes[0]}, last {codes[-1]}")
