import time, json, math, threading, statistics, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from concurrent.futures import ThreadPoolExecutor

LATENSI = 0.2     # detik per permintaan (simulasi)
N = 64            # jumlah permintaan
PORT = 8099

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        time.sleep(LATENSI)
        body = json.dumps({"path": self.path, "nilai": len(self.path) * 7}).encode()
        self.send_response(200); self.send_header("Content-Length", str(len(body))); self.end_headers()
        self.wfile.write(body)
    def log_message(self, *a): pass

def ambil(i):
    with urllib.request.urlopen(f"http://127.0.0.1:{PORT}/data/{i}") as r:
        return json.loads(r.read())["nilai"]

def jalankan(W):
    t0 = time.perf_counter()
    if W == 1:
        hasil = [ambil(i) for i in range(N)]
    else:
        with ThreadPoolExecutor(W) as ex:
            hasil = list(ex.map(ambil, range(N)))
    return time.perf_counter() - t0, sum(hasil)

if __name__ == "__main__":
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    rows, T1, cek = [], None, None
    for W in (1, 2, 4, 8, 16, 32, 64):
        ts = []
        for _ in range(3):
            t, s = jalankan(W); ts.append(t)
        t = statistics.median(ts)
        if T1 is None: T1, cek = t, s
        rows.append(dict(W=W, t=round(t, 2), speedup=round(T1/t, 2), eff=round(T1/t/W*100, 1),
                         ideal=round(math.ceil(N/W)*LATENSI, 2), ok=(s == cek)))
        print(rows[-1], flush=True)
    json.dump(dict(rows=rows, N=N, lat=LATENSI), open("hasil3.json", "w"))
