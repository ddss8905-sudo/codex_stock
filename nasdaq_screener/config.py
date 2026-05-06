from dataclasses import dataclass, field
from datetime import date, timedelta
from typing import Dict, List


@dataclass
class Config:
    end_date: str = date.today().isoformat()
    lookback_days: int = 420

    base_tickers: List[str] = field(default_factory=lambda: [
        "AAPL","MSFT","NVDA","AMZN","META","GOOGL","GOOG","AVGO","TSLA","COST",
        "NFLX","ADBE","AMD","INTC","QCOM","TXN","AMAT","MU","PANW","CRWD",
        "PLTR","ASML","LRCX","KLAC","ADP","INTU","CSCO","PEP","SBUX","BKNG",
        "MELI","MRVL","SNPS","CDNS","MDB","TEAM","ZS","DDOG","SHOP","ABNB",
        "ARM","SMCI","PYPL","GILD","REGN","VRTX","BIIB","MRNA","DXCM","IDXX"
    ])

    benchmark_tickers: List[str] = field(default_factory=lambda: ["QQQ", "SPY"])
    default_sector_etf: str = "XLK"
    sector_map: Dict[str, str] = field(default_factory=lambda: {
        "NVDA": "SMH", "AMD": "SMH", "AVGO": "SMH", "MU": "SMH", "ASML": "SMH",
        "MSFT": "XLK", "AAPL": "XLK", "ADBE": "IGV", "CRWD": "CIBR", "PANW": "CIBR",
        "MRNA": "XBI", "GILD": "IBB", "VRTX": "IBB", "BIIB": "IBB",
    })

    min_price: float = 10.0
    min_adv20: float = 20_000_000.0
    universe_size: int = 200

    weights: Dict[str, float] = field(default_factory=lambda: {
        "trend": 0.20,
        "rs": 0.20,
        "momentum": 0.15,
        "breakout": 0.15,
        "accumulation": 0.10,
        "vcp": 0.10,
        "fundamental_proxy": 0.05,
        "risk_liquidity": 0.05,
    })

    min_final_score: float = 75.0
    min_rs_rank: float = 80.0
    min_close_to_52w_high_ratio: float = 0.85

    entry_volume_multiplier: float = 1.5
    max_risk_to_stop: float = 0.08
    fixed_stop_pct: float = 0.08

    use_market_regime_filter: bool = True

    @property
    def start_date(self) -> str:
        d = date.fromisoformat(self.end_date) - timedelta(days=self.lookback_days)
        return d.isoformat()


CFG = Config()
