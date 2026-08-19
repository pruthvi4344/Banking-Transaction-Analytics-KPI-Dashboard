-- Monthly banking transaction KPIs
SELECT
    DATE_TRUNC(
        'month',
        transaction_timestamp
    ) AS month,
    COUNT(*) AS transaction_volume,
    ROUND(SUM(amount), 2) AS total_spend,
    ROUND(AVG(amount), 2) AS average_transaction_value,
    COUNT(*) FILTER (
        WHERE is_anomaly
    ) AS anomaly_volume
FROM transactions
GROUP BY 1
ORDER BY 1;


-- Spend by category
SELECT
    category,
    COUNT(*) AS transaction_volume,
    ROUND(SUM(amount), 2) AS total_spend,
    ROUND(AVG(amount), 2) AS average_transaction_value,
    COUNT(*) FILTER (
        WHERE is_anomaly
    ) AS anomaly_volume
FROM transactions
GROUP BY category
ORDER BY total_spend DESC;


-- Regional transaction and anomaly analysis
SELECT
    region,
    COUNT(*) AS transaction_volume,
    ROUND(SUM(amount), 2) AS total_spend,
    COUNT(*) FILTER (
        WHERE is_anomaly
    ) AS anomaly_volume,
    ROUND(
        100.0
        * COUNT(*) FILTER (WHERE is_anomaly)
        / NULLIF(COUNT(*), 0),
        2
    ) AS anomaly_rate_pct
FROM transactions
GROUP BY region
ORDER BY anomaly_rate_pct DESC;


-- Channel analysis
SELECT
    channel,
    COUNT(*) AS transaction_volume,
    ROUND(SUM(amount), 2) AS total_spend,
    ROUND(AVG(amount), 2) AS average_transaction_value
FROM transactions
GROUP BY channel
ORDER BY total_spend DESC;


-- High-value anomaly candidates
SELECT
    transaction_id,
    customer_id,
    transaction_timestamp,
    amount,
    category,
    region,
    channel,
    anomaly_score
FROM transactions
WHERE is_anomaly = TRUE
ORDER BY amount DESC
LIMIT 100;
