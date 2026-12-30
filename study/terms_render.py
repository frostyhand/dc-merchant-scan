"""Shops with no terms found: open the home page in real Chrome (honest UA), list terms-like links, save the page text."""
import asyncio,csv,json,re
from playwright.async_api import async_playwright
UA="AgenticWebCensus/0.1.0 (+https://github.com/frostyhand/agentic-web-census; research; read-only; terms check)"
T="results/terms-2026-12-29"; c=list(csv.DictReader(open(T+"/classified.csv"))); O={r["site"]:r["origin"] for r in csv.DictReader(open("data/panel.csv"))}
todo=[r["site"] for r in c if r["terms_found"]!="True"]
RX=re.compile(r"terms|conditions|/tos\b|legal|polic",re.I); NO=re.compile(r"privacy|cookie|accessib|gift|sms|refund|return|shipping|mailto",re.I)
async def main():
    sem=asyncio.Semaphore(8)
    async with async_playwright() as p:
        b=await p.chromium.launch(channel="chrome",headless=True)
        async def one(s):
            async with sem:
                x=await b.new_context(user_agent=UA,locale="en-US"); g=await x.new_page(); r={"site":s}
                try:
                    q=await g.goto(O[s],wait_until="load",timeout=25000); await g.wait_for_timeout(2500); r["status"]=q.status
                    L=await g.evaluate("[...document.querySelectorAll('a[href]')].map(a=>[a.href,(a.innerText||'').trim().slice(0,60)])")
                    r["links"]=[l for l in {tuple(l) for l in L} if RX.search(l[0]+" "+l[1]) and not NO.search(l[0]+" "+l[1])][:4]
                    if r["links"]:
                        t=sorted(r["links"],key=lambda l:0 if re.search("terms|condition",l[0]+l[1],re.I) else 1)[0][0]
                        q=await g.goto(t,wait_until="load",timeout=25000); await g.wait_for_timeout(1500)
                        tx=await g.evaluate("document.body.innerText"); r.update(url=t,tstatus=q.status if q else None,chars=len(tx)); open(f"{T}/rendered/{s}.txt","w").write(tx)
                except Exception as e: r["error"]=type(e).__name__
                await x.close(); return r
        for r in await asyncio.gather(*(one(s) for s in todo)): print(json.dumps(r))
        await b.close()
asyncio.run(main())
