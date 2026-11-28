
CREATE DATABASE IF NOT EXISTS bluestock_mf;
USE bluestock_mf;

-- 1. FUND HOUSE DIMENSION
CREATE TABLE IF NOT EXISTS dim_fund_house (
    fund_house_id INT AUTO_INCREMENT PRIMARY KEY,
    fund_house VARCHAR(150) NOT NULL UNIQUE
);

-- 2. FUND DIMENSION
CREATE TABLE IF NOT EXISTS dim_fund (
    fund_id INT AUTO_INCREMENT PRIMARY KEY,
    amfi_code INT NOT NULL UNIQUE,
    fund_house_id INT NOT NULL,
    scheme_name VARCHAR(255) NOT NULL,
    category VARCHAR(100),
    sub_category VARCHAR(100),
    plan VARCHAR(50),
    launch_date DATE,
    benchmark VARCHAR(150),
    expense_ratio_pct DECIMAL(8,4),
    exit_load_pct DECIMAL(8,4),
    min_sip_amount DECIMAL(15,2),
    min_lumpsum_amount DECIMAL(15,2),
    fund_manager VARCHAR(150),
    risk_category VARCHAR(50),
    sebi_category_code VARCHAR(30),
    FOREIGN KEY (fund_house_id)
        REFERENCES dim_fund_house(fund_house_id)
);

-- 3. DATE DIMENSION
CREATE TABLE IF NOT EXISTS dim_date (
    date_key INT PRIMARY KEY,
    full_date DATE NOT NULL UNIQUE,
    year INT NOT NULL,
    quarter INT NOT NULL,
    month INT NOT NULL,
    month_name VARCHAR(20),
    day INT,
    day_of_week VARCHAR(20)
);

-- 4. NAV FACT
CREATE TABLE IF NOT EXISTS fact_nav (
    nav_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    fund_id INT NOT NULL,
    date_key INT NOT NULL,
    nav DECIMAL(18,6) NOT NULL,
    UNIQUE (fund_id, date_key),
    FOREIGN KEY (fund_id) REFERENCES dim_fund(fund_id),
    FOREIGN KEY (date_key) REFERENCES dim_date(date_key),
    CHECK (nav > 0)
);

-- 5. TRANSACTIONS FACT
CREATE TABLE IF NOT EXISTS fact_transactions (
    transaction_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    investor_id VARCHAR(30) NOT NULL,
    fund_id INT NOT NULL,
    date_key INT NOT NULL,
    transaction_type VARCHAR(30) NOT NULL,
    amount_inr DECIMAL(18,2) NOT NULL,
    state VARCHAR(100),
    city VARCHAR(100),
    city_tier VARCHAR(20),
    age_group VARCHAR(20),
    gender VARCHAR(20),
    annual_income_lakh DECIMAL(12,2),
    payment_mode VARCHAR(50),
    kyc_status VARCHAR(30),
    FOREIGN KEY (fund_id) REFERENCES dim_fund(fund_id),
    FOREIGN KEY (date_key) REFERENCES dim_date(date_key),
    CHECK (amount_inr > 0)
);

-- 6. PERFORMANCE FACT
CREATE TABLE IF NOT EXISTS fact_performance (
    performance_id INT AUTO_INCREMENT PRIMARY KEY,
    fund_id INT NOT NULL UNIQUE,
    return_1yr_pct DECIMAL(10,4),
    return_3yr_pct DECIMAL(10,4),
    return_5yr_pct DECIMAL(10,4),
    benchmark_3yr_pct DECIMAL(10,4),
    alpha DECIMAL(10,4),
    beta DECIMAL(10,4),
    sharpe_ratio DECIMAL(10,4),
    sortino_ratio DECIMAL(10,4),
    std_dev_ann_pct DECIMAL(10,4),
    max_drawdown_pct DECIMAL(10,4),
    aum_crore DECIMAL(18,2),
    expense_ratio_pct DECIMAL(8,4),
    morningstar_rating INT,
    risk_grade VARCHAR(50),
    anomaly_flag BOOLEAN DEFAULT FALSE,
    anomaly_notes TEXT,
    FOREIGN KEY (fund_id) REFERENCES dim_fund(fund_id)
);

-- 7. AUM FACT
CREATE TABLE IF NOT EXISTS fact_aum (
    aum_id INT AUTO_INCREMENT PRIMARY KEY,
    fund_house_id INT NOT NULL,
    date_key INT NOT NULL,
    aum_lakh_crore DECIMAL(15,4),
    aum_crore DECIMAL(18,2),
    num_schemes INT,
    UNIQUE (fund_house_id, date_key),
    FOREIGN KEY (fund_house_id)
        REFERENCES dim_fund_house(fund_house_id),
    FOREIGN KEY (date_key) REFERENCES dim_date(date_key)
);

-- 8. SIP FACT
CREATE TABLE IF NOT EXISTS fact_sip (
    sip_id INT AUTO_INCREMENT PRIMARY KEY,
    date_key INT NOT NULL UNIQUE,
    sip_inflow_crore DECIMAL(18,2),
    active_sip_accounts_crore DECIMAL(15,4),
    new_sip_accounts_lakh DECIMAL(15,4),
    sip_aum_lakh_crore DECIMAL(15,4),
    yoy_growth_pct DECIMAL(10,4) NULL,
    FOREIGN KEY (date_key) REFERENCES dim_date(date_key)
);

-- 9. CATEGORY INFLOWS FACT
CREATE TABLE IF NOT EXISTS fact_category_inflows (
    category_inflow_id INT AUTO_INCREMENT PRIMARY KEY,
    date_key INT NOT NULL,
    category VARCHAR(100) NOT NULL,
    net_inflow_crore DECIMAL(18,2),
    UNIQUE (date_key, category),
    FOREIGN KEY (date_key) REFERENCES dim_date(date_key)
);

-- 10. FOLIO COUNT FACT
CREATE TABLE IF NOT EXISTS fact_folio_count (
    folio_id INT AUTO_INCREMENT PRIMARY KEY,
    date_key INT NOT NULL UNIQUE,
    total_folios_crore DECIMAL(15,4),
    equity_folios_crore DECIMAL(15,4),
    debt_folios_crore DECIMAL(15,4),
    hybrid_folios_crore DECIMAL(15,4),
    others_folios_crore DECIMAL(15,4),
    FOREIGN KEY (date_key) REFERENCES dim_date(date_key)
);

-- 11. PORTFOLIO HOLDINGS FACT
CREATE TABLE IF NOT EXISTS fact_holdings (
    holding_id INT AUTO_INCREMENT PRIMARY KEY,
    fund_id INT NOT NULL,
    date_key INT NOT NULL,
    stock_symbol VARCHAR(50) NOT NULL,
    stock_name VARCHAR(200),
    sector VARCHAR(100),
    weight_pct DECIMAL(10,4),
    market_value_cr DECIMAL(18,4),
    current_price_inr DECIMAL(18,4),
    UNIQUE (fund_id, date_key, stock_symbol),
    FOREIGN KEY (fund_id) REFERENCES dim_fund(fund_id),
    FOREIGN KEY (date_key) REFERENCES dim_date(date_key)
);

-- 12. BENCHMARK FACT
CREATE TABLE IF NOT EXISTS fact_benchmark (
    benchmark_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    date_key INT NOT NULL,
    index_name VARCHAR(100) NOT NULL,
    close_value DECIMAL(18,4) NOT NULL,
    UNIQUE (date_key, index_name),
    FOREIGN KEY (date_key) REFERENCES dim_date(date_key),
    CHECK (close_value > 0)
);

-- Useful indexes
CREATE INDEX idx_nav_date ON fact_nav(date_key);
CREATE INDEX idx_transactions_date ON fact_transactions(date_key);
CREATE INDEX idx_transactions_state ON fact_transactions(state);
CREATE INDEX idx_holdings_fund ON fact_holdings(fund_id);
CREATE INDEX idx_benchmark_name ON fact_benchmark(index_name);
