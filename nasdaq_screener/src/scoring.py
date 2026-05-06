import pandas as pd
from .utils import pct_rank

RAW_COLS = [
    "trend_raw", "rs_raw", "momentum_raw", "breakout_raw",
    "accumulation_raw", "vcp_raw", "fundamental_proxy_raw", "risk_liquidity_raw",
]


def score_universe(features_df: pd.DataFrame, weights: dict) -> pd.DataFrame:
    df = features_df.copy()
    for c in RAW_COLS:
        df[c.replace("_raw", "_score")] = pct_rank(df[c])

    df["final_score"] = (
        df["trend_score"] * weights["trend"] +
        df["rs_score"] * weights["rs"] +
        df["momentum_score"] * weights["momentum"] +
        df["breakout_score"] * weights["breakout"] +
        df["accumulation_score"] * weights["accumulation"] +
        df["vcp_score"] * weights["vcp"] +
        df["fundamental_proxy_score"] * weights["fundamental_proxy"] +
        df["risk_liquidity_score"] * weights["risk_liquidity"]
    )
    df["rs_rank"] = df["rs_score"]
    return df.sort_values("final_score", ascending=False).reset_index(drop=True)
