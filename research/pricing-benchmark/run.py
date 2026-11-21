"""Reproduce the pricing experiment. Takes an archive of the pinned upstream repo.

Python dependencies: numpy, requests.
Uses only alpha transaction rows, writes snapshots only under --rows.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import urllib.request

import numpy as np

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--repo", required=True, type=Path)
parser.add_argument("--rows", required=True, type=Path)
parser.add_argument("--offline", action="store_true")
parser.add_argument("--output", type=Path, help="save the fitted rules and replay prices")
args = parser.parse_args()
sys.path.insert(0, str(args.repo.resolve()))
os.environ["C2F_NO_VM_LOGS"] = "1"
os.environ["C2F_CALIB"] = "0"
import backtest as bt
import backtest_ev as ev
import c2f

args.rows.mkdir(exist_ok=True, parents=True)
baseline_file = args.repo / "backtest/deployed.json"
game_ids = json.loads(baseline_file.read_text())["games"]
assert game_ids == list(range(2, 34))
snapshots = {}
for game_id in [1, *game_ids]:
    path = args.rows / f"rows{game_id}.json"
    if path.exists():
        game_rows = json.loads(path.read_text())
    elif args.offline:
        raise FileNotFoundError(path)
    else:
        game_rows = []
        page = 1
        while True:
            url = f"{bt.B}/transactions?game_id={game_id}&team=alpha&page_size=100&page={page}"
            with urllib.request.urlopen(url, timeout=20) as response:
                payload = json.load(response)
            game_rows.extend(payload["items"])
            if page >= payload["total_pages"]:
                break
            page += 1
        path.write_text(json.dumps(game_rows))
    assert game_rows and all("alpha" in (r["issuer"],r["reviewer"]) for r in game_rows)
    snapshots[game_id] = game_rows

def local_get(path):
    from urllib.parse import parse_qs, urlsplit
    parsed = urlsplit(path)
    q = parse_qs(parsed.query)
    if parsed.path != "/transactions" or q.get("team") != ["alpha"]:
        raise ValueError(path)
    return {"items": snapshots[int(q["game_id"][0])], "total_pages": 1}

bt.get = local_get
live = bt.live_submissions()
data = {g: ev.line_data(g, live) for g in [1, *game_ids]}
ev.fill_rates(data)
cache = json.loads((args.repo / "backtest/llm_cache.json").read_text())

baseline=json.loads(baseline_file.read_text())
games = baseline["games"]
records=[]
for g in games:
    sig=f"{c2f.PROMPT}|{c2f.CLASSIFY_PROMPT}|{c2f.PRICE_PROMPT}|{c2f.SPLIT}|{c2f.CLASS_MODEL}|{c2f.PRICE_MODEL}|{c2f.MODEL}|{c2f.REASONING_EFFORT}|{c2f.N_SAMPLES}|{c2f.SAMPLE_TEMP}|{g}{c2f.ENSEMBLE_SIG}"
    items={x["index"]:x for x in cache[hashlib.sha256(sig.encode()).hexdigest()]}
    for l,d in data[g].items():
        it=items.get(l,{})
        other=it.get("_base", it)
        ab=baseline["lines"][str(g)].get(str(l),[0,0])
        name=it.get("description") or "unclassified"
        typ=ev.line_type(name)
        records.append((g,l,d,ab,it,other,typ))
game=np.array([r[0] for r in records]);dev=game<=23; hold=~dev
a0,b0=np.array([r[3] for r in records]).T
live_a=np.array([live[g][l][0] for g,l,*_ in records]);live_b=np.array([live[g][l][1] for g,l,*_ in records])
lo=np.array([r[2]["lo"] for r in records]);hi=np.array([r[2]["hi"] for r in records])
fair_acc=np.array([r[2]["fair_acc"] for r in records]);over_acc=np.array([r[2]["over_acc"] for r in records])
unknown=np.array([r[2]["unk"] for r in records])
bills=np.array([r[2]["known"]+[0]*(11-len(r[2]["known"])) for r in records])
typ = np.array([r[-1] for r in records])
item_med,base_med=np.array([[r[4].get("median",0),r[5].get("median",0)] for r in records]).T
pos=(a0>0)&(b0>0)
disagree=np.log(np.maximum(base_med,1)/np.maximum(item_med,1))
legend=sorted(set(typ))
def fair_prob(x,L,H,zero_discounts=False):
    z=np.clip((np.log(H)-np.log(np.maximum(x,1e-100)))/(np.log(H)-np.log(L)),0,1)
    if zero_discounts: return z
    return np.where((lo>0)|(hi<np.inf),z,0)

def score(a,b,prior,decay=0.0):
    ru,rd,un=ev.PRIORS[prior]
    L=np.where(lo>0,lo,np.where(np.isfinite(hi),rd*hi,1)); H=np.where(np.isfinite(hi),hi,np.where(lo>0,ru*lo,2))
    fa=fair_prob(a,L,H)
    if decay:
        # Anchor observed counts at actual submitted price, with monotone acceptance.
        anchor_f=np.where(lo>0,live_a,L)
        anchor_o=np.where(np.isfinite(hi),live_a,H)
        scale=lambda ref: np.clip((np.maximum(ref,1)/np.maximum(a,1))**decay,.05,3)
        n_f=np.minimum(11,fair_acc*scale(anchor_f));n_o=np.minimum(11,over_acc*scale(anchor_o))
    else:n_f,n_o=fair_acc,over_acc
    # Under robustness scenarios account for 4t cap; actual cap may include a higher floor.
    if decay:
        # E[min(a,4t)|t<a], weighted by P(t<a), for log-uniform t.
        upper=np.minimum(H,np.maximum(L,a))
        cut=np.clip(a/4,L,upper)
        with np.errstate(divide="ignore",invalid="ignore"):
            overrev=(4*(cut-L)+a*np.log(upper/cut))/np.log(H/L)
        overrev=np.where((lo>0)|(hi<np.inf),overrev, a*(1-fa)*.5)
    else:overrev=a*(1-fa)
    income=a*fa*(16.5-.5*n_f)+overrev*n_o
    cost=np.sum(np.where(bills<=b[:,None], bills,1.5*bills*fair_prob(bills, L[:,None], H[:,None],True)*((lo>0)|(hi<np.inf))[:,None]),axis=1)
    x=live_b*un
    cost+=np.where(x<=b,unknown*x,0)
    return income-cost

def report(name,a,b):
    values=[]
    for p in ev.PRIORS:
        for k in [0,1,2]:
            bu=score(a0,b0,p,k); s=score(a,b,p,k)
            values.append((p,k,*((round(np.sum(s[m])),round(np.sum(bu[m])),round(np.sum(s[m])/np.sum(bu[m]),2)) for m in [dev,hold,dev|hold])))
    print(name,values)
    return values


scenarios=[(p,k) for p in ev.PRIORS for k in [0,1,2]]
baseline_scores=np.array([score(a0,b0,*s) for s in scenarios])
candidates={"baseline":(a0,b0)}
for m in np.r_[np.arange(.4,2.51,.025),0]:
    candidates[f"multiply {m:.3f}"]=(m*a0,m*b0)
for q in [.10,.20,.30,.40,.50,.60,.70,.80,.90]:
    for wt in [0,.25,.5,.75,1]:
        for m in [.7,.85,1,1.2,1.5,1.8]:
            def belief(it):
                it=c2f._bias(it)
                return c2f.t_quantile(it,q)
            x,y=np.array([[belief(r[4]),belief(r[5])] for r in records]).T
            xx=np.where(pos,m*np.maximum(x,1.0)**(1-wt)*np.maximum(y,1.0)**wt,0)
            candidates[f"q={q} baseweight={wt} m={m}"]=(xx,xx)
for wt in [0,.3,.6,1]:
    for q in [.15,.3,.45,.6,.75]:
        for q2 in [.15,.3,.45,.6,.75]:
            # Try using estimated price disagreement as a signal for uncertainty.
            vals=np.array([[c2f.t_quantile(c2f._bias(r[4]),q if disagree[i]<0 else q2), c2f.t_quantile(c2f._bias(r[5]),q if disagree[i]<0 else q2)] for i,r in enumerate(records)])
            x=np.where(pos,np.maximum(vals[:,0],1)**(1-wt)*np.maximum(vals[:,1],1)**wt,0)
            candidates[f"disagree {wt} {q} {q2}"]=(x,x)
sa=np.array([np.array([score(a,b0,*s) for s in scenarios])-baseline_scores for a,b in candidates.values()])
sb=np.array([np.array([score(a0,b,*s) for s in scenarios])-baseline_scores for a,b in candidates.values()])
names=list(candidates)
def search(mask, params):
    ka=np.zeros(len(game),int);kb=ka.copy()
    for typ1 in sorted(set(params)):
        tt=params==typ1; sel=tt&mask
        if (sel&pos).sum()<4: continue
        for j,mat in enumerate([sa,sb]):
            d=mat[:,:,sel].sum(axis=-1)
            quality=d.mean(axis=1)-.6*d.std(axis=1)
            i=np.argmax(quality)
            (ka if j==0 else kb)[tt]=i
    return ka,kb
def evaluate(ka,kb):
    values = list(candidates.values())
    a = np.array([values[k][0][i] for i,k in enumerate(ka)])
    b = np.array([values[k][1][i] for i,k in enumerate(kb)])
    return np.minimum(a, b), b

ka, kb = search(dev, typ)
a, b = evaluate(ka, kb)
rules = {
    str(line_type): {
        "charge": names[ka[typ == line_type][0]],
        "limit": names[kb[typ == line_type][0]],
    }
    for line_type in sorted(set(typ))
}
print("Fitted rules:", json.dumps(rules, sort_keys=True))
base_lines=baseline["lines"]
cand_lines={g:{} for g in games}
for i,(g,l,*_) in enumerate(records):cand_lines[g][l]=[float(a[i]),float(b[i])]
assert all(0 <= a <= b <= c2f.MAX_LINE_EUR for ls in cand_lines.values() for a,b in ls.values())
assert np.array_equal(a[a0 == 0], a0[a0 == 0])
if args.output:
    args.output.write_text(json.dumps({"rules": rules, "games": games, "lines": cand_lines}, indent=2))
for p in ev.PRIORS:
    base_total, bg=ev.evaluate(base_lines,{g:data[g] for g in games},p)
    new_total, ng=ev.evaluate(cand_lines,{g:data[g] for g in games},p)
    delt=np.array([ng[g]-bg[g] for g in games if g>=24])
    ho_base=sum(bg[g] for g in games if g>=24)
    ho_new=ho_base+delt.sum()
    top=sorted(((g,ng[g]-bg[g]) for g in games if g>=24),key=lambda x:-x[1])
    best=top[0][0]
    rng=np.random.default_rng(22)
    n=10;s=rng.integers(0,n,(10000,5));ix=((s[:,:,None]+np.arange(2))%n).reshape(10000,n)
    print('EXACT',p,'overall',round(base_total),round(new_total),round(new_total/base_total,3),'holdout',round(ho_base),round(ho_new),round(ho_new/ho_base,3),'ex-best',round((ho_new-ng[best])/(ho_base-bg[best]),3), 'bootstrap delta 10/90',np.quantile(delt[ix].sum(axis=1),[.1,.9]).astype(int), 'pergame',[(g,round(v)) for g,v in top])

report("stress scenarios", a, b)
