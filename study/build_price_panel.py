#!/usr/bin/env python3
"""Up to 3 product pages per shop: pages already read, or (rate-limited shops) a seeded sample from the shop's product sitemap."""
import json,csv,re,random,httpx,time
UA="AgenticWebCensus/0.1.0 (+https://github.com/frostyhand/agentic-web-census; research; read-only; product-page check)"
P={r["origin"]:r for r in csv.DictReader(open("data/panel.csv"))}; rows=[]; rl=[]
with httpx.Client(headers={"user-agent":UA},follow_redirects=True,timeout=15) as c:
    for r in map(json.loads,open("results/products-2026-12-29.jsonl")):
        p=P[r["input"]]; urls=[]
        if r["final"]=="measured": urls=[x["url"] for x in r["pages"] if x.get("status")==200][:3]
        elif r["final"]=="rate_limited":
            rl.append((r["input"],p["panel"]))
            try:
                for u in re.findall(r"<loc>([^<]*sitemap_products[^<]*)",c.get(r["input"]+"/sitemap.xml").text)[:1]:
                    L=re.findall(r"<loc>([^<]*/products/[^<]+)",c.get(u.replace("&amp;","&")).text); random.Random(p["site"]).shuffle(L); urls=L[:3]
            except Exception as e: print(r["input"],type(e).__name__)
            if not urls: print("no pages",r["input"])
            time.sleep(1)
        rows+=[[p["site"],p["panel"],"/".join(r.get("platform") or []) or "none",u] for u in urls]
w=csv.writer(open("data/price-panel.csv","w",newline="")); w.writerow("site,panel,platform,url".split(",")); w.writerows(rows)
w=csv.writer(open("data/ratelimited.csv","w",newline="")); w.writerow(["origin","panel"]); w.writerows(rl)
print(len({r[0] for r in rows}),"sites",len(rows),"pages")
