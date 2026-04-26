# Workflow

This is the basic flow of the project from raw files to final outputs.

## Overview

```text
Raw files
  |- data/stocks/*.csv
  |- data/macro/*.csv
  |- data/rba_cash_rate.xlsx
  v
Python loaders
  |- pipeline/load_csv.py
  |- pipeline/load_rba.py
  v
PostgreSQL tables
  |- stock_prices
  |- macro_indicators
  |- rba_cash_rate
  |- events
  v
SQL views (8 in analysis_views.sql)
  |- v_daily_returns
  |- v_rolling_volatility
  |- v_sector_performance
  |- v_cumulative_returns
  |- v_sector_cumulative
  |- v_sector_volatility
  |- v_macro_normalized
  |- v_event_response
  v
Analysis outputs
  |- notebooks/analysis.ipynb
  |- outputs/*.png
  |- Power BI dashboard
```

## Steps

### 1. Raw files

The project starts with:

- stock CSVs in `data/stocks/`
- macro CSVs in `data/macro/`
- the RBA Excel file in `data/`

### 2. Python loaders

[pipeline/load_csv.py](pipeline/load_csv.py)

- matches raw files to tickers and indicators
- standardizes column names
- parses dates and numeric values
- converts volume shorthand
- loads `stock_prices` and `macro_indicators`

[pipeline/load_rba.py](pipeline/load_rba.py)

- reads the RBA Excel file
- extracts date and rate columns
- removes repeated consecutive rate values
- loads `rba_cash_rate`

### 3. Base tables

[sql/create_tables.sql](sql/create_tables.sql) creates the main tables:

- `stock_prices`
- `macro_indicators`
- `rba_cash_rate`
- `events`

The event table itself is populated through [sql/insert_events.sql](sql/insert_events.sql).

### 4. SQL views

[sql/analysis_views.sql](sql/analysis_views.sql) builds the analysis layer (8 views):

- `v_daily_returns` — daily percentage return per ticker
- `v_rolling_volatility` — 30-day annualized rolling volatility per ticker
- `v_sector_performance` — sector-level daily return (cross-ticker average)
- `v_cumulative_returns` — per-ticker cumulative return from start of sample
- `v_sector_cumulative` — sector-level cumulative return (average of per-ticker compounds)
- `v_sector_volatility` — sector-level rolling volatility (average of per-ticker)
- `v_macro_normalized` — macro indicators rebased to 100 at earliest available date
- `v_event_response` — event-study cumulative return T-5 to T+20 per (event, ticker)

### 5. Analysis

`notebooks/analysis.ipynb` reads from the tables and views for:

- volatility regime comparison
- rolling beta analysis
- drawdown comparison
- event study analysis

### 6. Outputs

Final outputs currently go into:

- `outputs/`
- notebook charts
- the Power BI dashboard

## Refresh order

When I update the data, the usual order is:

1. Update raw files in `data/`
2. Create or confirm tables with [sql/create_tables.sql](sql/create_tables.sql)
3. Run [pipeline/load_csv.py](pipeline/load_csv.py)
4. Run [pipeline/load_rba.py](pipeline/load_rba.py)
5. Rebuild events with [sql/insert_events.sql](sql/insert_events.sql) if needed
6. Recreate views with [sql/analysis_views.sql](sql/analysis_views.sql)
7. Refresh notebook outputs and dashboard visuals
