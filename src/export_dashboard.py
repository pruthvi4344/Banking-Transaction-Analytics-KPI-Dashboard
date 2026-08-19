import os
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg://banking_user:banking_password"
    "@localhost:5436/banking_analytics",
)

QUERIES = {
    "daily_kpis.csv":
        "SELECT * FROM vw_daily_kpis ORDER BY transaction_date",

    "category_kpis.csv":
        "SELECT * FROM vw_category_kpis "
        "ORDER BY total_spend DESC",

    "region_kpis.csv":
        "SELECT * FROM vw_region_kpis "
        "ORDER BY total_spend DESC",

    "customer_kpis.csv":
        "SELECT * FROM vw_customer_kpis "
        "ORDER BY total_spend DESC",

    "anomalies.csv":
        """
        SELECT
            transaction_id,
            customer_id,
            transaction_timestamp,
            amount,
            category,
            merchant,
            region,
            channel,
            card_type,
            anomaly_score
        FROM transactions
        WHERE is_anomaly = TRUE
        ORDER BY anomaly_score DESC
        """,
}


def export():
    engine = create_engine(
        DATABASE_URL,
        pool_pre_ping=True,
    )

    output = Path("artifacts/dashboard")
    output.mkdir(
        parents=True,
        exist_ok=True,
    )

    with engine.connect() as connection:
        for filename, query in QUERIES.items():
            frame = pd.read_sql(
                text(query),
                connection,
            )

            frame.to_csv(
                output / filename,
                index=False,
            )

    print(
        f"Exported {len(QUERIES)} dashboard datasets."
    )


if __name__ == "__main__":
    export()
