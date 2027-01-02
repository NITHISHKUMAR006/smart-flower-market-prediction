# Historical data quality

The forecasting service expects meaningful daily observations for each flower and
market. Keep the source and unit consistent across a series.

## Required columns

| Column | Meaning | Example |
| --- | --- | --- |
| `date` | Observation date | `2026-01-01` |
| `flower` | Flower name | `Jasmine` |
| `market` | Market name | `Salem` |
| `modal_price` | Positive numeric modal price | `120.00` |

Optional columns are `unit`, `min_price`, `max_price`, `arrivals_kg`, and
`source`. An example CSV row is:

```csv
date,flower,market,unit,min_price,max_price,modal_price,arrivals_kg,source
2026-01-01,Jasmine,Salem,INR/kg,100,140,120,250,Verified market bulletin
```

## Cleaning rules

- Invalid dates, missing labels, non-numeric prices, non-positive modal prices,
  and infinite modal prices are excluded. Infinite values in optional numeric
  fields are converted to missing values before aggregation.
- Duplicate flower/market/date observations are consolidated using the median
  modal price.
- Optional numeric columns are parsed as numbers; non-finite values remain missing.
- Optional minimum and maximum prices must be positive. A row with a minimum
  above its maximum has both range values cleared.
- Arrival quantities must be zero or positive; negative values are treated as missing.
- Keep price units consistent within a flower/market series.
- Preserve a source name or URL for traceability where licensing permits.
- Do not treat demo or illustrative values as verified market observations.

## Forecast limitations

The current baseline uses lagged prices and calendar features. It requires at
least 45 observations for the selected flower and market and evaluates a
chronological holdout. A low holdout MAE does not guarantee future accuracy.
Validate against a seasonal-naive baseline and multiple rolling-origin splits
before operational use.

The evidence retriever finds similar historical calendar patterns. It is not
embedding-based document RAG and does not establish causality. The optional LLM
explains the supplied forecast and evidence; it does not compute prices.
