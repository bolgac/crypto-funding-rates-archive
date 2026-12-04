curl -sS https://raw.githubusercontent.com/bolgac/crypto-funding-rates-archive/main/data/market.json \
  | jq -r '
      .records[]
      | select(.granularity == "1h" and .symbol == "BTCUSDT")
      | [.timestamp, (.exchange | split("+")[0]), .mark_price, .funding_rate_8h_pct, .open_interest]
      | @tsv
    ' \
  | column -t -s $'\t'