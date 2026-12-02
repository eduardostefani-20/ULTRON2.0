from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PORT = int(os.environ.get("PORT", "10000"))


def internal_url(hostport: str, fallback: str, path: str) -> str:
    value = hostport.strip() or fallback
    if "://" not in value:
        value = f"http://{value}"
    return value.rstrip("/") + path


def public_url(host: str, fallback: str, suffix: str = "") -> str:
    value = host.strip() or fallback
    if value and "://" not in value:
        value = f"https://{value}"
    return value.rstrip("/") + suffix


def probe_http(name: str, url: str) -> dict:
    try:
        request = urllib.request.Request(url, headers={"User-Agent": "ULTRON-cloud-health/1.0"})
        with urllib.request.urlopen(request, timeout=4) as response:
            return {"name": name, "status": "online", "detail": f"HTTP {response.status}"}
    except urllib.error.HTTPError as exc:
        if exc.code in (401, 403):
            return {"name": name, "status": "online", "detail": f"HTTP {exc.code} (protected)"}
        return {"name": name, "status": "starting", "detail": f"HTTP {exc.code}"}
    except Exception as exc:
        return {"name": name, "status": "offline", "detail": str(exc)[:120]}


def status_payload() -> dict:
    a0_hostport = os.environ.get("AGENT_ZERO_HOSTPORT", "ultron-agent-zero:80")
    oh_hostport = os.environ.get("OPENHANDS_HOSTPORT", "ultron-agent-canvas:8000")
    a0_health = internal_url(a0_hostport, "ultron-agent-zero:80", "/api/health")
    oh_health = internal_url(oh_hostport, "ultron-agent-canvas:8000", "/health")
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [
            pool.submit(probe_http, "Agent Zero", a0_health),
            pool.submit(probe_http, "OpenHands Agent Canvas", oh_health),
        ]
        components = [future.result(timeout=6) for future in futures]
    components.append({
        "name": "Open Interpreter",
        "status": "ready",
        "detail": "Binário compilado nos dois agentes; falta ativar MCP e ACP nas interfaces",
    })
    return {
        "components": components,
        "links": {
            "agent_zero": public_url(os.environ.get("AGENT_ZERO_PUBLIC_HOST", ""), "", "/"),
            "openhands": public_url(os.environ.get("OPENHANDS_PUBLIC_HOST", ""), "", "/canvas"),
        },
    }


class Handler(BaseHTTPRequestHandler):
    def send_json(self, payload: dict, status: int = 200) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        if self.path == "/api/health":
            self.send_json({"status": "ok", "service": "ultron-dashboard"})
            return
        if self.path == "/api/status":
            self.send_json(status_payload())
            return
        if self.path in ("/", "/index.html"):
            body = (ROOT / "static" / "index.html").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        self.send_error(404)

    def log_message(self, fmt: str, *args: object) -> None:
        print("[ultron-dashboard] " + (fmt % args))


if __name__ == "__main__":
    server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    print(f"ULTRON dashboard listening on 0.0.0.0:{PORT}")
    server.serve_forever()
