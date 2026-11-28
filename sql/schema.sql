
PRAGMA foreign_keys = ON;

-- 1. FUND HOUSE DIMENSION
CREATE TABLE IF NOT EXISTS dim_fund_house (
    fund_house_id INTEGER PRIMARY KEY AUTOINCREMENT,
    fund_house TEXT NOT NULL UNIQUE
);

-- 2. FUND DIMENSION
CREATE TABLE IF NOT EXISTS dim_fund (
    fund_id INTEGER PRIMARY KEY AUTOINCREMENT,
    amfi_code INTEGER NOT NULL UNIQUE,
    fund_house_id INTEGER NOT NULL,
    scheme_name TEXT NOT NULL,
    category TEXT,
    sub_category TEXT,
    plan TEXT,
    launch_date TEXT,
    benchmark TEXT,
    expense_ratio_pct NUMERIC,
    exit_load_pct NUMERIC,
    min_sip_amount NUMERIC,
    min_lumpsum_amount NUMERIC,
    fund_manager TEXT,
    risk_category TEXT,
    sebi_category_code TEXT,
    FOREIGN KEY (fund_house_id)
        REFERENCES dim_fund_house(fund_house_id)
);

-- 3. DATE DIMENSION
CREATE TABLE IF NOT EXISTS dim_date (
    date_key INTEGER PRIMARY KEY,
    full_date TEXT NOT NULL UNIQUE,
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    month INTEGER NOT NULL,
    month_name TEXT,
    day INTEGER,
    day_of_week TEXT
);

-- 4. NAV FACT
CREATE TABLE IF NOT EXISTS fact_nav (
    nav_id INTEGER PRIMARY KEY AUTOINCREMENT,
    fund_id INTEGER NOT NULL,
    date_key INTEGER NOT NULL,
    nav NUMERIC NOT NULL CHECK (nav > 0),
    UNIQUE (fund_id, date_key),
    FOREIGN KEY (fund_id) REFERENCES dim_fund(fund_id),
    FOREIGN KEY (date_key) REFERENCES dim_date(date_key)
);

-- 5. TRANSACTIONS FACT
CREATE TABLE IF NOT EXISTS fact_transactions (
    transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
    investor_id TEXT NOT NULL,
    fund_id INTEGER NOT NULL,
    date_key INTEGER NOT NULL,
    transaction_type TEXT NOT NULL,
    amount_inr NUMERIC NOT NULL CHECK (amount_inr > 0),
    state TEXT,
    city TEXT,
    city_tier TEXT,
    age_group TEXT,
    gender TEXT,
    annual_income_lakh NUMERIC,
    payment_mode TEXT,
    kyc_status TEXT,
    FOREIGN KEY (fund_id) REFERENCES dim_fund(fund_id),
    FOREIGN KEY (date_key) REFERENCES dim_date(date_key)
);

-- 6. PERFORMANCE FACT
CREATE TABLE IF NOT EXISTS fact_performance (
    performance_id INTEGER PRIMARY KEY AUTOINCREMENT,
    fund_id INTEGER NOT NULL UNIQUE,
    return_1yr_pct NUMERIC,
    return_3yr_pct NUMERIC,
    return_5yr_pct NUMERIC,
    benchmark_3yr_pct NUMERIC,
    alpha NUMERIC,
    beta NUMERIC,
    sharpe_ratio NUMERIC,
    sortino_ratio NUMERIC,
    std_dev_ann_pct NUMERIC,
    max_drawdown_pct NUMERIC,
    aum_crore NUMERIC,
    expense_ratio_pct NUMERIC,
    morningstar_rating INTEGER,
    risk_grade TEXT,
    anomaly_flag INTEGER DEFAULT 0,
    anomaly_notes TEXT,
    FOREIGN KEY (fund_id) REFERENCES dim_fund(fund_id)
);

-- 7. AUM FACT
CREATE TABLE IF NOT EXISTS fact_aum (
    aum_id INTEGER PRIMARY KEY AUTOINCREMENT,
    fund_house_id INTEGER NOT NULL,
    date_key INTEGER NOT NULL,
    aum_lakh_crore NUMERIC,
    aum_crore NUMERIC,
    num_schemes INTEGER,
    UNIQUE (fund_house_id, date_key),
    FOREIGN KEY (fund_house_id)
        REFERENCES dim_fund_house(fund_house_id),
    FOREIGN KEY (date_key) REFERENCES dim_date(date_key)
);

-- 8. SIP FACT
CREATE TABLE IF NOT EXISTS fact_sip (
    sip_id INTEGER PRIMARY KEY AUTOINCREMENT,
    date_key INTEGER NOT NULL UNIQUE,
    sip_inflow_crore NUMERIC,
    active_sip_accounts_crore NUMERIC,
    new_sip_accounts_lakh NUMERIC,
    sip_aum_lakh_crore NUMERIC,
    yoy_growth_pct NUMERIC,
    FOREIGN KEY (date_key) REFERENCES dim_date(date_key)
);

-- 9. CATEGORY INFLOWS FACT
CREATE TABLE IF NOT EXISTS fact_category_inflows (
    category_inflow_id INTEGER PRIMARY KEY AUTOINCREMENT,
    date_key INTEGER NOT NULL,
    category TEXT NOT NULL,
    net_inflow_crore NUMERIC,
    UNIQUE (date_key, category),
    FOREIGN KEY (date_key) REFERENCES dim_date(date_key)
);

-- 10. FOLIO COUNT FACT
CREATE TABLE IF NOT EXISTS fact_folio_count (
    folio_id INTEGER PRIMARY KEY AUTOINCREMENT,
    date_key INTEGER NOT NULL UNIQUE,
    total_folios_crore NUMERIC,
    equity_folios_crore NUMERIC,
    debt_folios_crore NUMERIC,
    hybrid_folios_crore NUMERIC,
    others_folios_crore NUMERIC,
    FOREIGN KEY (date_key) REFERENCES dim_date(date_key)
);

-- 11. PORTFOLIO HOLDINGS FACT
CREATE TABLE IF NOT EXISTS fact_holdings (
    holding_id INTEGER PRIMARY KEY AUTOINCREMENT,
    fund_id INTEGER NOT NULL,
    date_key INTEGER NOT NULL,
    stock_symbol TEXT NOT NULL,
    stock_name TEXT,
    sector TEXT,
    weight_pct NUMERIC,
    market_value_cr NUMERIC,
    current_price_inr NUMERIC,
    UNIQUE (fund_id, date_key, stock_symbol),
    FOREIGN KEY (fund_id) REFERENCES dim_fund(fund_id),
    FOREIGN KEY (date_key) REFERENCES dim_date(date_key)
);

-- 12. BENCHMARK FACT
CREATE TABLE IF NOT EXISTS fact_benchmark (
    benchmark_id INTEGER PRIMARY KEY AUTOINCREMENT,
    date_key INTEGER NOT NULL,
    index_name TEXT NOT NULL,
    close_value NUMERIC NOT NULL CHECK (close_value > 0),
    UNIQUE (date_key, index_name),
    FOREIGN KEY (date_key) REFERENCES dim_date(date_key)
);

-- INDEXES
CREATE INDEX IF NOT EXISTS idx_nav_date
    ON fact_nav(date_key);

CREATE INDEX IF NOT EXISTS idx_transactions_date
    ON fact_transactions(date_key);

CREATE INDEX IF NOT EXISTS idx_transactions_state
    ON fact_transactions(state);

CREATE INDEX IF NOT EXISTS idx_holdings_fund
    ON fact_holdings(fund_id);

CREATE INDEX IF NOT EXISTS idx_benchmark_name
    ON fact_benchmark(index_name);
