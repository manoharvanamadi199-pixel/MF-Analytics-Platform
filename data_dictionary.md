# MF Analytics Platform – Data Dictionary

## 1. Project Overview

The MF Analytics Platform is a mutual fund analytics project developed as part of the Bluestock Fintech Capstone.

- **Project:** MF Analytics Platform
- **Database:** `bluestock_mf`
- **Database engines:** MySQL 8.0.46 and SQLite
- **SQLite database file:** `bluestock_mf.db`
- **Total database tables:** 12
- **Fund houses:** 10
- **Mutual fund schemes:** 40

The platform stores mutual fund information, NAV history, investor transactions, fund performance, AUM, SIP inflows, portfolio holdings and benchmark data.

## 2. Database Tables

### Dimension Tables

| Table | Description |
|---|---|
| dim_fund_house | Stores mutual fund company details |
| dim_fund | Stores mutual fund scheme information |
| dim_date | Stores calendar and date attributes |

### Fact Tables

| Table | Description |
|---|---|
| fact_nav | Stores historical NAV observations |
| fact_transactions | Stores investor transaction records |
| fact_performance | Stores mutual fund performance and risk metrics |
| fact_aum | Stores fund-house-level AUM data |
| fact_sip | Stores monthly SIP investment data |
| fact_category_inflows | Stores category-wise net inflows |
| fact_folio_count | Stores monthly investor folio counts |
| fact_holdings | Stores mutual fund portfolio holdings |
| fact_benchmark | Stores benchmark index values |

## 3. Detailed Table and Column Definitions

The following data types represent the SQLite schema.

### 3.1 dim_fund_house

**Purpose:** Stores unique mutual fund companies.

| Column | SQLite Type | Key | Description |
|---|---|---|---|
| fund_house_id | INTEGER | PK | Unique fund house identifier |
| fund_house | TEXT | UNIQUE | Mutual fund company name |

**Source:** `fund_master_cleaned.csv`

### 3.2 dim_fund

**Purpose:** Stores mutual fund scheme information.

| Column | SQLite Type | Key | Description |
|---|---|---|---|
| fund_id | INTEGER | PK | Unique scheme identifier |
| amfi_code | INTEGER | UNIQUE | AMFI scheme code |
| fund_house_id | INTEGER | FK | Reference to fund house |
| scheme_name | TEXT | | Mutual fund scheme name |
| category | TEXT | | Fund category |
| sub_category | TEXT | | Fund sub-category |
| plan | TEXT | | Regular or Direct plan |
| launch_date | TEXT | | Scheme launch date |
| benchmark | TEXT | | Scheme benchmark |
| expense_ratio_pct | NUMERIC | | Expense ratio percentage |
| exit_load_pct | NUMERIC | | Exit load percentage |
| min_sip_amount | NUMERIC | | Minimum SIP investment |
| min_lumpsum_amount | NUMERIC | | Minimum lumpsum investment |
| fund_manager | TEXT | | Fund manager name |
| risk_category | TEXT | | Scheme risk classification |
| sebi_category_code | TEXT | | SEBI category code |

**Source:** `fund_master_cleaned.csv`

### 3.3 dim_date

**Purpose:** Stores calendar information for analytical reporting.

| Column | SQLite Type | Key | Description |
|---|---|---|---|
| date_key | INTEGER | PK | Date identifier in YYYYMMDD format |
| full_date | TEXT | UNIQUE | Complete calendar date |
| year | INTEGER | | Calendar year |
| quarter | INTEGER | | Calendar quarter |
| month | INTEGER | | Month number |
| month_name | TEXT | | Month name |
| day | INTEGER | | Day of month |
| day_of_week | TEXT | | Day of week |

**Source:** Generated from unique dates in the source datasets.

### 3.4 fact_nav

**Purpose:** Stores historical Net Asset Value observations.

| Column | SQLite Type | Key | Description |
|---|---|---|---|
| nav_id | INTEGER | PK | Unique NAV record identifier |
| fund_id | INTEGER | FK | Reference to mutual fund |
| date_key | INTEGER | FK | Reference to date |
| nav | NUMERIC | | Net Asset Value per unit; must be positive |

**Source:** `nav_history_cleaned.csv`

### 3.5 fact_transactions

**Purpose:** Stores investor transaction details.

| Column | SQLite Type | Key | Description |
|---|---|---|---|
| transaction_id | INTEGER | PK | Unique transaction identifier |
| investor_id | TEXT | | Investor identifier |
| fund_id | INTEGER | FK | Reference to mutual fund |
| date_key | INTEGER | FK | Reference to transaction date |
| transaction_type | TEXT | | SIP, Lumpsum or Redemption |
| amount_inr | NUMERIC | | Transaction amount in INR |
| state | TEXT | | Investor state |
| city | TEXT | | Investor city |
| city_tier | TEXT | | City classification |
| age_group | TEXT | | Investor age group |
| gender | TEXT | | Investor gender field |
| annual_income_lakh | NUMERIC | | Annual income in lakh |
| payment_mode | TEXT | | Payment method |
| kyc_status | TEXT | | KYC verification status |

**Source:** `investor_transactions_cleaned.csv`

### 3.6 fact_performance

**Purpose:** Stores scheme-level performance and risk measurements.

| Column | SQLite Type | Key | Description |
|---|---|---|---|
| performance_id | INTEGER | PK | Unique performance record |
| fund_id | INTEGER | FK, UNIQUE | Reference to mutual fund |
| return_1yr_pct | NUMERIC | | One-year return percentage |
| return_3yr_pct | NUMERIC | | Three-year return percentage |
| return_5yr_pct | NUMERIC | | Five-year return percentage |
| benchmark_3yr_pct | NUMERIC | | Three-year benchmark return |
| alpha | NUMERIC | | Risk-adjusted excess return measure |
| beta | NUMERIC | | Market sensitivity |
| sharpe_ratio | NUMERIC | | Return per unit of total risk |
| sortino_ratio | NUMERIC | | Return per unit of downside risk |
| std_dev_ann_pct | NUMERIC | | Annualized standard deviation |
| max_drawdown_pct | NUMERIC | | Maximum peak-to-trough decline |
| aum_crore | NUMERIC | | Scheme AUM in crore |
| expense_ratio_pct | NUMERIC | | Expense ratio percentage |
| morningstar_rating | INTEGER | | Fund rating |
| risk_grade | TEXT | | Fund risk classification |
| anomaly_flag | INTEGER | | Data-quality anomaly indicator |
| anomaly_notes | TEXT | | Explanation of flagged anomaly |

**Source:** `scheme_performance_cleaned.csv`

### 3.7 fact_aum

**Purpose:** Stores fund-house-level assets under management.

| Column | SQLite Type | Key | Description |
|---|---|---|---|
| aum_id | INTEGER | PK | Unique AUM record identifier |
| fund_house_id | INTEGER | FK | Reference to fund house |
| date_key | INTEGER | FK | Reference to reporting date |
| aum_lakh_crore | NUMERIC | | AUM in lakh crore |
| aum_crore | NUMERIC | | AUM in crore |
| num_schemes | INTEGER | | Number of schemes |

**Source:** `aum_by_fund_house_cleaned.csv`

### 3.8 fact_sip

**Purpose:** Stores monthly systematic investment plan information.

| Column | SQLite Type | Key | Description |
|---|---|---|---|
| sip_id | INTEGER | PK | Unique SIP record identifier |
| date_key | INTEGER | FK, UNIQUE | Reference to reporting date |
| sip_inflow_crore | NUMERIC | | Monthly SIP inflow in crore |
| active_sip_accounts_crore | NUMERIC | | Active SIP accounts in crore |
| new_sip_accounts_lakh | NUMERIC | | New SIP accounts in lakh |
| sip_aum_lakh_crore | NUMERIC | | SIP AUM in lakh crore |
| yoy_growth_pct | NUMERIC | | Year-over-year growth percentage |

**Source:** `monthly_sip_cleaned.csv`

### 3.9 fact_category_inflows

**Purpose:** Stores category-wise monthly net inflows.

| Column | SQLite Type | Key | Description |
|---|---|---|---|
| category_inflow_id | INTEGER | PK | Unique category inflow identifier |
| date_key | INTEGER | FK | Reference to reporting date |
| category | TEXT | | Mutual fund category |
| net_inflow_crore | NUMERIC | | Net inflow in crore |

**Source:** `category_inflows_cleaned.csv`

### 3.10 fact_folio_count

**Purpose:** Stores monthly mutual fund folio statistics.

| Column | SQLite Type | Key | Description |
|---|---|---|---|
| folio_id | INTEGER | PK | Unique folio record identifier |
| date_key | INTEGER | FK, UNIQUE | Reference to reporting date |
| total_folios_crore | NUMERIC | | Total folios in crore |
| equity_folios_crore | NUMERIC | | Equity folios in crore |
| debt_folios_crore | NUMERIC | | Debt folios in crore |
| hybrid_folios_crore | NUMERIC | | Hybrid folios in crore |
| others_folios_crore | NUMERIC | | Other folios in crore |

**Source:** `industry_folio_count_cleaned.csv`

### 3.11 fact_holdings

**Purpose:** Stores individual mutual fund portfolio holdings.

| Column | SQLite Type | Key | Description |
|---|---|---|---|
| holding_id | INTEGER | PK | Unique holding record identifier |
| fund_id | INTEGER | FK | Reference to mutual fund |
| date_key | INTEGER | FK | Reference to portfolio date |
| stock_symbol | TEXT | | Stock exchange symbol |
| stock_name | TEXT | | Company or stock name |
| sector | TEXT | | Industry sector |
| weight_pct | NUMERIC | | Holding weight percentage |
| market_value_cr | NUMERIC | | Holding market value in crore |
| current_price_inr | NUMERIC | | Current stock price in INR |

**Source:** `portfolio_holdings_cleaned.csv`

### 3.12 fact_benchmark

**Purpose:** Stores benchmark index closing values.

| Column | SQLite Type | Key | Description |
|---|---|---|---|
| benchmark_id | INTEGER | PK | Unique benchmark record identifier |
| date_key | INTEGER | FK | Reference to observation date |
| index_name | TEXT | | Benchmark index name |
| close_value | NUMERIC | | Benchmark closing value; must be positive |

**Source:** `benchmark_indices_cleaned.csv`

## 4. Primary Keys and Foreign Key Relationships

### Primary Keys

Each table has a primary key:

- dim_fund_house: fund_house_id
- dim_fund: fund_id
- dim_date: date_key
- fact_nav: nav_id
- fact_transactions: transaction_id
- fact_performance: performance_id
- fact_aum: aum_id
- fact_sip: sip