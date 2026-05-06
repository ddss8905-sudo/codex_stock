from typing import Dict, List
import pandas as pd
import yfinance as yf


def download_ohlcv(tickers: List[str], start: str, end: str) -> Dict[str, pd.DataFrame]:
    data = yf.download(
        tickers=tickers,
        start=start,
        end=end,
        auto_adjust=False,
        group_by="ticker",
        progress=False,
        threads=True,
    )

    result: Dict[str, pd.DataFrame] = {}
    if len(tickers) == 1:
        t = tickers[0]
        df = data.rename(columns=str.lower).copy()
        df = df[["open", "high", "low", "close", "volume"]].dropna()
        result[t] = df
        return result

    for t in tickers:
        if t not in data.columns.get_level_values(0):
            continue
        df = data[t].copy()
        df.columns = [c.lower() for c in df.columns]
        needed = ["open", "high", "low", "close", "volume"]
        if any(c not in df.columns for c in needed):
            continue
        df = df[needed].dropna()
        if len(df) > 0:
            result[t] = df
    return result
