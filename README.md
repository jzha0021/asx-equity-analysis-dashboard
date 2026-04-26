# ASX Equity Analysis Dashboard

![Python](https://img.shields.io/badge/Python-3.11-blue)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-14-336791)
![Power BI](https://img.shields.io/badge/Power%20BI-Dashboard-F2C811)
![Status](https://img.shields.io/badge/Status-Complete-brightgreen)

Analysis of 12 ASX stocks across four sectors (mining, banking, retail, tech) over 2020–2026: COVID, low-rate era, RBA tightening, post-cut.

Pipeline: raw CSV → PostgreSQL → SQL views → Python statistical notebook + Power BI dashboard.

---

## Problem Statement

Three questions about Australian equity behaviour from 2020 to 2026:

- Did the RBA's 2022–2025 tightening cycle significantly change stock volatility?
- How did sectors respond around key macro events (COVID, rate hikes, Russia–Ukraine, Iran War)?
- How do ASX sectors behave across different rate regimes, both in returns and in market beta?

---

## Key Findings

- **Volatility fell during tightening rather than rising.** Brown-Forsythe tests on daily returns show significant variance changes for 6 of 12 stocks at p < 0.05. All three mining names had the largest annualized volatility drops: BHP −5.9pp, RIO −6.1pp, FMG −7.1pp. This likely reflects an elevated low-rate baseline normalizing after COVID aftershocks, early Russia-Ukraine stress, and inflation uncertainty, rather than rate hikes directly reducing risk.

- **The first RBA rate hike hit growth and discretionary names hardest.** In the event window around the first hike, JBH fell −29%, REA −24%, and XRO −23%. Mining was the most resilient at roughly −11% average drawdown, while banking also sold off materially at around −21%.

- **Tech was the weakest group in the event windows.** WTC had the worst average drawdown (−20.5%), while XRO and REA were also among the weaker names. Mining was more stable on average, with ticker-level average drawdowns clustered around −12%, though the Iran War window was mixed across BHP, RIO, and FMG.

- **Banking was the most consistent sector across rate regimes.** It was the only sector positive in all three periods: low-rate (+41%), tightening (+38%), and post-cut (+16%).

- **Tech was the clear upside outlier during tightening.** The sector rallied +138% during the RBA hike cycle as the 2023–2024 global tech and growth re-rating outweighed rate headwinds. Post-cut, the same high-beta profile reversed sharply (−52%), with part of that window also affected by the 2026 Iran War shock.

- **Rolling beta helps explain why sectors behaved differently.** Banking and retail stayed closer to defensive/market-like territory, mostly between 0.5 and 1.2. Tech beta appears more valuation-sensitive, while mining beta is more tied to commodity cycles; FMG consistently ran higher beta than BHP and RIO, consistent with its more concentrated iron ore exposure.

A few caveats: the sample is small (3 stocks per sector, all large-cap ASX names), returns are raw rather than benchmark-adjusted, and event/regime windows overlap with other macro forces. I treat the results as descriptive, not causal.

---

## Dashboard (Power BI)

Four-page dashboard covering sector returns, volatility regimes, macro relationships, and event studies.

| Page | Focus |
|---|---|
| 1. Sector Overview | Cumulative return by sector, RBA rate overlay, regime bands |
| 2. Volatility & Risk | 30-day rolling volatility by ticker, pre/post-hike comparison |
| 3. Macro Sensitivity | Indexed macro series (ASX 200, AUD/USD, gold, US 10Y) vs sector returns |
| 4. Event Response | Cumulative return around COVID, first rate hike, Russia–Ukraine, Iran War |

![Page 1: Sector Overview](outputs/dashboard/page1.png)
![Page 2: Volatility & Risk](outputs/dashboard/page2.png)
![Page 3: Macro Sensitivity](outputs/dashboard/page3.png)
![Page 4: Event Response](outputs/dashboard/page4.png)

---

## Statistical Analysis

Notebook: [`notebooks/analysis.ipynb`](notebooks/analysis.ipynb)

**Regime performance.** Cumulative return per sector across three RBA-defined regimes.

![Regime performance](outputs/regime_performance.png)

**Rolling beta vs ASX200.** 90-day rolling beta, 21-day smoothed.

![Rolling beta](outputs/rolling_beta.png)

**Max drawdown by event.** Worst peak-to-trough loss in the 30-day window after each shock.

![Drawdown heatmap](outputs/drawdown_heatmap.png)

---

## Methodology

| Technique | Detail |
|---|---|
| Volatility regime test | Brown-Forsythe (Levene's test with median centering) on daily returns, low-rate era (Nov 2020 – May 2022) vs tightening cycle (May 2022 – Feb 2025). Tests variance equality directly on the underlying returns. Median-centered version is robust to the fat tails of equity returns. |
| Rolling beta | 90-day OLS of stock return on ASX200 return, 21-day moving-average smoothed |
| Event study | Cumulative return from T−5 to T+20 trading days, baseline = T−5, four events (COVID, first RBA hike, Russia–Ukraine, Iran War) |
| Drawdown | Max peak-to-trough loss within 30 trading days following event date |
| Regime framework | Three periods split by RBA policy: low-rate (Nov 2020 – May 2022), tightening (May 2022 – Feb 2025), post-cut (Feb 2025 onwards). The Mar–Nov 2020 COVID emergency-cut window is covered separately via the event study, not regime analysis. |

---

## Dataset

| | |
|---|---|
| **Universe** | 12 ASX stocks: BHP, RIO, FMG / CBA, WBC, ANZ / WES, WOW, JBH / XRO, WTC, REA |
| **Sectors** | Mining, Banking, Retail, Tech (3 stocks each) |
| **Period** | 2020-01-02 to 2026-04-17 |
| **Macro series** | ASX200, AUD/USD, gold, US 10-year yield |
| **Reference** | RBA cash rate changes, manually maintained event calendar |
| **Storage** | PostgreSQL (`stock_prices`, `macro_indicators`, `rba_cash_rate`, `events`) |

Full schema and source detail in [DATA_GOVERNANCE.md](DATA_GOVERNANCE.md).

> **Note:** Raw data files are not included in this repository due to Investing.com's redistribution terms. See [DATA_GOVERNANCE.md § Data redistribution](DATA_GOVERNANCE.md#data-redistribution) for how to obtain them.

---

## Tech Stack

- **Pipeline:** Python, pandas, SQLAlchemy
- **Database:** PostgreSQL 14
- **Analysis:** scipy, matplotlib, seaborn
- **Dashboard:** Power BI Desktop (DAX measures)
- **Sources:** [investing.com](https://www.investing.com), [RBA cash rate](https://www.rba.gov.au/statistics/cash-rate/)

---

## Project Structure

```
asx_analysis/
├── config.py                  # DB connection, STOCKS dict, RBA file path
├── pipeline/
│   ├── load_csv.py            # Stock + macro CSV → PostgreSQL
│   └── load_rba.py            # RBA Excel → PostgreSQL
├── sql/
│   ├── create_tables.sql      # DDL for base tables
│   ├── insert_events.sql      # Event calendar seed
│   └── analysis_views.sql     # 8 analysis views (returns, volatility, sector, event response)
├── notebooks/
│   └── analysis.ipynb         # 4-section statistical analysis
├── outputs/                   # Notebook charts + dashboard screenshots
├── asx_analysis.pbix          # Power BI source file
├── DATA_GOVERNANCE.md
└── WORKFLOW.md
```

---

## Reproducing Locally

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Set PostgreSQL credentials
cp .env.example .env
# edit .env with your DB details

# 3. Create tables and load data
psql -d asx_analysis -f sql/create_tables.sql
python -m pipeline.load_csv
python -m pipeline.load_rba
psql -d asx_analysis -f sql/insert_events.sql
psql -d asx_analysis -f sql/analysis_views.sql

# 4. Run analysis
jupyter notebook notebooks/analysis.ipynb
```

Full refresh order and data governance detail in [WORKFLOW.md](WORKFLOW.md).

---

## Documentation

- [DATA_GOVERNANCE.md](DATA_GOVERNANCE.md): tables, schema, sources, quality checks
- [WORKFLOW.md](WORKFLOW.md): pipeline and refresh procedure

---

## Source Files

The Power BI source file [`asx_analysis.pbix`](asx_analysis.pbix) is included in this repo. GitHub does not render `.pbix` inline; download and open with [Power BI Desktop](https://powerbi.microsoft.com/desktop/) to inspect measures, visuals, and data model.
