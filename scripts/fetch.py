"""Download one file with parallel range requests; a single connection was slow through the proxy.

usage: fetch.py URL OUT. Uses the CA bundle in SSL_CERT_FILE if set.
"""

import os
import ssl
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor

url, out = sys.argv[1:3]
context = ssl.create_default_context(cafile=os.environ.get("SSL_CERT_FILE") or None)


def open_url(headers: dict[str, str] | None = None):
    return urllib.request.urlopen(
        urllib.request.Request(url, headers=headers or {}), context=context
    )


with open_url({"Range": "bytes=0-0"}) as head:
    ranged = head.status == 206
    size = int(head.headers["Content-Range"].split("/")[1]) if ranged else 0
with open(out, "wb") as handle:
    if not ranged or size < 1 << 24:
        with open_url() as answer:
            handle.write(answer.read())
        sys.exit(0)
    handle.truncate(size)
step = -(-size // 16)


def part(start: int) -> None:
    end = min(start + step, size) - 1
    with open_url({"Range": f"bytes={start}-{end}"}) as answer, open(out, "r+b") as handle:
        handle.seek(start)
        while chunk := answer.read(1 << 20):
            handle.write(chunk)
    if os.path.getsize(out) != size:
        raise SystemExit("size changed")


with ThreadPoolExecutor(8) as pool:
    list(pool.map(part, range(0, size, step)))
print(out, size, "bytes")
