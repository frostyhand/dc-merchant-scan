# DC merchant scan

What does an AI shopping agent find when it goes to buy from Washington, DC shops?

A scan of 106 DC shops on 29 December 2026: 93 local independents and 13 retailers based in DC. It uses the same method as my [New York City scan](https://github.com/frostyhand/nyc-merchant-scan). For each shop it records:

1. **Agent rules** in the terms of use and robots.txt (rule-based coding, no language models, every match hand-checked).
2. **Machine-readable shopping facts** on product pages: price, stock, shipping, and a return window an agent can use.
3. **Access** for an honest crawler that says what it is, and for a browser with and without an agent label.
4. **Prices**: does the price change when the browser says it is an agent, and does the price in the page data match the price shown to people?

Findings: [`results/FINDINGS-2026-12-29.md`](results/FINDINGS-2026-12-29.md).

## Headline

The price shown was the same with and without the agent label on all 124 product pages, across 50 shops. Only 1 of 106 shops has a rule about AI agents, and 3 of 58 readable shops publish return terms an agent can use. One of those three contradicts the shop's own policy.

**This is not a test of pricing based on personal data.** Neither browser was signed in, had a history or carried personal details.

## Data

- `data/panel.csv`: the 106 shops and where each came from
- `data/excluded.csv`: 26 candidates left out, with reasons
- `results/terms-2026-12-29/classified.csv`: one row per shop (full terms text is not republished; each row links to the shop's own page)
- `results/products-2026-12-29.jsonl`: product-page facts per shop. In `final`, `rate_limited` means the shop slowed the crawler down, not that it refused it
- `results/price-DC1-pages.csv`: price verdict per page
- `results/wall-check-2026-12-30.jsonl`: second look at the 10 shops the crawler could not open
- `results/handcheck-2026-12-30.csv`: hand checks, which override the scripts where they disagree
- `results/throttled-first-run/`: a faulty first run, kept to show the mistake. Do not use it

## Method

The code comes from my open studies `agent-terms-watch` (terms), `agent-return-policy` (product pages) and `black-friday-price-truth` (price check). Price checks and most page reads used US home connections through `study/us_proxy.py`. The crawler is read-only, identifies itself (`AgenticWebCensus`) and obeys robots.txt. The price check uses headless Chrome.

Order: `study/build_panel.py`, terms (`fetch.py` and `classify.py` from `agent-terms-watch`, then `study/terms_render.py`), product pages (`crawl.py --concurrency 4` from `agent-return-policy`, retries, `study/merge_products.py`), `study/throttle_check.py`, `study/build_price_panel.py`, `study/run_price.sh`, `study/price_summarise.py`, `study/wall_check.py`.

```
python study/price_summarise.py results/price-DC1.jsonl --csv results/price-DC1-pages.csv
```

## Limits

One day, 106 shops I chose, not a random sample. Product pages for 13 rate-limited shops were read from outside the US, which does not affect the price results. A result describes what a shop's site served that day, and it may have changed since.

## Corrections

If you run one of these shops and something here is wrong or out of date, please open an issue and I will check it.

## Author

Tejaswi Naidu. My company makes Storeware, e-commerce software launching 1 January 2027, so I have a commercial interest in this field. No shop paid for or asked for this scan. Code under Apache-2.0; coded data under CC BY 4.0.
