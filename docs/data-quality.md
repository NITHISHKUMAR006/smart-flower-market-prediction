# Historical data quality

The forecasting service expects one meaningful daily observation per flower and market.

## Required columns

| Column | Meaning |
| --- | --- |
| `date` | Observation date in a parseable date format |
| `flower` | Flower name; whitespace is trimmed |
| `market` | Market name; whitespace is trimmed |
| `modal_price` | Positive numeric modal price |

Optional columns include `unit`, `min_price`, `max_price`, `arrivals_kg`, and `source`.

## Cleaning rules

- Invalid dates, missing labels, non-numeric prices and non-positive modal prices are excluded.
- Duplicate flower/market/date observations are consolidated using the median modal price.
- Optional numeric columns are parsed as numbers; unavailable values remain missing.
- Keep price units consistent within a flower/market series.
- Preserve a source name or URL for traceability where licensing permits.

## Forecast limitations

The current baseline uses lagged prices and calendar features. It requires at least 45 observations for the selected flower and market and evaluates a chronological holdout. A low holdout MAE does not guarantee future accuracy. Validate against a seasonal-naive baseline and multiple rolling-origin splits before operational use.

The evidence retriever finds similar historical calendar patterns. It is not embedding-based document RAG and does not establish causality. The optional LLM explains the supplied forecast and evidence; it does not compute prices.
