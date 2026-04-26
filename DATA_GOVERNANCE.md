# Data Governance


## What's in the database

The project stores four main datasets in PostgreSQL:

- stock prices for 12 ASX names
- macro indicators
- RBA cash rate changes
- a small manually maintained event table

## Sources

| Dataset | Source | Format | Notes |
|---|---|---|---|
| ASX stock prices | Investing.com historical exports | CSV | Downloaded manually, cleaned in Python |
| Macro indicators | Investing.com historical exports | CSV | Downloaded manually, cleaned in Python |
| RBA cash rate | Reserve Bank of Australia | Excel | Parsed from the RBA spreadsheet |
| Event calendar | Manual | SQL | Inserted with `sql/insert_events.sql` |

## Tables

### `stock_prices`

Main price table for the selected ASX stocks.

| Column | Type | Description |
|---|---|---|
| `id` | `SERIAL` | Primary key |
| `ticker` | `VARCHAR(20)` | ASX ticker, e.g. `BHP.AX` |
| `sector` | `VARCHAR(50)` | Sector label used in the analysis |
| `date` | `DATE` | Trading date |
| `open` | `NUMERIC(12,4)` | Open price |
| `high` | `NUMERIC(12,4)` | High price |
| `low` | `NUMERIC(12,4)` | Low price |
| `close` | `NUMERIC(12,4)` | Close price |
| `volume` | `BIGINT` | Trading volume |

Basic rules:

- unique on `ticker, date`
- rows without `close` are dropped
- data before `2020-01-01` is ignored

### `macro_indicators`

Macro and market series used in the notebook.

| Column | Type | Description |
|---|---|---|
| `id` | `SERIAL` | Primary key |
| `indicator` | `VARCHAR(50)` | Series name, e.g. `asx200`, `audusd` |
| `date` | `DATE` | Observation date |
| `close` | `NUMERIC(12,4)` | Closing level/value |
| `currency` | `VARCHAR(10)` | Currency/unit label |

Basic rules:

- unique on `indicator, date`
- data before `2020-01-01` is ignored
- numeric fields are parsed from raw CSV text

### `rba_cash_rate`

Reference table for cash rate levels.

| Column | Type | Description |
|---|---|---|
| `id` | `SERIAL` | Primary key |
| `date` | `DATE` | Effective date |
| `rate` | `NUMERIC(6,4)` | Cash rate target |

Basic rules:

- unique on `date`
- repeated consecutive rate values are removed during load

### `events`

Reference table for the event-study sections.

| Column | Type | Description |
|---|---|---|
| `id` | `SERIAL` | Primary key |
| `event_date` | `DATE` | Event date |
| `event_name` | `VARCHAR(200)` | Event label |
| `category` | `VARCHAR(50)` | Event category |
| `description` | `TEXT` | Short note |

Basic rules:

- maintained manually
- event names should stay stable because notebook labels depend on them

## Views

Defined in [sql/analysis_views.sql](sql/analysis_views.sql):

- `v_daily_returns`: daily percentage return by ticker
- `v_rolling_volatility`: 30-day annualized rolling volatility by ticker
- `v_sector_performance`: cross-ticker average daily return by sector and date
- `v_cumulative_returns`: per-ticker cumulative return (EXP-SUM-LN compound) from start of sample
- `v_sector_cumulative`: sector-level cumulative return — average of per-ticker compounds
- `v_sector_volatility`: sector-level 30-day rolling volatility — average of per-ticker
- `v_macro_normalized`: macro indicators rebased to 100 at each indicator's earliest available date
- `v_event_response`: event-study window (T-5 to T+20 trading days) per (event, ticker), rebased to T-5

## Data flow

1. Raw files sit under `data/`
2. [pipeline/load_csv.py](pipeline/load_csv.py) and [pipeline/load_rba.py](pipeline/load_rba.py) clean and load them
3. Base tables are created with [sql/create_tables.sql](sql/create_tables.sql)
4. Views are created with [sql/analysis_views.sql](sql/analysis_views.sql)
5. The notebook and dashboard read from those tables and views

## Checks I want to keep doing

Already handled in the pipeline:

- comma-separated numbers are cleaned
- volume values like `K` and `M` are converted to integers
- rows with missing `close` are excluded
- duplicate business keys are blocked with `ON CONFLICT DO NOTHING`
- duplicate consecutive RBA rate values are removed

Still worth checking after each refresh:

- row counts by ticker and indicator
- latest date loaded for each source
- duplicate `ticker, date` and `indicator, date` combinations
- nulls in key numeric columns
- event names and dates after manual edits

## Refresh order

See [WORKFLOW.md](WORKFLOW.md#refresh-order) for the end-to-end refresh sequence.

## Data redistribution

Raw source files are **not included in this repository**:

- Stock and macro CSVs are bulk-downloaded from Investing.com.
- The RBA cash rate spreadsheet is freely available from the RBA website but kept out of the repo for consistency.

To reproduce the pipeline locally, download the source files to `data/stocks/`, `data/macro/`, and `data/rba_cash_rate.xlsx` following the naming conventions expected by [pipeline/load_csv.py](pipeline/load_csv.py) and [pipeline/load_rba.py](pipeline/load_rba.py).

## Current limits

- source collection is manual
- the event table is manual too
- refreshes are not versioned
- corporate actions and vendor methodology changes are not independently checked
