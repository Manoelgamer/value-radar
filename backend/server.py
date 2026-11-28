"""Servidor HTTP inicial do Value Radar (stdlib, sem dependências)."""
import json
import os
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import consensus
import diagnostics
import valuation

PORT = int(os.environ.get("PORT", "8766"))
VERSION = "0.1.0"


class Handler(BaseHTTPRequestHandler):
    server_version = "ValueRadar/" + VERSION

    def log_message(self, fmt, *args):
        print("[%s] %s" % (self.address_string(), fmt % args))

    def _json(self, payload, status=200):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        query = urllib.parse.parse_qs(parsed.query)
        if parsed.path == "/api/health":
            return self._json({"ok": True, "service": "value-radar", "version": VERSION})
        if parsed.path == "/api/valuation":
            get = lambda key, default=None: (query.get(key) or [default])[0]
            values = [
                {"method": "graham", "value": valuation.graham_number(get("lpa"), get("vpa"))},
                {"method": "ddm", "value": valuation.gordon(get("dividend"), get("r"), get("g"))},
            ]
            return self._json(valuation.fair_band(values))
        return self._json({"error": "endpoint não encontrado"}, 404)

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path not in ("/api/consensus", "/api/diagnostics"):
            return self._json({"error": "endpoint não encontrado"}, 404)
        try:
            length = int(self.headers.get("Content-Length", 0))
            payload = json.loads(self.rfile.read(length) or b"{}")
            if parsed.path == "/api/consensus":
                result = consensus.aggregate(
                    payload.get("targets") or [],
                    payload.get("price") or 0,
                )
                if not result:
                    return self._json({"error": "nenhum alvo válido"}, 400)
                return self._json(result)
            result = diagnostics.diagnose(
                payload.get("companyType", "empresa"),
                payload.get("current") or {},
                payload.get("previous") or {},
            )
            return self._json(result)
        except Exception as exc:  # noqa: BLE001
            return self._json({"error": str(exc)}, 400)


def main():
    server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    print("Value Radar backend em http://localhost:%d" % PORT)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nEncerrado.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
