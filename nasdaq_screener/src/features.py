from typing import Optional
import pandas as pd
from .utils import safe_pct_change


def add_technical_features(df: pd.DataFrame) -> pd.DataFrame:
    x = df.copy()
    x["ma20"] = x["close"].rolling(20).mean()
    x["ma50"] = x["close"].rolling(50).mean()
    x["ma150"] = x["close"].rolling(150).mean()
    x["ma200"] = x["close"].rolling(200).mean()
    x["high20"] = x["high"].rolling(20).max()
    x["high50"] = x["high"].rolling(50).max()
    x["high252"] = x["high"].rolling(252).max()
    x["low252"] = x["low"].rolling(252).min()

    tr = pd.concat([
        x["high"] - x["low"],
        (x["high"] - x["close"].shift(1)).abs(),
        (x["low"] - x["close"].shift(1)).abs(),
    ], axis=1).max(axis=1)
    x["atr14"] = tr.rolling(14).mean()
    x["atr_pct"] = x["atr14"] / x["close"]
    x["dollar_volume"] = x["close"] * x["volume"]
    x["adv20"] = x["dollar_volume"].rolling(20).mean()
    x["vol_ma50"] = x["volume"].rolling(50).mean()

    x["ret_1m"] = x["close"] / x["close"].shift(21) - 1
    x["ret_3m"] = x["close"] / x["close"].shift(63) - 1
    x["ret_6m"] = x["close"] / x["close"].shift(126) - 1
    x["ret_12m"] = x["close"] / x["close"].shift(252) - 1

    x["range10"] = (x["high"].rolling(10).max() - x["low"].rolling(10).min()) / x["close"]
    x["range20"] = (x["high"].rolling(20).max() - x["low"].rolling(20).min()) / x["close"]
    x["range50"] = (x["high"].rolling(50).max() - x["low"].rolling(50).min()) / x["close"]

    up = ((x["close"] > x["close"].shift(1)) & (x["volume"] > x["vol_ma50"] * 1.5)).astype(int)
    down = ((x["close"] < x["close"].shift(1)) & (x["volume"] > x["vol_ma50"] * 1.5)).astype(int)
    x["up_volume_days_20"] = up.rolling(20).sum()
    x["down_volume_days_20"] = down.rolling(20).sum()
    return x


def latest_feature_row(ticker: str, df: pd.DataFrame, qqq_df: pd.DataFrame, spy_df: pd.DataFrame, sector_df: Optional[pd.DataFrame] = None) -> dict:
    if len(df) < 260:
        return {}
    last = df.iloc[-1]
    trend_raw = (
        3 * (last["close"] > last["ma50"]) + 3 * (last["close"] > last["ma150"]) +
        3 * (last["close"] > last["ma200"]) + 3 * (last["ma50"] > last["ma150"]) +
        3 * (last["ma150"] > last["ma200"]) + 3 * (last["ma200"] > df["ma200"].iloc[-21]) +
        2 * (last["close"] > last["ma20"])
    )
    stock_6m = df["ret_6m"].iloc[-1]
    qqq_6m = qqq_df["close"].iloc[-1] / qqq_df["close"].iloc[-126] - 1
    spy_6m = spy_df["close"].iloc[-1] / spy_df["close"].iloc[-126] - 1
    sec_6m = stock_6m
    if sector_df is not None and len(sector_df) >= 126:
        sec_6m = sector_df["close"].iloc[-1] / sector_df["close"].iloc[-126] - 1
    rs_raw = 0.4 * (stock_6m - qqq_6m) + 0.3 * (stock_6m - spy_6m) + 0.3 * (stock_6m - sec_6m)

    momentum_raw = 0.15 * last["ret_1m"] + 0.25 * last["ret_3m"] + 0.30 * last["ret_6m"] + 0.30 * last["ret_12m"]
    if last["ret_1m"] > 0.5:
        momentum_raw *= 0.75
    if (last["close"] / last["ma50"]) > 1.35:
        momentum_raw *= 0.70

    breakout_raw = (
        4 * (last["close"] >= last["high20"] * 0.97) + 4 * (last["close"] >= last["high50"] * 0.95) +
        3 * (last["close"] >= last["high252"] * 0.85) + 2 * (last["close"] > last["ma20"]) +
        2 * (last["volume"] > last["vol_ma50"] * 1.3)
    )
    accumulation_raw = (
        3 * (last["up_volume_days_20"] >= 3) + 3 * (last["up_volume_days_20"] > last["down_volume_days_20"]) +
        2 * (last["adv20"] > 20_000_000) + 2 * (last["close"] > last["ma20"])
    )
    vcp_raw = (
        3 * (last["range10"] < last["range20"]) + 3 * (last["range20"] < last["range50"]) +
        2 * (last["atr_pct"] < df["atr_pct"].rolling(50).mean().iloc[-1]) +
        2 * (df["volume"].rolling(10).mean().iloc[-1] < df["volume"].rolling(50).mean().iloc[-1])
    )
    fundamental_proxy_raw = 1 * (last["ret_12m"] > 0) + 1 * (last["close"] > last["ma200"]) + 1 * (last["ret_6m"] > 0)
    risk_liquidity_raw = 3 * (last["adv20"] > 20_000_000) + 2 * (last["close"] > 10)

    return {
        "ticker": ticker,
        "close": float(last["close"]),
        "adv20": float(last["adv20"]),
        "atr_pct": float(last["atr_pct"]),
        "high50_prev": float(df["high50"].shift(1).iloc[-1]),
        "vol_ma50": float(last["vol_ma50"]),
        "volume": float(last["volume"]),
        "ma50": float(last["ma50"]),
        "ma200": float(last["ma200"]),
        "high252": float(last["high252"]),
        "dist_52w_high": float(safe_pct_change(last["close"], last["high252"])),
        "close_to_52w_high_ratio": float(last["close"] / last["high252"]),
        "trend_raw": float(trend_raw),
        "rs_raw": float(rs_raw),
        "momentum_raw": float(momentum_raw),
        "breakout_raw": float(breakout_raw),
        "accumulation_raw": float(accumulation_raw),
        "vcp_raw": float(vcp_raw),
        "fundamental_proxy_raw": float(fundamental_proxy_raw),
        "risk_liquidity_raw": float(risk_liquidity_raw),
    }
