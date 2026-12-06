from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class AssetConfig:
    symbol: str                   
    binance_spot: Optional[str] = None
    binance_futures: Optional[str] = None
    coinbase_spot: Optional[str] = None
    bybit_linear: Optional[str] = None
    is_stablecoin: bool = False

    @property
    def has_futures(self) -> bool:
        return self.binance_futures is not None or self.bybit_linear is not None

    @property
    def display_symbol(self) -> str:
        if self.is_stablecoin:
            return self.symbol
        return (
            self.binance_spot
            or self.bybit_linear
            or self.coinbase_spot
            or self.symbol
        )


REGISTRY: tuple[AssetConfig, ...] = (
    AssetConfig("BTC",  "BTCUSDT",  "BTCUSDT",  "BTC-USD",  "BTCUSDT"),
    AssetConfig("ETH",  "ETHUSDT",  "ETHUSDT",  "ETH-USD",  "ETHUSDT"),
    AssetConfig("SOL",  "SOLUSDT",  "SOLUSDT",  "SOL-USD",  "SOLUSDT"),
    AssetConfig("XRP",  "XRPUSDT",  "XRPUSDT",  "XRP-USD",  "XRPUSDT"),
    AssetConfig("BNB",  "BNBUSDT",  "BNBUSDT",  "BNB-USD",  "BNBUSDT"),
    AssetConfig("DOGE", "DOGEUSDT", "DOGEUSDT", "DOGE-USD", "DOGEUSDT"),
    AssetConfig("SUI",  "SUIUSDT",  "SUIUSDT",  "SUI-USD",  "SUIUSDT"),
    AssetConfig("AVAX", "AVAXUSDT", "AVAXUSDT", "AVAX-USD", "AVAXUSDT"),
    AssetConfig("LINK", "LINKUSDT", "LINKUSDT", "LINK-USD", "LINKUSDT"),
    AssetConfig("LTC",  "LTCUSDT",  "LTCUSDT",  "LTC-USD",  "LTCUSDT"),
    AssetConfig("MATIC", "MATICUSDT", "MATICUSDT", "MATIC-USD", "MATICUSDT"),
    AssetConfig("DOT",  "DOTUSDT",  "DOTUSDT",  "DOT-USD",  "DOTUSDT"),
    AssetConfig("ADA",  "ADAUSDT",  "ADAUSDT",  "ADA-USD",  "ADAUSDT")
    )

BY_SYMBOL: dict[str, AssetConfig] = {a.symbol: a for a in REGISTRY}
ASSETS: tuple[str, ...] = tuple(a.symbol for a in REGISTRY)