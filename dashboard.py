#!/usr/bin/env python3
"""Basic dashboard: python3 dashboard.py  ->  http://localhost:8765  (stdlib only, reads .env, GAME_LOG.md, daemon.log)"""
import json, os, re, subprocess, time, datetime as dt, urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

ROOT = Path(__file__).parent
BASE = os.environ.get("C2F_BASE_URL", "https://c2f.public.quantco.cloud").rstrip("/")

def key():
    if os.environ.get("TEAM_API_KEY"): return os.environ["TEAM_API_KEY"]
    for l in (ROOT / ".env").read_text().splitlines():
        m = re.match(r"\s*(?:export\s+)?TEAM_API_KEY\s*=\s*(.*)", l)
        if m: return m.group(1).strip().strip("'\"")

_games = {"t": 0, "v": []}
def games():
    if time.time() - _games["t"] > 30:
        try:
            r = urllib.request.Request(f"{BASE}/api/games/list", headers={"X-API-Key": key()})
            _games["v"] = json.load(urllib.request.urlopen(r, timeout=10)); _games["t"] = time.time()
        except Exception: pass
    return _games["v"]

def log_entries():
    txt = (ROOT / "GAME_LOG.md").read_text() if (ROOT / "GAME_LOG.md").exists() else ""
    out = []
    for blk in re.split(r"^## ", txt, flags=re.M)[1:]:
        h = blk.splitlines()[0]
        m = re.match(r"Game (\d+)( \(dry run\))? - (.*)", h)
        if not m: continue
        st = re.search(r"status: \*\*(.*?)\*\*", blk); sa = re.search(r"sum a = ([\d.]+), sum b = ([\d.]+)", blk)
        out.append({"id": int(m[1]), "dry": bool(m[2]), "time": m[3], "status": st[1] if st else "?",
                    "a": float(sa[1]) if sa else None, "b": float(sa[2]) if sa else None,
                    "failed": "FAIL" in (st[1] if st else "")})
    return out

def status():
    now = dt.datetime.now(dt.timezone.utc)
    gs = games(); upcoming = None; current = None
    for g in gs:
        s = dt.datetime.fromisoformat(g["start_time"].replace("Z", "+00:00"))
        if g["id"] and s > now and not upcoming: upcoming = {"id": g["id"], "in": (s - now).total_seconds()}
        if g["id"] and s <= now: current = g["id"]
    pid = subprocess.run(["pgrep", "-f", "c2f.py run"], capture_output=True, text=True).stdout.split()
    lp = ROOT / "daemon.log"
    log = lp.read_text().splitlines()[-25:] if lp.exists() else []
    return {"daemon": bool(pid), "pids": pid, "next": upcoming, "last_started": current,
            "log_age": time.time() - lp.stat().st_mtime if lp.exists() else None,
            "entries": log_entries()[::-1], "tail": log, "n_games": len(gs)}

HTML = """<!doctype html><meta charset=utf-8><title>C2F Dashboard</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
<style>body{font:14px system-ui;margin:0;padding:16px;background:#0f1115;color:#e6e6e6;max-width:1000px;margin:auto}
.row{display:flex;gap:12px;flex-wrap:wrap}.card{background:#1a1d24;border-radius:8px;padding:14px;flex:1;min-width:200px;margin-bottom:12px}
h3{margin:0 0 6px;font-size:12px;color:#8b93a1;text-transform:uppercase}.big{font-size:28px;font-weight:600}
.ok{color:#4ade80}.bad{color:#f87171}table{width:100%;border-collapse:collapse}td,th{padding:5px 8px;text-align:left;border-bottom:1px solid #2a2e37}
pre{font-size:11px;overflow:auto;max-height:220px;margin:0;color:#aab}</style>
<div class=row><div class=card><h3>Daemon</h3><div class=big id=d></div><div id=ds></div></div>
<div class=card><h3>Last daemon activity</h3><div class=big id=la></div><div id=las>daemon.log last written</div></div>
<div class=card><h3>Next game</h3><div class=big id=n></div><div id=ns></div></div>
<div class=card><h3>Games logged</h3><div class=big id=c></div><div id=cs></div></div></div>
<div class=card><h3>Sum a / sum b per game</h3><canvas id=ch height=90></canvas></div>
<div class=card><h3>Recent games</h3><table id=t></table></div>
<div class=card><h3>daemon.log (tail)</h3><pre id=l></pre></div>
<script>
let chart,nextT=null;const f=s=>{s=Math.max(0,Math.round(s));return Math.floor(s/60)+'m '+String(s%60).padStart(2,'0')+'s'};
async function load(){const s=await (await fetch('/api/status')).json();
d.innerHTML=s.daemon?'<span class=ok>● RUNNING</span>':'<span class=bad>● STOPPED</span>';
ds.textContent=s.daemon?'pid '+s.pids.join(','):'start: .venv/bin/python c2f.py run';
la.innerHTML=s.log_age==null?'n/a':f(s.log_age)+' ago';nextT=s.next?Date.now()/1000+s.next.in:null;ns.textContent=s.next?'game '+s.next.id:'';
const real=s.entries.filter(e=>!e.dry);c.textContent=real.length;
cs.textContent=s.entries.filter(e=>e.failed).length+' failed · latest started: game '+s.last_started;
t.innerHTML='<tr><th>game<th>time<th>status<th>sum a<th>sum b</tr>'+s.entries.slice(0,12).map(e=>`<tr><td>${e.id}${e.dry?' (dry)':''}<td>${e.time}<td class=${e.failed?'bad':''}>${e.status}<td>${e.a??''}<td>${e.b??''}</tr>`).join('');
l.textContent=s.tail.join('\\n');
const r=real.filter(e=>e.a!=null).reverse();const data={labels:r.map((e,i)=>'g'+e.id+'#'+(i+1)),datasets:[{label:'sum a',data:r.map(e=>e.a),borderColor:'#60a5fa'},{label:'sum b',data:r.map(e=>e.b),borderColor:'#f59e0b'}]};
if(chart){chart.data=data;chart.update()}else chart=new Chart(ch,{type:'line',data,options:{scales:{x:{ticks:{color:'#8b93a1'}},y:{ticks:{color:'#8b93a1'}}}}})}
setInterval(()=>{if(nextT)n.textContent=f(nextT-Date.now()/1000)},500);load();setInterval(load,10000);
</script>"""

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/api/status": body, ct = json.dumps(status()).encode(), "application/json"
        else: body, ct = HTML.encode(), "text/html"
        self.send_response(200); self.send_header("Content-Type", ct); self.end_headers(); self.wfile.write(body)
    def log_message(self, *a): pass

if __name__ == "__main__":
    print("dashboard on http://localhost:8765"); HTTPServer(("127.0.0.1", 8765), H).serve_forever()
