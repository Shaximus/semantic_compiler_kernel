"""Licence check for the MCP server, against a local stand-in for the licence endpoint.

No test contacts the real endpoint, and none uses a real licence key.
"""

from __future__ import annotations

import json
import os
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from unittest import mock

from semantic_compiler import license_check as lc

KEY = "AAAAA-BBBBB-CCCCC-DDDDD"
T0 = 1_800_000_000.0
DAY = 86400.0


class _Endpoint:
    """Local HTTP server that records requests and replies with a scripted (status, body)."""

    def __init__(self) -> None:
        self.reply: tuple[int, object] = (200, {"valid": True, "type": "lifetime"})
        self.requests: list[dict] = []
        outer = self

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self) -> None:  # noqa: N802
                outer.requests.append({"path": self.path, "headers": dict(self.headers)})
                status, body = outer.reply
                payload = body if isinstance(body, bytes) else json.dumps(body).encode()
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)

            def log_message(self, *args: object) -> None:
                pass

        self.server = HTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.server.server_address[1]}/verify-license"
        self.thread = threading.Thread(target=lambda: self.server.serve_forever(poll_interval=0.01), daemon=True)
        self.thread.start()

    def close(self) -> None:
        self.server.shutdown()
        self.server.server_close()


class LicenseCheckTests(unittest.TestCase):
    def setUp(self) -> None:
        self.endpoint = _Endpoint()
        self.addCleanup(self.endpoint.close)
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        env = {
            lc.REQUIRE_ENV: "1",
            lc.KEY_ENV: KEY,
            lc.URL_ENV: self.endpoint.url,
            lc.STATE_DIR_ENV: self.tmp.name,
        }
        patcher = mock.patch.dict(os.environ, env)
        patcher.start()
        self.addCleanup(patcher.stop)

    def state(self) -> dict:
        return json.loads((Path(self.tmp.name) / "license_state.json").read_text())

    def go_offline(self) -> None:
        self.endpoint.reply = (503, {"error": "down"})

    def test_disabled_by_default_makes_no_request_and_reads_no_key(self) -> None:
        with mock.patch.dict(os.environ, {lc.REQUIRE_ENV: "", lc.KEY_ENV: ""}):
            status = lc.check_license(T0)
        self.assertEqual(status.state, "disabled")
        self.assertTrue(status.allowed)
        self.assertEqual(self.endpoint.requests, [])

    def test_missing_key_is_denied_without_request(self) -> None:
        with mock.patch.dict(os.environ, {lc.KEY_ENV: ""}):
            status = lc.check_license(T0)
        self.assertEqual(status.state, "missing")
        self.assertFalse(status.allowed)
        self.assertEqual(self.endpoint.requests, [])

    def test_valid_key_sends_key_and_device_id_and_caches(self) -> None:
        status = lc.check_license(T0)
        self.assertEqual((status.state, status.detail), ("valid", "lifetime"))
        sent = self.endpoint.requests[0]["headers"]
        self.assertEqual(sent["X-License-Key"], KEY)
        self.assertRegex(sent["X-Extension-Id"], r"^sc-mcp-[0-9a-f]{16}$")
        again = lc.check_license(T0 + 3600)
        self.assertEqual((again.state, again.detail), ("valid", "cached"))
        self.assertEqual(len(self.endpoint.requests), 1)

    def test_rechecks_after_interval_with_same_device_id(self) -> None:
        lc.check_license(T0)
        lc.check_license(T0 + DAY + 1)
        self.assertEqual(len(self.endpoint.requests), 2)
        ids = {r["headers"]["X-Extension-Id"] for r in self.endpoint.requests}
        self.assertEqual(len(ids), 1)

    def test_key_is_never_written_to_disk(self) -> None:
        lc.check_license(T0)
        for path in Path(self.tmp.name).iterdir():
            self.assertNotIn(KEY, path.read_text())
        self.assertEqual(oct(os.stat(Path(self.tmp.name) / "license_state.json").st_mode & 0o777), "0o600")

    def test_definitive_rejections_deny_and_clear_cache(self) -> None:
        for status_code, message in ((401, "Invalid license key"), (402, "License expired"), (403, "Device limit reached")):
            with self.subTest(status=status_code):
                self.endpoint.reply = (200, {"valid": True, "type": "lifetime"})
                lc.check_license(T0)
                self.endpoint.reply = (status_code, {"valid": False, "error": message})
                status = lc.check_license(T0 + DAY + 1)
                self.assertEqual(status.state, "invalid")
                self.assertEqual(status.detail, message)
                self.assertFalse(status.allowed)
                self.assertNotIn("validated_at", self.state())

    def test_offline_after_good_check_gets_grace_then_denied(self) -> None:
        lc.check_license(T0)
        self.go_offline()
        grace = lc.check_license(T0 + 2 * DAY)
        self.assertEqual(grace.state, "grace")
        self.assertTrue(grace.allowed)
        late = lc.check_license(T0 + 8 * DAY)
        self.assertEqual(late.state, "unavailable")
        self.assertFalse(late.allowed)

    def test_grace_days_is_configurable(self) -> None:
        lc.check_license(T0)
        self.go_offline()
        with mock.patch.dict(os.environ, {lc.GRACE_ENV: "1"}):
            self.assertEqual(lc.check_license(T0 + 2 * DAY).state, "unavailable")

    def test_rate_limit_and_server_errors_are_not_rejections(self) -> None:
        lc.check_license(T0)
        for code in (429, 500, 502):
            with self.subTest(status=code):
                self.endpoint.reply = (code, {"error": "x"})
                self.assertEqual(lc.check_license(T0 + DAY + 1 + code).state, "grace")

    def test_unparseable_success_body_is_not_a_pass(self) -> None:
        self.endpoint.reply = (200, b"<html>captive portal</html>")
        self.assertEqual(lc.check_license(T0).state, "unavailable")

    def test_200_without_valid_true_is_not_a_pass(self) -> None:
        self.endpoint.reply = (200, {"valid": False})
        self.assertFalse(lc.check_license(T0).allowed)

    def test_offline_with_no_prior_check_is_denied(self) -> None:
        self.go_offline()
        status = lc.check_license(T0)
        self.assertEqual(status.state, "unavailable")

    def test_connection_refused_is_transient(self) -> None:
        lc.check_license(T0)
        self.endpoint.close()
        self.assertEqual(lc.check_license(T0 + DAY + 1).state, "grace")

    def test_failed_check_is_not_retried_every_call(self) -> None:
        lc.check_license(T0)
        self.go_offline()
        lc.check_license(T0 + DAY + 1)
        lc.check_license(T0 + DAY + 60)
        self.assertEqual(len(self.endpoint.requests), 2)
        lc.check_license(T0 + DAY + 400)
        self.assertEqual(len(self.endpoint.requests), 3)

    def test_expired_subscription_gets_no_offline_grace(self) -> None:
        self.endpoint.reply = (200, {"valid": True, "type": "monthly", "expiresAt": (T0 + DAY) * 1000})
        lc.check_license(T0)
        self.go_offline()
        self.assertEqual(lc.check_license(T0 + DAY + 100).state, "unavailable")

    def test_changing_the_key_discards_the_cache(self) -> None:
        lc.check_license(T0)
        self.go_offline()
        with mock.patch.dict(os.environ, {lc.KEY_ENV: "EEEEE-FFFFF-GGGGG-HHHHH"}):
            self.assertEqual(lc.check_license(T0 + DAY + 1).state, "unavailable")

    def test_rejected_other_key_does_not_erase_the_good_cache(self) -> None:
        lc.check_license(T0)
        self.endpoint.reply = (401, {"valid": False, "error": "Invalid license key"})
        with mock.patch.dict(os.environ, {lc.KEY_ENV: "EEEEE-FFFFF-GGGGG-HHHHH"}):
            self.assertEqual(lc.check_license(T0 + 10).state, "invalid")
        self.go_offline()
        self.assertEqual(lc.check_license(T0 + 20).state, "valid")

    def test_endpoint_must_be_https_unless_loopback(self) -> None:
        with mock.patch.dict(os.environ, {lc.URL_ENV: "http://example.com/verify-license"}):
            status = lc.check_license(T0)
        self.assertEqual(status.state, "unavailable")
        self.assertEqual(self.endpoint.requests, [])

    def test_default_endpoint_is_the_existing_licence_worker(self) -> None:
        self.assertEqual(lc.DEFAULT_URL, "https://license.reflexionsoftware.com/verify-license")

    def test_unwritable_state_dir_does_not_crash(self) -> None:
        with mock.patch.dict(os.environ, {lc.STATE_DIR_ENV: "/proc/nonexistent/x"}):
            self.assertEqual(lc.check_license(T0).state, "valid")


class ServerIntegrationTests(unittest.TestCase):
    def test_compile_summary_unchanged_when_disabled(self) -> None:
        from semantic_compiler.mcp_server import compile_summary, server_info

        with mock.patch.dict(os.environ, {lc.REQUIRE_ENV: "", lc.KEY_ENV: ""}):
            self.assertEqual(compile_summary("The meeting moved to Thursday.")["schema"], "summary_v1")
            self.assertEqual(server_info()["license"]["state"], "disabled")

    def test_compile_summary_denied_when_enforced_without_key(self) -> None:
        from semantic_compiler.mcp_server import compile_summary, server_info

        with mock.patch.dict(os.environ, {lc.REQUIRE_ENV: "1", lc.KEY_ENV: ""}):
            with self.assertRaises(lc.LicenseDenied):
                compile_summary("The meeting moved to Thursday.")
            info = server_info()
        self.assertEqual(info["license"], {"state": "missing", "allowed": False, "detail": f"set {lc.KEY_ENV}"})

    def test_server_info_never_contains_the_key(self) -> None:
        from semantic_compiler.mcp_server import server_info

        endpoint = _Endpoint()
        self.addCleanup(endpoint.close)
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, {
            lc.REQUIRE_ENV: "1", lc.KEY_ENV: KEY, lc.URL_ENV: endpoint.url, lc.STATE_DIR_ENV: tmp,
        }):
            info = server_info()
        self.assertEqual(info["license"]["state"], "valid")
        self.assertNotIn(KEY, json.dumps(info))


try:
    import mcp  # noqa: F401

    HAVE_MCP = True
except ImportError:  # pragma: no cover
    HAVE_MCP = False


@unittest.skipUnless(HAVE_MCP, "mcp package not installed")
class ProtocolTests(unittest.TestCase):
    def test_denied_call_is_a_tool_error_and_server_info_still_answers(self) -> None:
        import asyncio

        from mcp import Client
        from semantic_compiler.mcp_server import build_server

        async def run():
            async with Client(build_server()) as client:
                denied = await client.call_tool("compile_summary", {"text": "The meeting moved to Thursday."})
                info = await client.call_tool("server_info", {})
                return denied, info

        with mock.patch.dict(os.environ, {lc.REQUIRE_ENV: "1", lc.KEY_ENV: ""}):
            denied, info = asyncio.run(run())
        self.assertTrue(denied.is_error)
        self.assertIn("licence check failed: missing", denied.content[0].text)
        self.assertFalse(info.is_error)
        self.assertEqual(info.structured_content["license"]["state"], "missing")


if __name__ == "__main__":
    unittest.main()
