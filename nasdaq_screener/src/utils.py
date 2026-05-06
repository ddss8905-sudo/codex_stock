import pandas as pd


def safe_pct_change(a: float, b: float) -> float:
    if b == 0 or pd.isna(a) or pd.isna(b):
        return float("nan")
    return a / b - 1.0


def pct_rank(series: pd.Series) -> pd.Series:
    return series.rank(pct=True) * 100.0
