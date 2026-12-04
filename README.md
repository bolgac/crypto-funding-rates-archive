<h1 align="center">Crypto Funding Rates &amp; Market Archive</h1>

<p align="center">
  <strong>Open, normalized historical snapshots of crypto funding rates, open interest, market metrics, stablecoin supply, and sentiment.</strong><br/>
  Hourly (<code>1h</code>) and daily (<code>1d</code>) JSON / CSV datasets for <strong>BTC, ETH, SOL, XRP, BNB, DOGE, SUI, AVAX, LINK, USDT, and USDC</strong> — refreshed automatically every 4 hours, plus a <em>self-contained</em> standalone fetcher you can run yourself.
</p>

<p align="center">
  <a href="[https://github.com/bolgac/crypto-funding-rates-archive/stargazers](https://github.com/bolgac/crypto-funding-rates-archive/stargazers)">
    <img alt="GitHub Stars" src="[https://img.shields.io/github/stars/bolgac/crypto-funding-rates-archive?style=for-the-badge&logo=github](https://img.shields.io/github/stars/bolgac/crypto-funding-rates-archive?style=for-the-badge&logo=github)">
  </a>
  <a href="[https://github.com/bolgac/crypto-funding-rates-archive/commits/main](https://github.com/bolgac/crypto-funding-rates-archive/commits/main)">
    <img alt="Last Commit" src="[https://img.shields.io/github/last-commit/bolgac/crypto-funding-rates-archive?style=for-the-badge&logo=git](https://img.shields.io/github/last-commit/bolgac/crypto-funding-rates-archive?style=for-the-badge&logo=git)">
  </a>
  <img alt="Automated 4h Sync" src="[https://img.shields.io/badge/sync-every%204h%20automated-brightgreen?style=for-the-badge&logo=githubactions](https://img.shields.io/badge/sync-every%204h%20automated-brightgreen?style=for-the-badge&logo=githubactions)">
  <img alt="Zero Runtime Dependencies" src="[https://img.shields.io/badge/runtime%20deps-zero-blueviolet?style=for-the-badge&logo=python](https://img.shields.io/badge/runtime%20deps-zero-blueviolet?style=for-the-badge&logo=python)">
  <a href="./LICENSE">
    <img alt="License: MIT" src="[https://img.shields.io/badge/license-MIT-blue?style=for-the-badge](https://img.shields.io/badge/license-MIT-blue?style=for-the-badge)">
  </a>
</p>

<p align="center">
  <a href="#-why-this-project-exists">Why This Exists</a> ·
  <a href="#-datasets">Datasets</a> ·
  <a href="#-schema">Schema</a> ·
  <a href="#-quickstart">Quickstart</a> ·
  <a href="#-standalone-fetcher-cli">Standalone CLI</a> ·
  <a href="#-support--donations">Donate</a> ·
  <a href="#-contributing">Contributing</a>
</p>

---

## ✨ Why This Project Exists

Funding rates use different settlement intervals across exchanges, open interest units vary between contracts and base assets, and market sentiment or stablecoin supply lives in separate endpoints. If you are analyzing derivatives positioning or building trading/research tools, you need **one consistent, machine-readable archive** that is easy to query.

This repository publishes an automated, diff-tracked market archive that is:

- **Consistent**: hourly (`1h`) and daily (`1d`) snapshots with **8-hour normalized funding rates** (`funding_rate_8h_pct`) alongside raw values.
- **Broad yet focused**: covers **BTC, ETH, SOL, XRP, BNB, DOGE, SUI, AVAX, LINK, USDT, and USDC** across spot price/volume, funding rates, open interest, stablecoin circulating supply, and market sentiment.
- **Deterministic**: decimal normalization (`Decimal` with `ROUND_HALF_UP`) avoids floating-point drift, and updates only commit real changes.
- **Self-contained**: includes a standalone CLI fetcher using the Python standard library with zero runtime dependencies.

---

## 🔄 Live Data Guarantee &amp; Fallback Sources

The published datasets in this repository are maintained by an automated pipeline running **every 4 hours** with resilient fallback sources:

1. Primary public market/derivatives endpoints are queried every 4 hours for spot price, 24h volume, funding rates, open interest, USDT/USDC supply, and sentiment.
2. If a primary source fails, rate-limits, or returns incomplete data, the fetcher falls back to secondary public endpoints so individual source hiccups do not break the run.
3. All records are normalized with `Decimal` (`ROUND_HALF_UP`) and validated against `schemas/market.schema.json`.
4. **Only when data changes** does the publisher commit and push updated snapshots to `data/`.

**Cadence:** scanned **every 4 hours** (`1h` and `1d` snapshot views); configurable in the pipeline.

### Primary &amp; Fallback Sources

| Metric / Dataset | Primary Source | Fallback Source |
| :--- | :--- | :--- |
| Spot Price &amp; 24h Volume | Binance Spot `/api/v3/ticker/24hr` | Coinbase Exchange |
| Funding Rate &amp; Interval | Binance Futures `premiumIndex` | Bybit v5 Tickers |
| Open Interest | Binance Futures `openInterest` | Bybit v5 Open Interest |
| Stablecoin Circulating Supply (`USDT`, `USDC`) | DefiLlama Stablecoins | CoinGecko |
| Market Sentiment (Fear &amp; Greed) | Alternative.me Fear &amp; Greed | `null` (when unavailable) |

---

## 📦 Datasets

### Direct Endpoints

| File | Format | Raw URL | Best For |
| :--- | :--- | :--- | :--- |
| `data/market.json` | Pretty JSON | [`raw.githubusercontent.com/bolgac/crypto-funding-rates-archive/main/data/market.json`](https://raw.githubusercontent.com/bolgac/crypto-funding-rates-archive/main/data/market.json) | Humans, inspection, diffing |
| `data/market.min.json` | Minified JSON | [`…/data/market.min.json`](https://raw.githubusercontent.com/bolgac/crypto-funding-rates-archive/main/data/market.min.json) | Fast downloads, lightweight clients |
| `data/market.csv` | CSV | [`…/data/market.csv`](https://raw.githubusercontent.com/bolgac/crypto-funding-rates-archive/main/data/market.csv) | Spreadsheets, pandas, SQL/BI import |
| `schemas/market.schema.json` | JSON Schema (2020-12) | [`…/schemas/market.schema.json`](https://raw.githubusercontent.com/bolgac/crypto-funding-rates-archive/main/schemas/market.schema.json) | Schema validation, type checking |

### Tracked Assets

| Asset | Focus |
| :--- | :--- |
| `BTC` | Spot price/volume, funding rate, 8h normalized funding rate, open interest, market sentiment |
| `ETH` | Spot price/volume, funding rate, 8h normalized funding rate, open interest, market sentiment |
| `SOL` | Spot price/volume, funding rate, 8h normalized funding rate, open interest, market sentiment |
| `XRP` | Spot price/volume, funding rate, 8h normalized funding rate, open interest, market sentiment |
| `BNB` | Spot price/volume, funding rate, 8h normalized funding rate, open interest, market sentiment |
| `DOGE` | Spot price/volume, funding rate, 8h normalized funding rate, open interest, market sentiment |
| `SUI` | Spot price/volume, funding rate, 8h normalized funding rate, open interest, market sentiment |
| `AVAX` | Spot price/volume, funding rate, 8h normalized funding rate, open interest, market sentiment |
| `LINK` | Spot price/volume, funding rate, 8h normalized funding rate, open interest, market sentiment |
| `USDT` | Spot price/volume, circulating supply, 24h supply change %, market sentiment |
| `USDC` | Spot price/volume, circulating supply, 24h supply change %, market sentiment |

---

## 📐 Schema

Each record in `records` follows a fixed structure. Decimal strings are formatted with `Decimal` + `ROUND_HALF_UP`, and non-applicable fields are `null` in JSON and `""` in CSV:

| Field | Type | Nullable | Description | Example |
| :--- | :--- | :--- | :--- | :--- |
| `timestamp_utc` | `string` (ISO-8601 UTC) | no | Snapshot timestamp in UTC | `"2026-12-04T12:00:00Z"` |
| `granularity` | `enum` (`1h`, `1d`) | no | Snapshot interval (`1h` or `1d`) | `"1h"` |
| `asset` | `enum` (`BTC`, `ETH`, `SOL`, `XRP`, `BNB`, `DOGE`, `SUI`, `AVAX`, `LINK`, `USDT`, `USDC`) | no | Asset symbol | `"BTC"` |
| `source` | `string` | no | Combined source identifier | `"binance-spot+binance-futures+binance-oi"` |
| `spot_price_usd` | `string` (decimal) | yes | Spot price in USD (8 decimals) | `"98500.12345678"` |
| `volume_24h_usd` | `string` (decimal) | yes | 24h volume in USD (2 decimals) | `"2456789012.34"` |
| `funding_rate_pct` | `string` (decimal) | yes | Raw funding rate in % (8 decimals) | `"0.01000000"` |
| `funding_rate_8h_pct` | `string` (decimal) | yes | Normalized 8h funding rate in % (8 decimals) | `"0.01000000"` |
| `funding_interval_hours` | `integer` | yes | Funding settlement interval in hours | `8` |
| `open_interest_usd` | `string` (decimal) | yes | Open interest in USD (2 decimals) | `"1523456789.00"` |
| `open_interest_base` | `string` (decimal) | yes | Open interest in base asset units (8 decimals) | `"15461.23456789"` |
| `usdt_circulating_supply` | `string` (decimal) | yes | Stablecoin circulating supply in USD (2 decimals) | `"135200000000.00"` |
| `usdt_supply_change_24h_pct` | `string` (decimal) | yes | 24h stablecoin supply change in % (4 decimals) | `"0.4200"` |
| `sentiment_value` | `integer` (`0`–`100`) | yes | Market Fear &amp; Greed index value | `62` |
| `sentiment_label` | `enum` \| `null` | yes | `Extreme Fear`, `Fear`, `Neutral`, `Greed`, `Extreme Greed` | `"Greed"` |

---

## 🚀 Quickstart

### Python (standard library only)

```python
import json
import urllib.request

URL = "https://raw.githubusercontent.com/bolgac/crypto-funding-rates-archive/main/data/market.json"
with urllib.request.urlopen(URL, timeout=30) as resp:
    payload = json.loads(resp.read().decode("utf-8"))

DERIVATIVES = {"BTC", "ETH", "SOL", "XRP", "BNB", "DOGE", "SUI", "AVAX", "LINK"}
for row in payload["records"]:
    if row["asset"] in DERIVATIVES:
        print(
            f"{row['timestamp_utc']} | {row['asset']:4s} | "
            f"price=${row['spot_price_usd']} | 8h_funding={row['funding_rate_8h_pct']}%"
        )
```

### JavaScript / Node.js 18+ (`fetch`)

```javascript
const URL = "https://raw.githubusercontent.com/bolgac/crypto-funding-rates-archive/main/data/market.json";
const res = await fetch(URL);
const data = await res.json();

const derivatives = new Set(["BTC", "ETH", "SOL", "XRP", "BNB", "DOGE", "SUI", "AVAX", "LINK"]);
console.table(
  data.records
    .filter((r) => derivatives.has(r.asset))
    .map(({ asset, spot_price_usd, funding_rate_8h_pct, open_interest_usd }) => ({
      asset,
      spot_price_usd,
      funding_rate_8h_pct,
      open_interest_usd,
    }))
);
```

### Local Examples (`examples/`)

```bash
python examples/read_json.py
python examples/read_min_json.py
python examples/read_csv.py
```

---

## 🛠️ Standalone Fetcher CLI

This repository contains **no server, database, `.env`, scheduler, or automatic `git push` logic** — just a self-contained CLI built with the Python standard library so you can fetch and normalize snapshots on your own machine or in CI.

```bash
git clone https://github.com/bolgac/crypto-funding-rates-archive.git
cd crypto-funding-rates-archive

python -m venv .venv
source .venv/bin/activate
pip install -e .

# Fetch hourly (1h) or daily (1d) snapshots into data/
crypto-archive --granularity 1h --output data/
crypto-archive --granularity 1d --output data/

# Output JSON only
crypto-archive --granularity 1h --format json
```

You can also run it directly without installing via `PYTHONPATH`:

```bash
PYTHONPATH=src python -m crypto_archive --granularity 1h --output data/
```

### Running Tests

```bash
pip install -e ".[dev]"
pytest -q
```

---

## 💖 Support &amp; Donations

This project is open-source under the MIT license and supported by community contributions. Donations help cover infrastructure, bandwidth, and maintenance.

- ⭐ **[GitHub Sponsors](https://github.com/sponsors/bolgac)** — recurring support
- ☕ **[Buy Me a Coffee](https://www.buymeacoffee.com/bolgac)**

### Crypto (multi-network)

| Network / Asset | Address |
| :--- | :--- |
| **BTC (Bitcoin)** | `3FiGD5moqSctBY93h11H3TvPncWLCe5up5` |
| **USDT / USDC — BEP20 (BSC)** | `0xac25c934e64a95ba38a5ca2c8ca149c8bf13eaa3` |
| **USDT / USDC — ERC20 (Ethereum)** | `0xac25c934e64a95ba38a5ca2c8ca149c8bf13eaa3` |
| **USDT — TRC20 (Tron)** | `T9zmkRHR49PKNgi2GvFReWzoX6mxvXwCwQ` |
| **SOL (Solana)** | `E5ap3b8C8hDi8rssmnoosMLer3nRefzaEJQYRW4LdkgE` |

> ⚠️ **Always double-check the network before sending.** Sending funds on an unsupported network can result in permanent loss.

Sponsors (with permission) may be listed in project updates or release notes.

---

## 🤝 Contributing

Found a data discrepancy, an endpoint issue, or want to improve parsing/validation?

1. **[Open an Issue](https://github.com/bolgac/crypto-funding-rates-archive/issues/new)** including `timestamp_utc`, `asset`, `granularity`, and the observed vs. expected values.
2. **Or [open a PR](https://github.com/bolgac/crypto-funding-rates-archive/pulls)** with clean, tested changes that pass schema validation and unit tests.
3. For new data sources or schema changes, please **[open an Issue](https://github.com/bolgac/crypto-funding-rates-archive/issues/new)** first so we can discuss the format and source reliability.

---

## 📄 License

**[MIT](LICENSE)** © bolgac.

Published datasets and code in this repository are available under the MIT License.

---

<p align="center">
  <sub>Built by <strong>ByteArch</strong> · bolgac</sub>
</p>