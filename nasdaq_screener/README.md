# Nasdaq Trend Following Screener (v1)

## What this does
- Pulls OHLCV data for a starter NASDAQ-focused ticker universe
- Computes trend-following features
- Scores symbols with weighted factors
- Exports:
  - `data/output/scored_universe.csv`
  - `data/output/top_candidates.csv`

## Quick start
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python run_daily.py
```

## Tune strategy
Edit values in `config.py`:
- liquidity filters (`min_price`, `min_adv20`)
- score threshold (`min_final_score`, `min_rs_rank`)
- factor weights (`weights`)
- risk controls (`fixed_stop_pct`, `max_risk_to_stop`)
