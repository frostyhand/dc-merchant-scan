#!/usr/bin/env python3
"""One record per shop from all slow attempts: first measured one wins; keep every outcome in `attempts`."""
import json,glob,csv
from collections import Counter,defaultdict
a=defaultdict(list)
for f in [f"results/parts/products-{i}.jsonl" for i in range(4)]+sorted(glob.glob("results/parts/retry-*.jsonl")):
    for l in open(f): r=json.loads(l); a[r["input"]].append(r)
def kind(r):
    if r["outcome"]!="walled": return r["outcome"]
    return "rate_limited" if r.get("home_status")==200 else "walled"
rank=["measured","rate_limited","no_product_pages_found","no_product_urls","no_pages_fetched","robots_disallow","unreachable","walled"]
direct={}
for l in open("results/parts/direct-ratelimited.jsonl"):
    r=json.loads(l)
    if r["outcome"]=="measured": direct[r["input"]]=r
out=[]
for k,v in a.items():
    ks=[kind(r) for r in v]; best=min(range(len(v)),key=lambda i:rank.index(ks[i]) if ks[i] in rank else 9)
    r=dict(v[best]); r["attempts"]=ks; r["final"]=ks[best]
    if r["final"]=="rate_limited" and k in direct: r=dict(direct[k]); r["attempts"]=ks+["measured on the normal (non-US) connection"]; r["final"]="measured"; r["connection"]="direct"
    out.append(r)
with open("results/products-2026-12-29.jsonl","w") as f:
    for r in out: f.write(json.dumps(r)+"\n")
print(len(out),Counter(r["final"] for r in out)); p={r["origin"]:r["panel"] for r in csv.DictReader(open("data/panel.csv"))}
for g in ("dc_independent","dc_based"): print(g,Counter(r["final"] for r in out if p[r["input"]]==g))
print([r["input"] for r in out if r["final"]=="walled"]); print([(r["input"],r["attempts"]) for r in out if r["final"]=="rate_limited"])
print([(r["input"],r.get("platform")) for r in out if r["final"] in("no_product_urls","no_product_pages_found")])
