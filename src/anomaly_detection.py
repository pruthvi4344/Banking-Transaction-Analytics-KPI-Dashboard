import os
from pathlib import Path

import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from sqlalchemy import create_engine, text

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg://banking_user:banking_password"
    "@localhost:5436/banking_analytics",
)

FEATURE_COLUMNS = [
    "amount",
    "customer_transaction_count",
    "customer_total_spend",
    "customer_average_amount",
]


def load_features(engine):
    query = """
        SELECT
            t.*,
            COUNT(*) OVER (
                PARTITION BY customer_id
            ) AS customer_transaction_count,
            SUM(amount) OVER (
                PARTITION BY customer_id
            ) AS customer_total_spend,
            AVG(amount) OVER (
                PARTITION BY customer_id
            ) AS customer_average_amount
        FROM transactions t
    """

    return pd.read_sql(text(query), engine)


def normalize_scores(raw_scores):
    minimum = raw_scores.min()
    maximum = raw_scores.max()

    return (
        (raw_scores - minimum)
        / (maximum - minimum + 1e-12)
    )


def score_transactions():
    engine = create_engine(
        DATABASE_URL,
        pool_pre_ping=True,
    )

    frame = load_features(engine)

    scaler = StandardScaler()
    features = scaler.fit_transform(
        frame[FEATURE_COLUMNS]
    )

    model = IsolationForest(
        n_estimators=250,
        contamination=0.01,
        random_state=42,
        n_jobs=-1,
    )

    model.fit(features)

    raw_score = -model.score_samples(features)
    frame["anomaly_score"] = normalize_scores(raw_score)
    frame["is_anomaly"] = (
        model.predict(features) == -1
    )

    with engine.begin() as connection:
        for row in frame[
            [
                "transaction_id",
                "is_anomaly",
                "anomaly_score",
            ]
        ].itertuples(index=False):
            connection.execute(
                text(
                    """
                    UPDATE transactions
                    SET
                        is_anomaly = :flag,
                        anomaly_score = :score
                    WHERE transaction_id = :transaction_id
                    """
                ),
                {
                    "flag": bool(row.is_anomaly),
                    "score": float(row.anomaly_score),
                    "transaction_id": row.transaction_id,
                },
            )

    Path("artifacts").mkdir(exist_ok=True)

    frame.nlargest(
        500,
        "anomaly_score",
    ).to_csv(
        "artifacts/top_anomalies.csv",
        index=False,
    )

    flagged = int(frame["is_anomaly"].sum())

    print(
        f"Scored {len(frame):,} transactions; "
        f"flagged {flagged:,} review candidates."
    )


if __name__ == "__main__":
    score_transactions()
