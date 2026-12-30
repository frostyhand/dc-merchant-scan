#!/bin/bash
# Needs NYC_PROXY_ENV pointing at a file with the proxy settings (see study/us_proxy.py)
: "${NYC_PROXY_ENV:?set NYC_PROXY_ENV}"; PY=${PY:-python}; mkdir -p logs
for i in 0 1 2 3 4 5; do $PY study/us_proxy.py -- $PY study/price_wave.py --panel data/price-panel.csv --wave DC1 --shard $i --shards 6 --concurrency 3 --out results/price-DC1-$i.jsonl > logs/price-$i.log 2>&1 & done; wait
cat results/price-DC1-?.jsonl > results/price-DC1.jsonl
tail -qn1 logs/price-?.log; grep -h exit logs/price-?.log
