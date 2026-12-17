"""Tatvora: the only AI model called is param2-embedding (see embed)."""
import json, math, os, ssl, time, hashlib, urllib.request, urllib.error
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
os.chdir(os.path.dirname(os.path.abspath(__file__)))
if os.path.exists(".env"):
    for line in open(".env"):
        if "=" in line: k, v = line.strip().split("=", 1); os.environ.setdefault(k, v)
URL = "https://api-3cf4b59f.bharatgen.com/v1/embeddings"
CTX = ssl.create_default_context()
if os.path.exists("/etc/ssl/cert.pem"): CTX.load_verify_locations("/etc/ssl/cert.pem")
try: CACHE = json.load(open(".cache.json"))
except Exception: CACHE = {}

def fetch(texts):
    body = {"model": "param2-embedding", "input": texts if len(texts) > 1 else texts[0]}
    req = urllib.request.Request(URL, json.dumps(body).encode(),
        {"Authorization": "Bearer " + os.environ["PARAM_API_KEY"], "Content-Type": "application/json", "User-Agent": "tatvora/1.0"})
    for attempt in range(3):
        try:
            data = json.load(urllib.request.urlopen(req, timeout=45, context=CTX))["data"]
            return [d["embedding"] for d in sorted(data, key=lambda d: d.get("index", 0))]
        except urllib.error.HTTPError as e:
            if e.code not in (408, 429, 500, 502, 503, 504):
                raise RuntimeError(f"Param API {e.code}: {e.read()[:200].decode(errors='ignore')}")
            why = f"HTTP {e.code}"
        except OSError as e:  # timeouts and dropped connections
            why = str(e)
        print(f"  Param API slow or busy ({why}), attempt {attempt+1}/3 failed", flush=True)
        time.sleep(2 ** attempt)
    if len(texts) > 1:  # a smaller request may get through
        return [fetch([t])[0] for t in texts]
    raise RuntimeError("Param API is not responding. Try again; finished work is saved.")

def embed(texts):
    keys = [hashlib.sha256(t.encode()).hexdigest() for t in texts]
    todo = [(k, t) for k, t in zip(keys, texts) if k not in CACHE]
    for i in range(0, len(todo), 4):
        batch = todo[i:i+4]
        for (k, _), v in zip(batch, fetch([t for _, t in batch])):
            n = math.sqrt(sum(x*x for x in v)) or 1
            CACHE[k] = [x/n for x in v]
        if len(CACHE) < 2000:  # save after every batch so a rerun resumes
            json.dump(dict(CACHE), open(".cache.tmp", "w")); os.replace(".cache.tmp", ".cache.json")
        if len(todo) > 1: print(f"  embedded {i+len(batch)}/{len(todo)}", flush=True)
    return [CACHE[k] for k in keys]

SCHEMES = json.load(open("schemes.json", encoding="utf-8"))
OFF = ["What is the cricket score today?", "मुझे बिरयानी बनाने की विधि बताओ", "Recommend a good movie", "नमस्ते, आप कैसे हैं?"]
INDEX = None

def build():
    global INDEX
    rows = [(i, t) for i, s in enumerate(SCHEMES) for t in [f"{s[0]}. {s[2]}", f"{s[1]}। {s[3]}", *s[4]]]
    vecs = embed([t for _, t in rows])
    idx = [(i, t, v) for (i, t), v in zip(rows, vecs)]
    # Calibration: the best score any off-topic sentence reaches is the floor for confidence.
    floor = max(sum(a*b for a, b in zip(q, v)) for q in embed(OFF) for *_, v in idx)
    INDEX = idx, floor

def search(q):
    if INDEX is None: build()
    idx, floor = INDEX
    start = time.time(); qv = embed([q])[0]; best = {}
    for i, text, v in idx:
        score = sum(a*b for a, b in zip(qv, v))
        if score > best.get(i, (-2,))[0]: best[i] = (score, text)
    top = sorted(best.items(), key=lambda x: -x[1][0])[:3]
    return {"confident": top[0][1][0] > floor, "ms": int((time.time()-start)*1000), "results": [
        dict(zip(("name", "hi", "en_desc", "hi_desc"), SCHEMES[i][:4]), url=SCHEMES[i][5], score=round(s, 3), match=t) for i, (s, t) in top]}

class H(BaseHTTPRequestHandler):
    def send(self, code, body, kind="application/json"):
        self.send_response(code); self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        if self.path == "/": self.send(200, open("index.html", "rb").read(), "text/html")
        else: self.send(404, b"{}")
    def do_POST(self):
        try:
            q = json.loads(self.rfile.read(min(int(self.headers["Content-Length"]), 4000)))["q"].strip()[:600]
            if not q: raise ValueError("Type your need first.")
            self.send(200, json.dumps(search(q)).encode())
        except Exception as e:
            self.send(500, json.dumps({"error": str(e)}).encode())

if __name__ == "__main__":
    print("Indexing schemes with Param 2 Embedding...")
    build()
    port = int(os.environ.get("PORT", 8000))
    print(f"Tatvora is ready: http://localhost:{port}")
    ThreadingHTTPServer((os.environ.get("HOST", "0.0.0.0"), port), H).serve_forever()