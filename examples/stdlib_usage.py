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