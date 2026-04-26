import pandas as pd
from sqlalchemy import text
from pathlib import Path

from config import STOCKS, START_DATE, get_engine


STOCK_FILES = {
    'BHP.AX': 'BHP_Group',
    'RIO.AX': 'Rio_Tinto',
    'FMG.AX': 'Fortescue',
    'CBA.AX': 'Commonwealth',
    'ANZ.AX': 'ANZ',
    'WBC.AX': 'Westpac',
    'WOW.AX': 'Woolworths',
    'WES.AX': 'Wesfarmers',
    'JBH.AX': 'JB',
    'WTC.AX': 'Wisetech',
    'XRO.AX': 'Xero',
    'REA.AX': 'Rea',
}

MACRO_FILES = {
    'audusd':   ('AUD',   'USD'),
    'gold':     ('Gold',      'USD'),
    'us10y':    ('10-Year',   'USD'),
    'asx200':   ('ASX_200',   'AUD'),
}

TICKER_SECTOR = {
    ticker: sector
    for sector, tickers in STOCKS.items()
    for ticker in tickers
}


def clean_number(series):
    return pd.to_numeric(
        series.astype(str).str.replace(',', '', regex=False),
        errors='coerce'
    )


def clean_volume(series):
    def parse_vol(v):
        v = str(v).strip().upper()
        if v in ('', 'NAN', '-'):
            return None
        if v.endswith('M'):
            return int(float(v[:-1]) * 1_000_000)
        if v.endswith('K'):
            return int(float(v[:-1]) * 1_000)
        try:
            return int(float(v))
        except:
            return None
    return series.apply(parse_vol)


def read_investing_csv(filepath):
    df = pd.read_csv(filepath)
    df.columns = df.columns.str.strip().str.replace('"', '')

    df = df.rename(columns={
        'Price': 'close',
        'Open':  'open',
        'High':  'high',
        'Low':   'low',
        'Vol.':  'volume',
    })

    df['date'] = pd.to_datetime(df['Date'], format='%m/%d/%Y').dt.date
    df = df.drop(columns=['Date', 'Change %'], errors='ignore')

    for col in ['close', 'open', 'high', 'low']:
        if col in df.columns:
            df[col] = clean_number(df[col])

    if 'volume' in df.columns:
        df['volume'] = clean_volume(df['volume'])

    df = df[df['date'] >= pd.Timestamp(START_DATE).date()]
    return df.dropna(subset=['close'])


def find_file(folder, keyword):
    keyword_clean = keyword.replace('_', ' ').lower()
    for f in Path(folder).glob('*.csv'):
        if keyword_clean in f.name.lower():
            return f
    return None


def load_stocks(engine, folder='data/stocks'):
    insert_sql = """
        INSERT INTO stock_prices (ticker, sector, date, open, high, low, close, volume)
        VALUES (:ticker, :sector, :date, :open, :high, :low, :close, :volume)
        ON CONFLICT (ticker, date) DO NOTHING
    """
    for ticker, keyword in STOCK_FILES.items():
        filepath = find_file(folder, keyword)
        if not filepath:
            print(f'  File not found for {ticker} (keyword: {keyword}), skipping.')
            continue

        print(f'Loading {ticker} from {filepath.name}...')
        df = read_investing_csv(filepath)
        df['ticker'] = ticker
        df['sector'] = TICKER_SECTOR[ticker]
        df = df[['ticker', 'sector', 'date', 'open', 'high', 'low', 'close', 'volume']]

        rows = df.to_dict(orient='records')
        with engine.connect() as conn:
            conn.execute(text(insert_sql), rows)
            conn.commit()
        print(f'  {len(rows)} records written.')


def load_macro(engine, folder='data/macro'):
    insert_sql = """
        INSERT INTO macro_indicators (indicator, date, close, currency)
        VALUES (:indicator, :date, :close, :currency)
        ON CONFLICT (indicator, date) DO NOTHING
    """
    for indicator, (keyword, currency) in MACRO_FILES.items():
        filepath = find_file(folder, keyword)
        if not filepath:
            print(f'  File not found for {indicator} (keyword: {keyword}), skipping.')
            continue

        print(f'Loading {indicator} from {filepath.name}...')
        df = read_investing_csv(filepath)
        df['indicator'] = indicator
        df['currency'] = currency
        df = df[['indicator', 'date', 'close', 'currency']]

        rows = df.to_dict(orient='records')
        with engine.connect() as conn:
            conn.execute(text(insert_sql), rows)
            conn.commit()
        print(f'  {len(rows)} records written.')


if __name__ == '__main__':
    engine = get_engine()

    print('=== Loading stock CSVs ===')
    load_stocks(engine)

    print('\n=== Loading macro CSVs ===')
    load_macro(engine)

    print('\nDone.')