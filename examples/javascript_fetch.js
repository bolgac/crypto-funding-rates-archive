const URL = "https://raw.githubusercontent.com/bolgac/crypto-funding-rates-archive/main/data/market.json";
const res = await fetch(URL);
const data = await res.json();

const assets = new Set([
  "BTCUSDT", "ETHUSDT", "SOLUSDT", "XRPUSDT", "BNBUSDT",
  "DOGEUSDT", "SUIUSDT", "AVAXUSDT", "LINKUSDT", "LTCUSDT",
  "MATICUSDT", "DOTUSDT", "ADAUSDT",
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