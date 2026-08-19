CREATE TABLE IF NOT EXISTS customers (
    customer_id VARCHAR(64) PRIMARY KEY,
    customer_age INTEGER NOT NULL,
    customer_region VARCHAR(64) NOT NULL,
    customer_segment VARCHAR(64) NOT NULL
);

CREATE TABLE IF NOT EXISTS transactions (
    transaction_id VARCHAR(64) PRIMARY KEY,
    customer_id VARCHAR(64) NOT NULL REFERENCES customers(customer_id),
    transaction_timestamp TIMESTAMPTZ NOT NULL,
    amount NUMERIC(14,2) NOT NULL CHECK (amount >= 0),
    category VARCHAR(80) NOT NULL,
    merchant VARCHAR(160) NOT NULL,
    region VARCHAR(64) NOT NULL,
    channel VARCHAR(40) NOT NULL,
    card_type VARCHAR(40) NOT NULL,
    is_anomaly BOOLEAN NOT NULL DEFAULT FALSE,
    anomaly_score DOUBLE PRECISION NOT NULL DEFAULT 0,
    loaded_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_transactions_customer
    ON transactions(customer_id);

CREATE INDEX IF NOT EXISTS idx_transactions_timestamp
    ON transactions(transaction_timestamp);

CREATE INDEX IF NOT EXISTS idx_transactions_category
    ON transactions(category);

CREATE INDEX IF NOT EXISTS idx_transactions_region
    ON transactions(region);

CREATE OR REPLACE VIEW vw_daily_kpis AS
SELECT
    DATE(transaction_timestamp) AS transaction_date,
    COUNT(*) AS transaction_volume,
    ROUND(SUM(amount), 2) AS total_spend,
    ROUND(AVG(amount), 2) AS average_transaction_value,
    COUNT(*) FILTER (WHERE is_anomaly) AS anomaly_count,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE is_anomaly)
        / NULLIF(COUNT(*), 0), 2
    ) AS anomaly_rate_pct
FROM transactions
GROUP BY DATE(transaction_timestamp);

CREATE OR REPLACE VIEW vw_category_kpis AS
SELECT
    category,
    COUNT(*) AS transaction_volume,
    ROUND(SUM(amount), 2) AS total_spend,
    ROUND(AVG(amount), 2) AS average_transaction_value,
    COUNT(*) FILTER (WHERE is_anomaly) AS anomaly_count
FROM transactions
GROUP BY category;

CREATE OR REPLACE VIEW vw_region_kpis AS
SELECT
    region,
    COUNT(*) AS transaction_volume,
    ROUND(SUM(amount), 2) AS total_spend,
    ROUND(AVG(amount), 2) AS average_transaction_value,
    COUNT(*) FILTER (WHERE is_anomaly) AS anomaly_count,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE is_anomaly)
        / NULLIF(COUNT(*), 0), 2
    ) AS anomaly_rate_pct
FROM transactions
GROUP BY region;

CREATE OR REPLACE VIEW vw_customer_kpis AS
SELECT
    customer_id,
    COUNT(*) AS transaction_volume,
    ROUND(SUM(amount), 2) AS total_spend,
    ROUND(AVG(amount), 2) AS average_transaction_value,
    COUNT(*) FILTER (WHERE is_anomaly) AS anomaly_count
FROM transactions
GROUP BY customer_id;
