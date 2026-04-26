import pandas as pd
from sqlalchemy import text

from config import get_engine, RBA_FILE


def load_rba(filepath, engine):
    # RBA Excel: sheet='Data', data from row 11, col 0=date col 1=cash rate target
    df = pd.read_excel(filepath, sheet_name='Data', header=None)

    df = df.iloc[11:, [0, 1]].copy()
    df.columns = ['date', 'rate']

    df['date'] = pd.to_datetime(df['date'], errors='coerce')
    df['rate'] = pd.to_numeric(df['rate'], errors='coerce')
    df = df.dropna(subset=['date', 'rate'])

    df = df[df['rate'] != df['rate'].shift(1)]
    df['date'] = df['date'].dt.date

    rows = df.to_dict(orient='records')
    with engine.connect() as conn:
        conn.execute(text("""
            INSERT INTO rba_cash_rate (date, rate)
            VALUES (:date, :rate)
            ON CONFLICT (date) DO NOTHING
        """), rows)
        conn.commit()

    recent = df[df['date'] >= pd.Timestamp('2020-01-01').date()]
    print(f'{len(rows)} rate change records written ({len(recent)} since 2020).')
    print(f'Rate range: {df["rate"].min()}% to {df["rate"].max()}%')
    print('\nRate changes since 2020:')
    print(recent.to_string(index=False))


if __name__ == '__main__':
    engine = get_engine()
    load_rba(RBA_FILE, engine)
    print('Done.')