import pandas as pd


def market_regime_is_bullish(qqq_df: pd.DataFrame) -> bool:
    x = qqq_df.copy()
    x["ma50"] = x["close"].rolling(50).mean()
    x["ma200"] = x["close"].rolling(200).mean()
    last = x.iloc[-1]
    return bool((last["close"] > last["ma50"]) and (last["ma50"] > last["ma200"]) and (last["close"] > last["ma200"]))


def build_candidates(df: pd.DataFrame, cfg, market_bullish: bool) -> pd.DataFrame:
    x = df.copy()
    cond = (
        (x["final_score"] >= cfg.min_final_score) &
        (x["close"] > x["ma50"]) &
        (x["close"] > x["ma200"]) &
        (x["close_to_52w_high_ratio"] >= cfg.min_close_to_52w_high_ratio) &
        (x["rs_rank"] >= cfg.min_rs_rank) &
        (x["adv20"] >= cfg.min_adv20)
    )
    if cfg.use_market_regime_filter:
        cond = cond & market_bullish

    cand = x[cond].copy()
    cand["entry_trigger"] = (cand["close"] > cand["high50_prev"]) & (cand["volume"] > cand["vol_ma50"] * cfg.entry_volume_multiplier)
    cand["stop_price"] = cand["close"] * (1 - cfg.fixed_stop_pct)
    cand["risk_to_stop"] = (cand["close"] - cand["stop_price"]) / cand["close"]
    cand = cand[cand["risk_to_stop"] <= cfg.max_risk_to_stop].copy()
    return cand.sort_values(["entry_trigger", "final_score"], ascending=[False, False])
