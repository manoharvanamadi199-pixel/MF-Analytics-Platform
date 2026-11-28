
-- MF ANALYTICS PLATFORM
-- Final 10 Analytical SQL Queries
-- Database: bluestock_mf.db (SQLite)


-- 1. TOP 5 MUTUAL FUNDS BY AUM

SELECT
    f.scheme_name,
    fh.fund_house,
    p.aum_crore,
    p.return_3yr_pct
FROM fact_performance p
JOIN dim_fund f
    ON p.fund_id = f.fund_id
JOIN dim_fund_house fh
    ON f.fund_house_id = fh.fund_house_id
ORDER BY p.aum_crore DESC
LIMIT 5;


-- 2. AVERAGE NAV PER MONTH

SELECT
    d.year,
    d.month,
    d.month_name,
    ROUND(AVG(n.nav), 4) AS average_nav
FROM fact_nav n
JOIN dim_date d
    ON n.date_key = d.date_key
GROUP BY d.year, d.month, d.month_name
ORDER BY d.year, d.month;


-- 3. MONTHLY SIP INVESTMENT AND YOY GROWTH

SELECT
    d.year,
    d.month,
    d.month_name,
    s.sip_inflow_crore,
    s.yoy_growth_pct
FROM fact_sip s
JOIN dim_date d
    ON s.date_key = d.date_key
ORDER BY d.full_date;


-- 4. STATE-WISE INVESTOR TRANSACTION ANALYSIS

SELECT
    state,
    COUNT(*) AS total_transactions,
    COUNT(DISTINCT investor_id) AS unique_investors,
    SUM(amount_inr) AS total_investment_inr
FROM fact_transactions
GROUP BY state
ORDER BY total_investment_inr DESC;


-- 5. MUTUAL FUNDS WITH EXPENSE RATIO BELOW 1%

SELECT
    f.scheme_name,
    fh.fund_house,
    p.expense_ratio_pct,
    p.return_3yr_pct
FROM fact_performance p
JOIN dim_fund f
    ON p.fund_id = f.fund_id
JOIN dim_fund_house fh
    ON f.fund_house_id = fh.fund_house_id
WHERE p.expense_ratio_pct < 1.0
ORDER BY p.expense_ratio_pct ASC;


-- 6. SIP VS LUMPSUM VS REDEMPTION ANALYSIS

SELECT
    transaction_type,
    COUNT(*) AS transaction_count,
    SUM(amount_inr) AS total_amount_inr,
    ROUND(AVG(amount_inr), 2) AS average_amount_inr
FROM fact_transactions
GROUP BY transaction_type
ORDER BY total_amount_inr DESC;


-- 7. MUTUAL FUND RISK AND RETURN COMPARISON

SELECT
    f.scheme_name,
    fh.fund_house,
    p.return_3yr_pct,
    p.alpha,
    p.beta,
    p.sharpe_ratio,
    p.sortino_ratio,
    p.max_drawdown_pct
FROM fact_performance p
JOIN dim_fund f
    ON p.fund_id = f.fund_id
JOIN dim_fund_house fh
    ON f.fund_house_id = fh.fund_house_id
ORDER BY p.sharpe_ratio DESC;


-- 8. TOP 10 PORTFOLIO HOLDINGS BY WEIGHT

SELECT
    f.scheme_name,
    h.stock_symbol,
    h.stock_name,
    h.sector,
    h.weight_pct,
    h.market_value_cr
FROM fact_holdings h
JOIN dim_fund f
    ON h.fund_id = f.fund_id
ORDER BY h.weight_pct DESC
LIMIT 10;


-- 9. BENCHMARK INDEX RETURNS

SELECT
    b.index_name,
    d1.full_date AS start_date,
    d2.full_date AS end_date,
    first_data.close_value AS starting_value,
    last_data.close_value AS ending_value,
    ROUND(
        ((last_data.close_value / first_data.close_value) - 1) * 100,
        2
    ) AS return_pct
FROM (
    SELECT
        index_name,
        MIN(date_key) AS first_date_key,
        MAX(date_key) AS last_date_key
    FROM fact_benchmark
    GROUP BY index_name
) b
JOIN fact_benchmark first_data
    ON b.index_name = first_data.index_name
    AND b.first_date_key = first_data.date_key
JOIN fact_benchmark last_data
    ON b.index_name = last_data.index_name
    AND b.last_date_key = last_data.date_key
JOIN dim_date d1
    ON first_data.date_key = d1.date_key
JOIN dim_date d2
    ON last_data.date_key = d2.date_key
ORDER BY return_pct DESC;


-- 10. LATEST CATEGORY-WISE NET INFLOWS

SELECT
    c.category,
    d.full_date,
    c.net_inflow_crore
FROM fact_category_inflows c
JOIN dim_date d
    ON c.date_key = d.date_key
WHERE c.date_key = (
    SELECT MAX(date_key)
    FROM fact_category_inflows
)
ORDER BY c.net_inflow_crore DESC;
