<h1 align="center">Crypto Funding Rates &amp; Market Archive</h1>

<p align="center">
  <strong>Open, normalized historical snapshots of crypto funding rates, open interest, market metrics, and sentiment — collected in parallel from Binance and Bybit.</strong><br/>
  Hourly (<code>1h</code>) and daily (<code>1d</code>) JSON / CSV datasets for <strong>BTC, ETH, SOL, XRP, BNB, DOGE, SUI, AVAX, LINK, USDT, and USDC</strong> — refreshed hourly (configurable), plus a <em>self-contained</em> standalone fetcher you can run yourself.
</p>

<p align="center">
  <a href="https://github.com/bolgac/crypto-funding-rates-archive/stargazers">
    <img alt="GitHub Stars" src="https://img.shields.io/github/stars/bolgac/crypto-funding-rates-archive?style=for-the-badge&logo=github">
  </a>
  <a href="https://github.com/bolgac/crypto-funding-rates-archive/commits/main">
    <img alt="Last Commit" src="https://img.shields.io/github/last-commit/bolgac/crypto-funding-rates-archive?style=for-the-badge&logo=git">
  </a>
  <img alt="Automated Sync" src="https://img.shields.io/badge/sync-hourly%20automated-brightgreen?style=for-the-badge&logo=githubactions">
  <img alt="Zero Runtime Dependencies" src="https://img.shields.io/badge/runtime%20deps-zero-blueviolet?style=for-the-badge&logo=python">
  <img alt="Schema Version" src="https://img.shields.io/badge/schema-v1.2.0-informational?style=for-the-badge">
  <a href="./LICENSE">
    <img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-blue?style=for-the-badge">
  </a>
</p>

<p align="center">
  <a href="#-why-this-project-exists">Why This Exists</a> ·
  <a href="#-dual-exchange-coverage">Dual-Exchange Coverage</a> ·
  <a href="#-datasets">Datasets</a> ·
  <a href="#-schema">Schema</a> ·
  <a href="#-quickstart">Quickstart</a> ·
  <a href="#-standalone-fetcher-cli">Standalone CLI</a> ·
  <a href="#-support--donations">Donate</a> ·
  <a href="#-contributing">Contributing</a>
</p>

---

## ✨ Why This Project Exists

Funding rates use different settlement intervals across exchanges, open interest units vary between contracts and base assets, and market sentiment or BTC dominance lives in separate endpoints. If you are analyzing derivatives positioning or building trading/research tools, you need **one consistent, machine-readable archive** — covering **multiple exchanges in parallel**, not just one.

This repository publishes an automated, diff-tracked market archive that is:

- **Consistent**: hourly (`1h`) and daily (`1d`) snapshots with **8-hour normalized funding rates** (`funding_rate_8h_pct`) alongside the raw `funding_rate`.
- **Dual-exchange**: every symbol is queried **independently from Binance and Bybit**. You get two records per `(symbol, granularity)` — one with `exchange` starting with `binance`, one with `bybit` — enabling cross-exchange funding spread, OI divergence, and basis analysis.
- **Broad yet focused**: covers **BTC, ETH, SOL, XRP, BNB, DOGE, SUI, AVAX, LINK, USDT, and USDC** across spot/mark price, funding rates, 24h volume, open interest, sentiment, and BTC dominance.
- **Deterministic**: decimal normalization (`Decimal` + `ROUND_HALF_UP`) avoids floating-point drift; updates only commit real changes.
- **Self-contained**: includes a standalone CLI fetcher using the Python standard library with **zero runtime dependencies**.

---

## 🔄 Dual-Exchange Coverage

The published datasets are maintained by an automated pipeline that queries **both Binance and Bybit in parallel** for every symbol:

- **Parallel primaries, not fallback** — Binance and Bybit records are produced side-by-side. If one exchange fails, the other still produces records; the run itself does not fail.
- **Explicit source labeling** — the `exchange` field records exactly which endpoints contributed (e.g., `"binance+binance-futures+binance-oi+coingecko+alternative.me"` or `"bybit+bybit-futures+bybit-oi+coingecko+alternative.me"`).
- **Decimal + `ROUND_HALF_UP`** — all numbers normalized; validated against `schemas/market.schema.json`.
- **Diff-tracked publishing** — only when data changes does the publisher commit and push updated snapshots to `data/`.

**Cadence:** hourly by default (`SCHEDULER_INTERVAL_MINUTES=60`), configurable. Both `1h` and `1d` snapshot views are produced on every run.

### Per-Exchange Sources

| Metric | Binance endpoint | Bybit endpoint |
| :--- | :--- | :--- |
| Spot price (1h) | `/api/v3/ticker/24hr` | `/v5/market/tickers?category=linear` |
| Spot 24h volume (1h) | `quoteVolume` field | `turnover24h` field |
| Futures mark price (1h) | `/fapi/v1/premiumIndex` (`markPrice`) | `/v5/market/tickers` (`markPrice`) |
| Funding rate (1h — current) | `/fapi/v1/premiumIndex` | `/v5/market/funding/history?limit=1` |
| Funding rate (1d — yesterday 24h sum) | `/fapi/v1/fundingRate` | `/v5/market/funding/history?limit=200` |
| Funding interval | `/fapi/v1/fundingInfo` | `/v5/market/instruments-info` (`fundingInterval`) |
| Daily kline close + volume (1d) | `/fapi/v1/klines?interval=1d` | `/v5/market/kline?interval=D` |
| Open interest (1h — current) | `/fapi/v1/openInterest` | `/v5/market/open-interest` |
| Open interest (1d — yesterday close) | `/futures/data/openInterestHist` | `/v5/market/open-interest?intervalTime=1d` |

### Global Data (fetched once per run, shared across all records)

| Metric | Source |
| :--- | :--- |
| `fear_greed_index` | Alternative.me Fear & Greed `/fng/` |
| `btc_dominance` | CoinGecko `/global` → `data.market_cap_percentage.btc` |

### Stablecoins: USDT and USDC

- **Spot price + volume** come from **Coinbase Exchange USD pairs** (`USDT-USD`, `USDC-USD`) because Binance/Bybit lack direct USD stablecoin pairs. `mark_price` reflects the real USD price (typically ~0.9990–1.0010), never a hardcoded peg.
- **Funding rate + open interest** come from the **`USDCUSDT` perpetual contract** on Binance/Bybit — the only listed stablecoin-vs-stablecoin derivatives market. USDT and USDC therefore share identical funding/OI values; only `mark_price` and `volume_24h_usd` differ.
- If an exchange has no `USDCUSDT` perp available, that exchange's stablecoin record still produces with `funding_rate = null` and `open_interest = null` (spot data survives).

**Fallback for stablecoin spot:** if Coinbase fails, CoinGecko `/simple/price` (`tether`, `usd-coin`) is used. Peg `1.00000000` is only emitted when every source fails (network-degraded mode).

---

## 📦 Datasets

### Direct Endpoints

| File | Format | Raw URL | Best For |
| :--- | :--- | :--- | :--- |
| `data/market.json` | Pretty JSON | [`raw.githubusercontent.com/bolgac/crypto-funding-rates-archive/main/data/market.json`](https://raw.githubusercontent.com/bolgac/crypto-funding-rates-archive/main/data/market.json) | Humans, inspection, diffing |
| `data/market.min.json` | Minified JSON | [`…/data/market.min.json`](https://raw.githubusercontent.com/bolgac/crypto-funding-rates-archive/main/data/market.min.json) | Fast downloads, lightweight clients |
| `data/market.csv` | CSV | [`…/data/market.csv`](https://raw.githubusercontent.com/bolgac/crypto-funding-rates-archive/main/data/market.csv) | Spreadsheets, pandas, SQL/BI import |
| `schemas/market.schema.json` | JSON Schema (2020-12) | [`…/schemas/market.schema.json`](https://raw.githubusercontent.com/bolgac/crypto-funding-rates-archive/main/schemas/market.schema.json) | Validation, type checking |

### Tracked Assets

Each asset is recorded **twice per granularity** — once from Binance, once from Bybit (44 records per snapshot: 11 assets × 2 exchanges × 2 granularities).

| Asset | JSON `symbol` | Data available |
| :--- | :--- | :--- |
| `BTC` | `BTCUSDT` | mark price, funding rate + 8h %, 24h volume, open interest, sentiment, BTC dominance |
| `ETH` | `ETHUSDT` | same |
| `SOL` | `SOLUSDT` | same |
| `XRP` | `XRPUSDT` | same |
| `BNB` | `BNBUSDT` | same |
| `DOGE` | `DOGEUSDT` | same |
| `SUI` | `SUIUSDT` | same |
| `AVAX` | `AVAXUSDT` | same |
| `LINK` | `LINKUSDT` | same |
| `USDT` | `USDT` | mark price (Coinbase USD), 24h volume, funding rate + 8h % (USDCUSDT perp), open interest, sentiment, BTC dominance |
| `USDC` | `USDC` | mark price (Coinbase USD), 24h volume, funding rate + 8h % (USDCUSDT perp), open interest, sentiment, BTC dominance |

---

## 📐 Schema

Envelope (`schema_version: "1.2.0"`):

```json
{
  "schema_version": "1.2.0",
  "generated_at": "2026-12-05T20:14:53Z",
  "records": [
    /* ... */
  ]
}
```

Each record:

| Field | Type | Nullable | Description | Example |
| :--- | :--- | :--- | :--- | :--- |
| `timestamp` | ISO-8601 UTC string | no | Snapshot time (`1h` = start of hour, `1d` = midnight UTC) | `"2026-12-05T20:00:00Z"` |
| `granularity` | enum (`"1h"`, `"1d"`) | no | Snapshot interval | `"1h"` |
| `exchange` | string | no | Exchange label + auxiliary sources, `+`-joined | `"binance+binance-futures+binance-oi+coingecko+alternative.me"` |
| `symbol` | string | no | Symbol (`BTCUSDT`, `USDT`, `USDC`, …) | `"BTCUSDT"` |
| `funding_rate` | decimal string | yes | Raw funding rate per settlement (`1h`) or yesterday's 24h sum (`1d`). `null` when unavailable | `"0.00010000"` |
| `funding_rate_8h_pct` | decimal string | yes | 8-hour-equivalent percent, 8 decimals, `ROUND_HALF_UP` | `"0.01000000"` |
| `mark_price` | decimal string | yes | Mark/spot price in USD (8 decimals) | `"98500.12345678"` |
| `volume_24h_usd` | decimal string | yes | 24h volume in USD (2 decimals) | `"30001234567.89"` |
| `open_interest` | decimal string | yes | Open interest in USD (2 decimals) | `"1523456789.00"` |
| `fear_greed_index` | integer (0–100) \| null | yes | Alternative.me Fear & Greed index | `62` |
| `btc_dominance` | decimal string | yes | BTC market cap dominance % (4 decimals) | `"52.3400"` |

Notes:
- All decimal values are strings (not JSON numbers) to preserve exact precision — parse with `decimal.Decimal` in Python or `BigInt`/bignumber in JS.
- `null` in JSON is `""` (empty string) in CSV.
- `funding_rate_8h_pct` is already normalized — do not multiply it again. Formula: `raw_rate × (8 / source_period_hours) × 100`, where `source_period_hours` is the funding interval (from exchange metadata) for `1h` records, and `24` for `1d` records (since `funding_rate` is yesterday's 24h sum).
- Every `symbol × granularity` appears twice — once with `exchange` starting with `binance`, once with `bybit`.

### Example Record

```json
{
  "timestamp": "2026-12-05T20:00:00Z",
  "granularity": "1h",
  "exchange": "binance+binance-futures+binance-spot+binance-oi+coingecko+alternative.me",
  "symbol": "BTCUSDT",
  "funding_rate": "0.00010000",
  "funding_rate_8h_pct": "0.01000000",
  "mark_price": "98500.12345678",
  "volume_24h_usd": "30001234567.89",
  "open_interest": "1523456789.00",
  "fear_greed_index": 62,
  "btc_dominance": "52.3400"
}
```

---

## 🚀 Quickstart

### Python (standard library only)

```python
import json
import urllib.request

URL = "https://raw.githubusercontent.com/bolgac/crypto-funding-rates-archive/main/data/market.json"

with urllib.request.urlopen(URL, timeout=30) as resp:
    payload = json.loads(resp.read().decode("utf-8"))

DERIVATIVES = {
    "BTCUSDT", "ETHUSDT", "SOLUSDT", "XRPUSDT", "BNBUSDT",
    "DOGEUSDT", "SUIUSDT", "AVAXUSDT", "LINKUSDT",
}

for row in payload["records"]:
    if row["granularity"] == "1h" and row["symbol"] in DERIVATIVES:
        print(
            f"{row['timestamp']} | {row['symbol']:10s} | "
            f"{row['exchange'].split('+')[0]:7s} | "
            f"mark=${row['mark_price']} | "
            f"8h_fund={row['funding_rate_8h_pct']}% | "
            f"oi=${row['open_interest']}"
        )
```

### JavaScript / Node.js 18+ (`fetch`)

```javascript
const URL = "https://raw.githubusercontent.com/bolgac/crypto-funding-rates-archive/main/data/market.json";
const res = await fetch(URL);
const data = await res.json();

const derivatives = new Set([
  "BTCUSDT", "ETHUSDT", "SOLUSDT", "XRPUSDT", "BNBUSDT",
  "DOGEUSDT", "SUIUSDT", "AVAXUSDT", "LINKUSDT",
]);

console.table(
  data.records
    .filter(
      (r) => r.granularity === "1h" && derivatives.has(r.symbol)
    )
    .map(({ symbol, exchange, mark_price, funding_rate_8h_pct, open_interest }) => ({
      symbol,
      exchange: exchange.split("+")[0],
      mark_price,
      funding_rate_8h_pct,
      open_interest,
    }))
);
```

### cURL + jq

Cross-exchange funding spread for one symbol (`1h`):

```bash
curl -sS https://raw.githubusercontent.com/bolgac/crypto-funding-rates-archive/main/data/market.json \
  | jq -r '
      .records[]
      | select(.granularity == "1h" and .symbol == "BTCUSDT")
      | [.timestamp, (.exchange | split("+")[0]), .mark_price, .funding_rate_8h_pct, .open_interest]
      | @tsv
    ' \
  | column -t -s $'\t'
```

Sample output:

```text
2026-12-05T20:00:00Z  binance  98500.12345678  0.01000000  1523456789.00
2026-12-05T20:00:00Z  bybit    98501.45789012  0.01020000  1510234567.89
```

Full table of `1h` derivatives with funding rates:

```bash
curl -sS https://raw.githubusercontent.com/bolgac/crypto-funding-rates-archive/main/data/market.json \
  | jq -r '
      (.records[0] | ["timestamp", "symbol", "exchange", "mark_price", "funding_rate_8h_pct", "open_interest"]),
      (.records[]
       | select(.granularity == "1h")
       | [.timestamp, .symbol, (.exchange | split("+")[0]), .mark_price, .funding_rate_8h_pct, .open_interest])
      | @csv
    ' \
  | column -t -s ',' | head -20
```

Compare yesterday's daily funding vs current hourly (`BTC`):

```bash
curl -sS https://raw.githubusercontent.com/bolgac/crypto-funding-rates-archive/main/data/market.json \
  | jq '
      .records[]
      | select(.symbol == "BTCUSDT" and (.exchange | startswith("binance")))
      | {granularity, timestamp, funding_rate, funding_rate_8h_pct, mark_price}
    '
```

Extract just `fear_greed_index` and `btc_dominance` (shared across all `1h` records):

```bash
curl -sS https://raw.githubusercontent.com/bolgac/crypto-funding-rates-archive/main/data/market.json \
  | jq -r '.records[0] | "fear_greed=\(.fear_greed_index), btc_dominance=\(.btc_dominance)%"'
```
---

## 🛠️ Standalone Fetcher CLI

This repository contains no server, database, `.env`, scheduler, or automatic git push logic — just a self-contained CLI built with the Python standard library so you can fetch and normalize snapshots on your own machine or in CI.

```bash
git clone https://github.com/bolgac/crypto-funding-rates-archive.git
cd crypto-funding-rates-archive
python -m venv .venv
source .venv/bin/activate
pip install -e .

# Fetch hourly + daily snapshots (default: both) into data/
crypto-archive --granularity both --output data/

# Fetch only hourly
crypto-archive --granularity 1h --output data/

# JSON only
crypto-archive --granularity 1h --format json --output data/
```

Without installing:

```bash
PYTHONPATH=src python -m crypto_archive --granularity both --output data/
```

Each run produces 44 records (`11 symbols × 2 exchanges × 2 granularities`):
- 18 futures records from Binance (`9 symbols × 2 granularities`)
- 18 futures records from Bybit
- 4 stablecoin records from Binance (`USDT/USDC × 2 granularities`)
- 4 stablecoin records from Bybit

### Running Tests

```bash
pip install -e ".[dev]"
pytest -q
```

---

## 💖 Support & Donations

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

> ⚠️ Always double-check the network before sending. Sending funds on an unsupported network can result in permanent loss.

Sponsors (with permission) may be listed in project updates or release notes.

---

## 🤝 Contributing

Found a data discrepancy, an endpoint issue, or want to improve parsing/validation?

1. **[Open an Issue](https://github.com/bolgac/ai-llm-pricing-tracker/issues/new)** including `timestamp`, `symbol`, `exchange`, `granularity`, and the observed vs. expected values.
2. **Or [open a PR](https://github.com/bolgac/ai-llm-pricing-tracker/pulls)** with clean, tested changes that pass schema validation and unit tests.
3. For new data sources, new symbols (add to `assets.py`), or schema changes, please **[open an Issue](https://github.com/bolgac/ai-llm-pricing-tracker/issues/new)** first so we can discuss format and source reliability.

All contributors are expected to follow the **[Contributor Covenant](https://www.contributor-covenant.org/)**.

---

## 📄 License

**[MIT](LICENSE)** © [bolgac](https://github.com/bolgac).  
Published datasets and code in this repository are available under the MIT License.

---
<p align="center">
  <sub>Built by <strong>ByteArch</strong> · bolgac</sub>
</p>
