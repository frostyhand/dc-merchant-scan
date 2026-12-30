"""Is the 429 on product pages a refusal of the crawler or a rate limit on the connection?
Per shop, same exit: honest UA, browser UA, then honest UA again after the 60 s the server asks for."""
import sys,json,re,time,httpx,concurrent.futures as cf
H="AgenticWebCensus/0.1.0 (+https://github.com/frostyhand/agentic-web-census; research; read-only; product-page check)"
B="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36"
mode=sys.argv[1]; shops=sys.argv[2:]
def get(u,ua):
    try:
        with httpx.Client(headers={"user-agent":ua},follow_redirects=True,timeout=15) as c:
            r=c.get(u); return r.status_code,r.headers.get("retry-after"),r.text
    except Exception as e: return type(e).__name__,None,""
def go(a):
    i,s=a; time.sleep(i*2.5); out={"mode":mode,"site":s}
    sm=get(s+"/sitemap.xml",H)[2]; u=re.findall(r"<loc>([^<]*products[^<]*)",sm)[:1]
    if not u: return {**out,"err":"no sitemap"}
    p=re.findall(r"<loc>([^<]*/products/[^<]+)",get(u[0].replace("&amp;","&"),H)[2])[:2]
    if len(p)<2: return {**out,"err":"no product"}
    time.sleep(1); order=[("honest",H),("browser",B)]
    if i%2: order.reverse()
    for n,ua in order: x=get(p[0],ua); out[n]=x[0]; out[n+"_ra"]=x[1]; time.sleep(1)
    if mode=="proxy" and out["honest"]==429: time.sleep(65); out["honest_after_wait"]=get(p[1],H)[0]
    return out
with cf.ThreadPoolExecutor(8) as ex:
    for r in ex.map(go,enumerate(shops)): print(json.dumps(r),flush=True)
