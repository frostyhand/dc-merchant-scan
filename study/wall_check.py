"""The shops that refused the honest crawler every time: real Chrome with its normal label, then with the honest label."""
import asyncio,json
from playwright.async_api import async_playwright
H="AgenticWebCensus/0.1.0 (+https://github.com/frostyhand/agentic-web-census; research; read-only; product-page check)"
S=[json.loads(l)["input"] for l in open("results/products-2026-12-29.jsonl") if json.loads(l)["final"]=="walled"]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(channel="chrome",headless=False)
        async def one(s):
            r={"site":s}
            for n,ua in(("chrome",None),("honest",H)):
                x=await b.new_context(**({"user_agent":ua} if ua else {})); g=await x.new_page()
                try:
                    q=await g.goto(s,wait_until="domcontentloaded",timeout=25000); await g.wait_for_timeout(6000); r[n]=[q.status,(await g.title())[:45]]
                except Exception as e: r[n]=type(e).__name__
                await x.close()
            return r
        for r in await asyncio.gather(*(one(s) for s in S)): print(json.dumps(r))
        await b.close()
asyncio.run(main())
