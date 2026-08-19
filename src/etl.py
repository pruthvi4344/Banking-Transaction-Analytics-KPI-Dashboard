import os
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg://banking_user:banking_password"
    "@localhost:5436/banking_analytics",
)

REQUIRED_TRANSACTION_COLUMNS = [
    "transaction_id",
    "customer_id",
    "transaction_timestamp",
    "amount",
    "category",
    "merchant",
    "region",
    "channel",
    "card_type",
]


def validate_transactions(df: pd.DataFrame) -> pd.DataFrame:
    missing = [
        column
        for column in REQUIRED_TRANSACTION_COLUMNS
        if column not in df.columns
    ]

    if missing:
        raise ValueError(
            f"Missing required transaction columns: {missing}"
        )

    if df["transaction_id"].duplicated().any():
        raise ValueError("Duplicate transaction IDs detected.")

    numeric_amount = pd.to_numeric(
        df["amount"],
        errors="coerce",
    )

    if numeric_amount.isna().any():
        raise ValueError(
            "One or more transaction amounts are not numeric."
        )

    if (numeric_amount < 0).any():
        raise ValueError(
            "Negative transaction amounts are not permitted."
        )

    return df


def transform_transactions(df: pd.DataFrame) -> pd.DataFrame:
    result = df.copy()

    result["transaction_timestamp"] = pd.to_datetime(
        result["transaction_timestamp"],
        utc=True,
        errors="coerce",
    )

    result["amount"] = pd.to_numeric(
        result["amount"],
        errors="coerce",
    )

    for column in [
        "category",
        "merchant",
        "region",
        "channel",
        "card_type",
    ]:
        result[column] = (
            result[column]
            .fillna("Unknown")
            .astype(str)
            .str.strip()
        )

    result = result.dropna(
        subset=[
            "transaction_id",
            "customer_id",
            "transaction_timestamp",
            "amount",
        ]
    )

    return result


def load_to_postgres():
    customers = pd.read_csv("data/raw/customers.csv")
    transactions = pd.read_csv("data/raw/transactions.csv")

    validate_transactions(transactions)
    transactions = transform_transactions(transactions)

    engine = create_engine(
        DATABASE_URL,
        pool_pre_ping=True,
    )

    customers.to_sql(
        "customers",
        engine,
        if_exists="append",
        index=False,
        method="multi",
    )

    transactions.to_sql(
        "transactions",
        engine,
        if_exists="append",
        index=False,
        method="multi",
        chunksize=1000,
    )

    Path("artifacts").mkdir(exist_ok=True)

    with engine.connect() as connection:
        daily = pd.read_sql(
            text(
                "SELECT * FROM vw_daily_kpis "
                "ORDER BY transaction_date"
            ),
            connection,
        )

    daily.to_csv(
        "artifacts/daily_kpis.csv",
        index=False,
    )

    print(
        f"Loaded {len(transactions):,} cleaned transactions."
    )


if __name__ == "__main__":
    load_to_postgres()
