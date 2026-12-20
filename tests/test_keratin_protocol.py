"""Headless protocol, error-handling, and tool-registration tests for Keratin."""

import json
import socket
import sys
import threading
import types
import unittest


def _ensure_optional_stubs():
    """Stub optional runtime deps only when running in a minimal stdlib environment."""
    for mod_name in ("mcp", "mcp.server", "mcp.server.fastmcp", "PIL", "PIL.Image", "requests"):
        if mod_name not in sys.modules:
            try:
                __import__(mod_name)
            except ImportError:
                sys.modules[mod_name] = types.ModuleType(mod_name)
                if mod_name == "mcp.server.fastmcp":
                    sys.modules[mod_name].FastMCP = object
                    sys.modules[mod_name].Context = object
                    sys.modules[mod_name].Image = object


_ensure_optional_stubs()

from rhino_mcp.rhino_tools import RhinoConnection, RhinoTools
from rhino_mcp.resources import rhino_script_categories as rsc


class _RecordingMCP:
    def __init__(self):
        self.tools = []

    def tool(self, *args, **kwargs):
        def decorator(fn):
            self.tools.append(kwargs.get("name") or fn.__name__)
            return fn
        return decorator


def _start_oneshot_tcp_server(reply_bytes: bytes):
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("127.0.0.1", 0))
    srv.listen(1)
    port = srv.getsockname()[1]
    received = []

    def worker():
        try:
            conn, _ = srv.accept()
            with conn:
                data = conn.recv(65536)
                received.append(data)
                if reply_bytes:
                    conn.sendall(reply_bytes)
        finally:
            srv.close()

    t = threading.Thread(target=worker, daemon=True)
    t.start()
    return port, received, t


class TestKeratinToolRegistration(unittest.TestCase):
    def test_exact_tool_registration_counts(self):
        mcp = _RecordingMCP()
        RhinoTools(mcp)
        dedicated = [t for t in mcp.tools if not t.startswith("rs_") and not t.startswith("rhinoscript_")]
        rs_ind = [t for t in mcp.tools if t.startswith("rs_")]
        categories = [t for t in mcp.tools if t.startswith("rhinoscript_")]
        self.assertEqual(len(mcp.tools), 195)
        self.assertEqual(len(dedicated), 43)
        self.assertEqual(len(rs_ind), 126)
        self.assertEqual(len(categories), 26)

    def test_rhinoscript_catalog_integrity(self):
        self.assertEqual(len(rsc.get_categories()), 26)
        self.assertEqual(len(rsc.get_all_functions()), 899)


class TestRhinoConnectionProtocol(unittest.TestCase):
    def test_valid_ndjson_roundtrip(self):
        payload = json.dumps({"status": "success", "result": {"objects": 3}}) + "\n"
        port, received, thread = _start_oneshot_tcp_server(payload.encode("utf-8"))
        conn = RhinoConnection(host="127.0.0.1", port=port)
        conn.timeout = 3.0
        try:
            resp = conn.send_command("get_scene_info", {"detail": True})
            self.assertEqual(resp["status"], "success")
            self.assertEqual(resp["result"]["objects"], 3)
        finally:
            conn.disconnect()
            thread.join(timeout=2.0)

        sent = json.loads(received[0].decode("utf-8").strip())
        self.assertEqual(sent["type"], "get_scene_info")
        self.assertEqual(sent["params"], {"detail": True})

    def test_malformed_json_response_raises_and_disconnects(self):
        port, _, thread = _start_oneshot_tcp_server(b"{not-valid-json\n")
        conn = RhinoConnection(host="127.0.0.1", port=port)
        conn.timeout = 3.0
        with self.assertRaises(Exception):
            conn.send_command("ping")
        self.assertIsNone(conn.socket)
        thread.join(timeout=2.0)

    def test_error_status_from_rhino_raises_message(self):
        payload = json.dumps({"status": "error", "message": "Invalid curve ID"}) + "\n"
        port, _, thread = _start_oneshot_tcp_server(payload.encode("utf-8"))
        conn = RhinoConnection(host="127.0.0.1", port=port)
        conn.timeout = 3.0
        with self.assertRaises(Exception) as ctx:
            conn.send_command("delete_object", {"id": "missing"})
        self.assertIn("Invalid curve ID", str(ctx.exception))
        thread.join(timeout=2.0)

    def test_abrupt_server_close_raises(self):
        port, _, thread = _start_oneshot_tcp_server(b"")
        conn = RhinoConnection(host="127.0.0.1", port=port)
        conn.timeout = 3.0
        with self.assertRaises(Exception) as ctx:
            conn.send_command("ping")
        self.assertIn("Connection closed", str(ctx.exception))
        thread.join(timeout=2.0)

    def test_connection_refused_raises_and_leaves_disconnected(self):
        # Grab an unused ephemeral port then immediately close it
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.bind(("127.0.0.1", 0))
        unused_port = s.getsockname()[1]
        s.close()

        conn = RhinoConnection(host="127.0.0.1", port=unused_port)
        conn.timeout = 2.0
        with self.assertRaises(OSError):
            conn.send_command("ping")
        self.assertIsNone(conn.socket)


if __name__ == "__main__":
    unittest.main()
