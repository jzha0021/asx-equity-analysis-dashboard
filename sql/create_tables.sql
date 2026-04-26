-- Drop existing tables if needed (clean start)
DROP TABLE IF EXISTS stock_prices;
DROP TABLE IF EXISTS macro_indicators;
DROP TABLE IF EXISTS rba_cash_rate;
DROP TABLE IF EXISTS events;

-- Stock prices (12 ASX stocks)
CREATE TABLE stock_prices (
    id          SERIAL PRIMARY KEY,
    ticker      VARCHAR(20)  NOT NULL,
    sector      VARCHAR(50)  NOT NULL,
    date        DATE         NOT NULL,
    open        NUMERIC(12,4),
    high        NUMERIC(12,4),
    low         NUMERIC(12,4),
    close       NUMERIC(12,4),
    volume      BIGINT,
    UNIQUE (ticker, date)
);

-- Macro indicators (ASX200, AUDUSD, Gold, Iron Ore, US10Y)
CREATE TABLE macro_indicators (
    id          SERIAL PRIMARY KEY,
    indicator   VARCHAR(50)  NOT NULL,
    date        DATE         NOT NULL,
    close       NUMERIC(12,4),
    currency    VARCHAR(10),
    UNIQUE (indicator, date)
);

-- RBA cash rate (loaded from CSV separately)
CREATE TABLE rba_cash_rate (
    id          SERIAL PRIMARY KEY,
    date        DATE         NOT NULL UNIQUE,
    rate        NUMERIC(6,4) NOT NULL
);

-- Events for event study
CREATE TABLE events (
    id          SERIAL PRIMARY KEY,
    event_date  DATE         NOT NULL,
    event_name  VARCHAR(200) NOT NULL,
    category    VARCHAR(50),
    description TEXT
);