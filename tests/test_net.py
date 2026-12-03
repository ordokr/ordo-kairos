"""``kairos.net``: the read-only transport, and the boundary that keeps it the only one."""

from __future__ import annotations

import ast
import io
import json
import unittest
import urllib.error
from pathlib import Path
from unittest import mock

from kairos import net

ROOT = Path(__file__).resolve().parent.parent


def _shipped() -> list[Path]:
    packages = [d for d in ROOT.iterdir()
                if d.is_dir() and d.name != "tests" and (d / "__init__.py").is_file()]
    return sorted([*ROOT.glob("*.py"), *(p for d in packages for p in d.rglob("*.py"))])


class TestNetIsTheOnlyWayOut(unittest.TestCase):
    """F3, structurally: one function opens URLs, and it cannot send a body."""

    #: Modules that can open a connection. Importing any of them outside ``kairos/net.py`` is a
    #: second way out, whatever it is used for.
    TRANSPORTS = {"urllib.request", "http.client", "socket", "ssl", "ftplib", "smtplib"}

    def test_no_other_shipped_file_imports_a_transport(self):
        offenders = []
        files = _shipped()
        self.assertIn(ROOT / "runners" / "gatesm.py", files, "the scan must reach the runners")
        for path in files:
            if path == ROOT / "kairos" / "net.py":
                continue
            for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
                if isinstance(node, ast.Import):
                    names = [a.name for a in node.names]
                elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                    names = [node.module] + [f"{node.module}.{a.name}" for a in node.names]
                else:
                    continue
                bad = [n for n in names if n in self.TRANSPORTS]
                if bad:
                    offenders.append(f"{path.relative_to(ROOT).as_posix()}: {bad}")
        self.assertEqual(offenders, [], "network access must go through kairos.net")

    def test_every_request_is_a_bodiless_get(self):
        seen = []

        def fake_urlopen(req, timeout):
            seen.append(req)
            return io.BytesIO(b'{"ok": true}')

        with mock.patch("urllib.request.urlopen", fake_urlopen):
            self.assertEqual(net.get_json("https://example.invalid/x"), {"ok": True})
            net.get_json("https://example.invalid/y", headers={"User-Agent": "probe"})
        self.assertEqual([r.get_method() for r in seen], ["GET", "GET"])
        self.assertTrue(all(r.data is None for r in seen))
        self.assertEqual(seen[0].get_header("User-agent"), net.HEADERS["User-Agent"])
        self.assertEqual(seen[1].get_header("User-agent"), "probe",
                         "a caller's headers replace the default rather than merging with it")


class TestTransientFailureHandling(unittest.TestCase):
    """A single HTTP 500 killed a 909-event sweep partway through its fourth window.

    Retrying is the fix; swallowing is not. A window fetched short is a window with markets silently
    missing, which biases an event count in a way nothing downstream can see.
    """

    def setUp(self):
        patcher = mock.patch.object(net.time, "sleep", lambda s: None)
        patcher.start()
        self.addCleanup(patcher.stop)

    @staticmethod
    def _err(code):
        return urllib.error.HTTPError("http://x", code, "err", None, None)

    def _calls(self, *outcomes):
        """A fake ``get_json`` that raises or returns each outcome in turn, and counts."""
        calls = {"n": 0}

        def fake(url, **_):
            outcome = outcomes[min(calls["n"], len(outcomes) - 1)]
            calls["n"] += 1
            if isinstance(outcome, BaseException):
                raise outcome
            return outcome

        return calls, fake

    def test_a_transient_server_error_is_retried_and_recovers(self):
        calls, fake = self._calls(self._err(500), self._err(500), [{"id": "ok"}])
        with mock.patch.object(net, "get_json", fake):
            self.assertEqual(net.get_json_retry("u"), [{"id": "ok"}])
        self.assertEqual(calls["n"], 3)

    def test_422_is_never_retried_because_it_is_the_stop_condition(self):
        """422 is Gamma's honest 'past the end'. Retrying it turns a stop into a stall."""
        calls, fake = self._calls(self._err(422))
        with mock.patch.object(net, "get_json", fake):
            with self.assertRaises(urllib.error.HTTPError):
                net.get_json_retry("u")
        self.assertEqual(calls["n"], 1, "422 must not be retried")

    def test_a_persistent_failure_raises_rather_than_returning_a_short_page(self):
        calls, fake = self._calls(self._err(503))
        with mock.patch.object(net, "get_json", fake):
            with self.assertRaises(urllib.error.HTTPError):
                net.get_json_retry("u", attempts=4)
        self.assertEqual(calls["n"], 4)

    def test_a_network_error_is_also_retried(self):
        calls, fake = self._calls(TimeoutError("slow"), [])
        with mock.patch.object(net, "get_json", fake):
            self.assertEqual(net.get_json_retry("u"), [])
        self.assertEqual(calls["n"], 2)

    def test_an_unparseable_body_is_retried_then_raised(self):
        calls, fake = self._calls(json.JSONDecodeError("bad", "", 0))
        with mock.patch.object(net, "get_json", fake):
            with self.assertRaises(json.JSONDecodeError):
                net.get_json_retry("u", attempts=2)
        self.assertEqual(calls["n"], 2)

    def test_the_caller_headers_and_timeout_reach_every_attempt(self):
        seen = []

        def fake(url, *, timeout, headers):
            seen.append((timeout, headers))
            if len(seen) < 2:
                raise self._err(502)
            return {}

        with mock.patch.object(net, "get_json", fake):
            net.get_json_retry("u", timeout=7, headers={"User-Agent": "x"})
        self.assertEqual(seen, [(7, {"User-Agent": "x"})] * 2)


if __name__ == "__main__":
    unittest.main()
