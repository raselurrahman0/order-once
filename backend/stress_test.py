"""Fire 30 simultaneous requests with ONE key at the running server."""
import json
import uuid
from concurrent.futures import ThreadPoolExecutor
from urllib.request import Request, urlopen

URL = "http://127.0.0.1:8000/api/orders"
KEY = str(uuid.uuid4())


def count():
    return json.load(urlopen(URL))["count"]


def send(_):
    req = Request(URL, data=b'{"size": 41}', headers={"Idempotency-Key": KEY})
    with urlopen(req) as res:
        return res.status


before = count()
with ThreadPoolExecutor(30) as pool:
    codes = list(pool.map(send, range(30)))
added = count() - before
print(f"sent=30 created={codes.count(201)} duplicates={codes.count(200)} rows_added={added}")
print("PASS" if added == 1 else "FAIL")
