-- v_daily_returns
CREATE OR REPLACE VIEW v_daily_returns AS
WITH cte AS (
    SELECT
        ticker,
        sector,
        date,
        close,
        LAG(close) OVER (
            PARTITION BY ticker
            ORDER BY date
        ) AS prev_close
    FROM stock_prices
)
SELECT
    ticker,
    sector,
    date,
    close,
    ROUND((close - prev_close) / prev_close * 100, 2) AS daily_return
FROM cte
WHERE prev_close IS NOT NULL;


-- v_rolling_volatility
CREATE OR REPLACE VIEW v_rolling_volatility AS
WITH cte AS (
    SELECT
        ticker,
        sector,
        date,
        daily_return,
        COUNT(*) OVER (
            PARTITION BY ticker
            ORDER BY date
            ROWS BETWEEN 29 PRECEDING AND CURRENT ROW
        ) AS window_size,
        STDDEV(daily_return) OVER (
            PARTITION BY ticker
            ORDER BY date
            ROWS BETWEEN 29 PRECEDING AND CURRENT ROW
        ) * SQRT(252) AS rolling_volatility
    FROM v_daily_returns
)
SELECT
    ticker,
    sector,
    date,
    daily_return,
    ROUND(rolling_volatility::numeric, 4) AS rolling_volatility
FROM cte
WHERE window_size = 30;


-- v_sector_performance
CREATE OR REPLACE VIEW v_sector_performance AS
SELECT
    sector,
    date,
    ROUND(AVG(daily_return), 4) AS avg_daily_return,
    COUNT(ticker)               AS stock_count
FROM v_daily_returns
GROUP BY sector, date;


-- v_cumulative_returns
CREATE OR REPLACE VIEW v_cumulative_returns AS
SELECT
    ticker,
    sector,
    date,
    ROUND(
        (EXP(SUM(LN(1 + daily_return / 100)) OVER (
            PARTITION BY ticker
            ORDER BY date
        )) - 1) * 100
    ::numeric, 2) AS cumulative_return
FROM v_daily_returns;


-- v_sector_cumulative
CREATE OR REPLACE VIEW v_sector_cumulative AS
SELECT
    sector,
    date,
    ROUND(AVG(cumulative_return)::numeric, 2) AS cumulative_return
FROM v_cumulative_returns
GROUP BY sector, date;


-- v_sector_volatility
CREATE OR REPLACE VIEW v_sector_volatility AS
SELECT
    sector,
    date,
    ROUND(AVG(rolling_volatility)::numeric, 4) AS avg_volatility
FROM v_rolling_volatility
GROUP BY sector, date;


-- v_macro_normalized
CREATE OR REPLACE VIEW v_macro_normalized AS
WITH base_close AS (
    SELECT DISTINCT ON (indicator)
        indicator,
        close AS base_close
    FROM macro_indicators
    ORDER BY indicator, date ASC
)
SELECT
    m.indicator,
    m.currency,
    m.date,
    m.close,
    ROUND((m.close / bc.base_close * 100)::numeric, 2) AS indexed_close
FROM macro_indicators m
JOIN base_close bc ON m.indicator = bc.indicator;


-- v_event_response
-- For each (event, ticker), aligns trading days to relative_day where T=0 is the
-- first trading day on/after the event_date. Returns cumulative return rebased to T-5.
CREATE OR REPLACE VIEW v_event_response AS
WITH event_window AS (
    SELECT
        e.id            AS event_id,
        e.event_name,
        e.event_date,
        e.category,
        sp.ticker,
        sp.sector,
        sp.date         AS trading_date,
        sp.close
    FROM events e
    JOIN stock_prices sp
      ON sp.date BETWEEN e.event_date - INTERVAL '20 days'
                     AND e.event_date + INTERVAL '40 days'
),
indexed AS (
    SELECT
        event_id, event_name, event_date, category,
        ticker, sector, trading_date, close,
        ROW_NUMBER() OVER (
            PARTITION BY event_id, ticker
            ORDER BY trading_date
        ) AS day_idx
    FROM event_window
),
event_day_anchor AS (
    SELECT
        event_id,
        ticker,
        MIN(day_idx) AS event_day_idx
    FROM indexed
    WHERE trading_date >= event_date
    GROUP BY event_id, ticker
),
relative_days AS (
    SELECT
        i.event_id,
        i.event_name,
        i.event_date,
        i.category,
        i.ticker,
        i.sector,
        i.trading_date,
        i.close,
        (i.day_idx - eda.event_day_idx) AS relative_day
    FROM indexed i
    JOIN event_day_anchor eda
      ON eda.event_id = i.event_id AND eda.ticker = i.ticker
    WHERE (i.day_idx - eda.event_day_idx) BETWEEN -5 AND 20
),
baseline AS (
    SELECT event_id, ticker, close AS baseline_close
    FROM relative_days
    WHERE relative_day = -5
)
SELECT
    rd.event_id,
    rd.event_name,
    rd.event_date,
    rd.category,
    rd.ticker,
    rd.sector,
    rd.trading_date,
    rd.relative_day,
    rd.close,
    ROUND(((rd.close / b.baseline_close - 1) * 100)::numeric, 2) AS cumulative_return
FROM relative_days rd
JOIN baseline b
  ON b.event_id = rd.event_id AND b.ticker = rd.ticker
ORDER BY rd.event_id, rd.ticker, rd.relative_day;
