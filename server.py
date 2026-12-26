# -*- coding: utf-8 -*-
"""
CareCall Buddy HTTP + Twilio Webhook & Live Caregiver Dashboard Server
Run locally: python server.py  (serves TwiML + REST simulation API + Caregiver UI on port 8080)
"""
import json
import os
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from carecall_engine import CareCallRelayEngine

ENGINE = CareCallRelayEngine()
# Seed one realistic completed check-in for immediate dashboard preview
ENGINE.handle_relay_frame({"type": "setup", "callSid": "CA_SEED_901", "customParameters": {"elderName": "Mr. Kim (Age 79)"}})
ENGINE.handle_relay_frame({"type": "prompt", "callSid": "CA_SEED_901", "voicePrompt": "Yes, I already took my morning pill after breakfast."})


class CareCallHandler(BaseHTTPRequestHandler):
    def _send(self, code: int, body: str, ctype: str = "application/json; charset=utf-8"):
        data = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/":
            html_p = os.path.join(os.path.dirname(__file__), "static", "dashboard.html")
            with open(html_p, "r", encoding="utf-8") as f:
                return self._send(200, f.read(), "text/html; charset=utf-8")
        if parsed.path == "/api/calls":
            return self._send(200, json.dumps({"calls": ENGINE.summary_snapshot()}, ensure_ascii=False))
        if parsed.path == "/twiml/outbound-checkin":
            q = parse_qs(parsed.query)
            elder = q.get("elder", ["Mrs. Park"])[0]
            host = self.headers.get("Host", "localhost:8080")
            twiml = ENGINE.build_twiml(f"wss://{host}/ws/relay", elder_name=elder)
            return self._send(200, twiml, "application/xml; charset=utf-8")
        self._send(404, json.dumps({"error": "not_found"}))

    def do_POST(self):
        parsed = urlparse(self.path)
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length).decode("utf-8") if length else "{}"
        if parsed.path == "/twiml/outbound-checkin":
            host = self.headers.get("Host", "localhost:8080")
            return self._send(200, ENGINE.build_twiml(f"wss://{host}/ws/relay"), "application/xml; charset=utf-8")
        if parsed.path == "/api/simulate-frame":
            frame = json.loads(raw or "{}")
            resp = ENGINE.handle_relay_frame(frame)
            return self._send(200, json.dumps({"relayResponse": resp, "calls": ENGINE.summary_snapshot()}, ensure_ascii=False))
        self._send(404, json.dumps({"error": "not_found"}))


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8080"))
    print(f"CareCall Buddy server listening on http://127.0.0.1:{port}")
    HTTPServer(("0.0.0.0", port), CareCallHandler).serve_forever()
