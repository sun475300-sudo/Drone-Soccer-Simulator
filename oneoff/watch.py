"""Proxy between the game and the guidance program that writes down the match and prints a summary."""
import json, math, sys, threading, time, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
listen, target, seconds, log = int(sys.argv[1]), sys.argv[2], float(sys.argv[3]), sys.argv[4]
opener, rows = urllib.request.build_opener(urllib.request.ProxyHandler({})), []
class Proxy(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(self, *a): pass
    def answer(self, body=None):
        try:
            data, code = opener.open(urllib.request.Request(target+self.path, data=body, headers={"Content-Type": "application/json"}), timeout=3).read(), 200
        except Exception as e:
            data, code = json.dumps({"error": str(e)}).encode(), 503
        self.send_response(code); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(data))); self.end_headers(); self.wfile.write(data)
        if body and code == 200:
            q, a = json.loads(body), json.loads(data)
            rows.append(dict(mode=q["mode"], s=a.get("soccer"), st=[t["stage"] for t in a["targets"]], p=[d["position_m"] for d in q["drones"]], h=[d["home_m"] for d in q["drones"]], ms=a["processing_ms"]))
    def do_GET(self): self.answer()
    def do_POST(self): self.answer(self.rfile.read(int(self.headers["Content-Length"])))
server = ThreadingHTTPServer(("127.0.0.1", listen), Proxy); server.daemon_threads = True
threading.Thread(target=server.serve_forever, daemon=True).start()
time.sleep(seconds)
with open(log, "w") as f:
    for r in rows: f.write(json.dumps(r)+"\n")
S = [r for r in rows if r["s"]]
if not S: raise SystemExit(f"no soccer answers, {len(rows)} requests")
last = S[-1]; ms = sorted(r["ms"] for r in S)
off = max(math.hypot(p[0]-h[0], p[1]-h[1]) for p, h in zip(last["p"], last["h"])); high = max(p[2] for p in last["p"])
print("requests", len(rows), "set time", last["s"]["time_s"], "score", last["s"]["score"], "penalties", last["s"]["penalties"], "over", last["s"]["over"])
print("after the set: furthest from own pad %.2f m, highest %.2f m, answer median %.1f ms, slowest %.1f ms" % (off, high, ms[len(ms)//2], ms[-1]))
if not last["s"]["over"] or off > 0.35 or high > 0.45 or sum(last["s"]["score"]) < 1: raise SystemExit("the set did not end as expected")
