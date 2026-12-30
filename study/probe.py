"""One product page per Shopify shop, honest user agent: record the status and who answered."""
import sys,time,re,httpx
UA="AgenticWebCensus/0.1.0 (+https://github.com/frostyhand/agentic-web-census; research; read-only; product-page check)"
with httpx.Client(headers={"user-agent":UA},follow_redirects=True,timeout=15) as c:
    for s in sys.argv[1:]:
        try:
            m=c.get(s+"/sitemap.xml"); u=re.findall(r"<loc>([^<]*products[^<]*)",m.text)[:1]
            x=c.get(u[0].replace("&amp;","&")); p=[l for l in re.findall(r"<loc>([^<]*/products/[^<]+)",x.text)][:1]
            time.sleep(1); r=c.get(p[0]); t=re.search(r"<title>([^<]*)",r.text)
            print(s,m.status_code,x.status_code,r.status_code,r.headers.get("server"),r.headers.get("retry-after"),(t.group(1).strip()[:50] if t else ""))
        except Exception as e: print(s,type(e).__name__)
        time.sleep(2)
