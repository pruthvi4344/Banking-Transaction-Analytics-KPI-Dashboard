# Project Architecture

## 1. Ingestion

The generator creates a reproducible transaction population containing
customer identifiers, timestamps, amounts, merchant information, geographic
region, channel, and card type.

## 2. Data Quality

The ETL stage validates:
- required columns
- duplicate transaction IDs
- numeric transaction amounts
- non-negative amounts
- timestamp conversion
- missing dimension handling

## 3. Storage

PostgreSQL stores:
- customer master records
- transaction-level records
- anomaly metadata

Indexes support customer, timestamp, category, and regional analysis.

## 4. Analytics

SQL views calculate:
- daily KPIs
- category KPIs
- regional KPIs
- customer KPIs

## 5. Anomaly Detection

Isolation Forest uses standardized behavioral features:
- transaction amount
- customer transaction count
- customer total spend
- customer average amount

The resulting score is normalized for dashboard use.

## 6. BI

Dashboard-ready CSV datasets are exported for Power BI or Tableau.

## 7. Portfolio narrative

This project demonstrates a complete analytics workflow rather than only a
dashboard: data engineering, relational modeling, SQL, feature engineering,
machine learning, data quality, and business reporting.
