"""Read-only network access: the one module in this repository that opens a URL.

Every request is a plain HTTP GET with no body. ``urllib`` turns a request into a POST the moment it
is handed ``data=``, so the README's strongest promise -- nothing here ever placed an order (AXIOMS
F3) -- is kept as a property of one function rather than of every file that happens to fetch
something. ``tests/test_net.py`` holds the boundary: no other shipped file may open a URL.

The retry policy lives here because it is a property of the transport, not of a venue. It was
written against Polymarket's Gamma API and is shared unchanged by the Kalshi and order-book clients.
"""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.request

__all__ = ["HEADERS", "RETRY_CODES", "get_json", "get_json_retry"]

#: The CLOB host 403s the default urllib agent. Found by probing, and a single unheaded probe once
#: nearly recorded "price history unavailable" as a hard blocker.
HEADERS = {"User-Agent": "Mozilla/5.0 (ordo-kairos gate1 adapter)"}

#: Transient upstream failures that deserve a retry. **422 is excluded on purpose**: it is Gamma's
#: honest answer that an offset is past the end, and retrying it would turn a legitimate stop
#: condition into a stall.
RETRY_CODES = frozenset({429, 500, 502, 503, 504})


def get_json(url: str, *, timeout: float = 40, headers: dict[str, str] | None = None):
    """GET ``url`` and parse the body as JSON. One attempt; every failure raises.

    ``headers`` replaces :data:`HEADERS` wholesale, for the callers whose hosts were probed with a
    different agent.
    """
    req = urllib.request.Request(url, headers=HEADERS if headers is None else headers)
    with urllib.request.urlopen(req, timeout=timeout) as fh:
        return json.loads(fh.read())


def get_json_retry(url: str, *, attempts: int = 4, timeout: float = 40, base_pause: float = 1.5,
                   headers: dict[str, str] | None = None):
    """:func:`get_json` with exponential backoff on transient upstream errors.

    A single HTTP 500 killed a 909-event sweep partway through its fourth window. Retrying is the
    fix; **swallowing** is not. A window that cannot be fetched completely is a window with markets
    silently missing from it, which biases an event count in a way nothing downstream could detect,
    so exhausting the retries re-raises rather than returning a short page.
    """
    last: Exception | None = None
    for i in range(attempts):
        try:
            return get_json(url, timeout=timeout, headers=headers)
        except urllib.error.HTTPError as e:
            if e.code not in RETRY_CODES:
                raise
            last = e
        except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError) as e:
            last = e
        if i < attempts - 1:
            time.sleep(base_pause * (2**i))
    assert last is not None
    raise last
