from dotenv import load_dotenv
from sqlalchemy import create_engine
import os

load_dotenv()

DB_CONFIG = {
    'host':     os.getenv('DB_HOST'),
    'port':     os.getenv('DB_PORT'),
    'dbname':   os.getenv('DB_NAME'),
    'user':     os.getenv('DB_USER'),
    'password': os.getenv('DB_PASSWORD'),
}

DB_URL = (
    f"postgresql://{DB_CONFIG['user']}:{DB_CONFIG['password']}"
    f"@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['dbname']}"
)


RBA_FILE = 'data/rba_cash_rate.xlsx'

START_DATE = '2020-01-01'

STOCKS = {
    'mining':  ['BHP.AX', 'RIO.AX', 'FMG.AX'],
    'banking': ['CBA.AX', 'ANZ.AX', 'WBC.AX'],
    'retail':  ['WOW.AX', 'WES.AX', 'JBH.AX'],
    'tech':    ['WTC.AX', 'XRO.AX', 'REA.AX'],
}


def get_engine():
    return create_engine(DB_URL, pool_pre_ping=True)