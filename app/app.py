import json
import os
import signal
import socket
import sys
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

START = time.time()
WARMUP_SECONDS = 2
VERSION = os.environ.get("APP_VERSION", "0.1.0")
STU_ID = os.environ.get("STU_ID", "unknown")
STU_VARIANT = os.environ.get("STU_VARIANT", "unknown")
ALERT_THRESHOLD_C = float(os.environ.get("ALERT_THRESHOLD_C", "28"))
PORT = int(os.environ.get("PORT", "8095"))
SHUTDOWN = False


def log(msg: str) -> None:
    print(msg, flush=True)


def evaluate_rules(temp: float | None, motion: bool, threshold: float) -> list[str]:
    alerts: list[str] = []
    if temp is not None and temp >= threshold:
        alerts.append("overheat")
    if motion:
        alerts.append("intrusion")
    return alerts


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args) -> None:
        return

    def _send(self, code: int, payload: dict) -> None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/health/live":
            self._send(200, {"status": "alive", "version": VERSION})
            return
        if parsed.path == "/health/ready":
            if time.time() - START >= WARMUP_SECONDS and not SHUTDOWN:
                self._send(200, {"status": "ready", "version": VERSION})
            else:
                self._send(503, {"status": "warming-up", "version": VERSION})
            return
        if parsed.path == "/":
            self._send(
                200,
                {
                    "service": "smartdom-rules",
                    "pod": socket.gethostname(),
                    "version": VERSION,
                    "variant": STU_VARIANT,
                    "feature": "severity-v2",
                },
            )
            return
        if parsed.path == "/rules/evaluate":
            query = parse_qs(parsed.query)
            temp_raw = query.get("temp", [None])[0]
            motion_raw = query.get("motion", ["false"])[0].lower()
            temp = float(temp_raw) if temp_raw not in (None, "") else None
            motion = motion_raw in ("1", "true", "yes")
            alerts = evaluate_rules(temp, motion, ALERT_THRESHOLD_C)
            self._send(
                200,
                {
                    "device": query.get("device", ["unknown"])[0],
                    "temp": temp,
                    "motion": motion,
                    "threshold": ALERT_THRESHOLD_C,
                    "alerts": alerts,
                    "decision": "alert" if alerts else "ok",
                },
            )
            return
        self._send(404, {"status": "not-found", "path": parsed.path})


class Server(HTTPServer):
    allow_reuse_address = True


def handle_signal(signum: int, _frame) -> None:
    global SHUTDOWN
    SHUTDOWN = True
    log(f"shutdown signal={signum} received, stopping gracefully")


def main() -> None:
    signal.signal(signal.SIGTERM, handle_signal)
    signal.signal(signal.SIGINT, handle_signal)
    log(f"startup STU_ID={STU_ID} STU_VARIANT={STU_VARIANT} version={VERSION} port={PORT}")
    log(f"config ALERT_THRESHOLD_C={ALERT_THRESHOLD_C}")
    server = Server(("0.0.0.0", PORT), Handler)
    server.timeout = 1.0
    try:
        while not SHUTDOWN:
            try:
                server.handle_request()
            except socket.timeout:
                pass
    finally:
        server.server_close()
        log("server stopped cleanly")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        log(f"fatal: {exc}")
        sys.exit(1)
