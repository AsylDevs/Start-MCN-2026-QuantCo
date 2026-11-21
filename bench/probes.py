"""Failure-mode probes against the real c2f.py (no network)."""
import sys, json, importlib.util, math
from pathlib import Path
REPO=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent.parent
spec=importlib.util.spec_from_file_location("c2f", REPO/"c2f.py"); c=importlib.util.module_from_spec(spec); spec.loader.exec_module(c)
def it(i,med,p10=None,p90=None,**k): return {"index":i,"covered":True,"related":True,"p_ok":0.95,"median":med,"p10":p10 if p10 is not None else med*.8,"p90":p90 if p90 is not None else med*1.3,**k}
def tryit(name,f):
    try: print(f"[{name}] ->", f())
    except Exception as e: print(f"[{name}] RAISES {type(e).__name__}: {e}")
# 1 NaN median from json (python json accepts NaN)
nan=json.loads('{"items":[{"index":1,"covered":true,"related":true,"p_ok":1,"p10":NaN,"median":NaN,"p90":NaN}]}')["items"]
tryit("NaN median -> price_items", lambda: c.price_items(nan))
tryit("NaN -> json.dumps(clean(subs)) (what PUT sends)", lambda: json.dumps(c.clean(c.price_items(nan))))
# 2 null median in ONE sample poisons aggregate of 3
good=[it(1,100)]; bad=[{"index":1,"covered":True,"related":True,"p_ok":1,"median":None,"p10":None,"p90":None}]
tryit("aggregate with one null-median sample", lambda: c.aggregate([good,good,bad]))
tryit("aggregate with string '1,200'", lambda: c.aggregate([good,[{"index":1,"median":"1,200","p10":"x","p90":"y"}]]))
# 3 index mismatch: one sample 0-based
tryit("0-based sample merged", lambda: [(x['index'],round(x['median'])) for x in c.aggregate([[it(1,100),it(2,50)],[it(1,100),it(2,50)],[it(0,100),it(1,50)]])])
# 4 missing line in a sample
tryit("sample omits line 2", lambda: [(x['index'],x['median']) for x in c.aggregate([[it(1,100),it(2,50)],[it(1,100)],[it(1,100)]])])
# 5 p10>p90 / zero p10 / negative
tryit("p10>p90", lambda: c.price_items([it(1,100,200,50)]))
tryit("negative median", lambda: c.price_items([it(1,-5)]))
tryit("huge median 1e9", lambda: c.price_items([it(1,1e9)]))
# 6 samples where a sample says not covered but median>0 (p10 filter) and p90 median includes zeros
agg=c.aggregate([[it(1,200,150,260)],[it(1,200,150,260)],[{"index":1,"covered":False,"related":True,"p_ok":0.0,"median":0,"p10":0,"p90":0}]])
print("[p90 median incl. zero-sample]", agg[0]["p10"],agg[0]["median"],agg[0]["p90"])
# 7 phase-1 with 1 sample: same index handling
print("[levels] a/b for med 100 sigma floor:", [ (c.price_items([it(1,100,p10,p90)])[0]['charge_price'], c.price_items([it(1,100,p10,p90)])[0]['acceptance_limit']) for p10,p90 in ((95,105),(80,130),(50,200))])
# 8 daemon 'done' regex
log="## Game 7 - 2026-11-21 13:00 UTC\n- status: **FAILED**\n## Game 8 (dry run) - x\n## Game 9 - t\n- status: **PHASE-1 fast submit**\n## Game 10 - t\n- status: **submitted 3 lines**\n"
print("[daemon restart done-set from log]", sorted(c.played_games(log)), "<- only the truly submitted game (9: phase-1 only, 7: failed) must retry")
