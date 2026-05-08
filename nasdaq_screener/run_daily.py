import os
import pandas as pd

from config import CFG
from src.market_data import download_ohlcv
from src.features import add_technical_features, latest_feature_row
from src.scoring import score_universe
from src.signals import market_regime_is_bullish, build_candidates


def main():
    os.makedirs("data/output", exist_ok=True)

    tickers = sorted(set(CFG.base_tickers))
    bench = CFG.benchmark_tickers
    sector_etfs = sorted(set(CFG.sector_map.values() + [CFG.default_sector_etf]))
    all_tickers = sorted(set(tickers + bench + sector_etfs))

    print(f"[INFO] download tickers: {len(all_tickers)}")
    ohlcv_map = download_ohlcv(all_tickers, CFG.start_date, CFG.end_date)

    if "QQQ" not in ohlcv_map or "SPY" not in ohlcv_map:
        raise RuntimeError("QQQ/SPY 데이터가 없습니다. 재시도하세요.")

    qqq = add_technical_features(ohlcv_map["QQQ"])
    spy = add_technical_features(ohlcv_map["SPY"])

    market_bull = market_regime_is_bullish(qqq)
    print(f"[INFO] market bullish: {market_bull}")

    rows = []
    for t in tickers:
        if t not in ohlcv_map:
            continue
        df = add_technical_features(ohlcv_map[t])
        if len(df) < 260:
            continue

        last = df.iloc[-1]
        if last["close"] < CFG.min_price or last["adv20"] < CFG.min_adv20:
            continue

        sec_ticker = CFG.sector_map.get(t, CFG.default_sector_etf)
        sec_df = add_technical_features(ohlcv_map[sec_ticker]) if sec_ticker in ohlcv_map else None

        row = latest_feature_row(t, df, qqq, spy, sec_df)
        if row:
            rows.append(row)

    if not rows:
        print("[WARN] 조건을 만족하는 종목이 없습니다.")
        return

    feat_df = pd.DataFrame(rows)
    feat_df = feat_df.sort_values("adv20", ascending=False).head(CFG.universe_size).reset_index(drop=True)
    scored = score_universe(feat_df, CFG.weights)
    candidates = build_candidates(scored, CFG, market_bull)

    scored_path = "data/output/scored_universe.csv"
    cand_path = "data/output/top_candidates.csv"

    scored.to_csv(scored_path, index=False)
    candidates.to_csv(cand_path, index=False)

    print(f"[INFO] scored saved: {scored_path} ({len(scored)})")
    print(f"[INFO] candidates saved: {cand_path} ({len(candidates)})")
    print("[DONE]")


if __name__ == "__main__":
    main()
