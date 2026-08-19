from pathlib import Path
import numpy as np
import pandas as pd
from faker import Faker

SEED = 42
CUSTOMER_COUNT = 2500
TRANSACTION_COUNT = 25000

rng = np.random.default_rng(SEED)
fake = Faker()
Faker.seed(SEED)

REGIONS = [
    "Ontario", "Quebec", "Alberta",
    "British Columbia", "Manitoba", "Nova Scotia"
]

CATEGORIES = [
    "Groceries", "Dining", "Travel", "Fuel", "Utilities",
    "Entertainment", "Retail", "Healthcare",
    "Electronics", "Subscriptions"
]

CHANNELS = ["POS", "E_COMMERCE", "ATM", "MOBILE"]
CARD_TYPES = ["Visa", "Mastercard", "Amex"]


def generate_customers():
    return pd.DataFrame({
        "customer_id": [
            f"C{n:06d}" for n in range(1, CUSTOMER_COUNT + 1)
        ],
        "customer_age": rng.integers(18, 78, CUSTOMER_COUNT),
        "customer_region": rng.choice(REGIONS, CUSTOMER_COUNT),
        "customer_segment": rng.choice(
            ["Everyday", "Mass", "Premium", "Student"],
            CUSTOMER_COUNT,
            p=[0.42, 0.32, 0.14, 0.12],
        ),
    })


def generate_transactions(customers):
    timestamps = (
        pd.Timestamp("2025-01-01")
        + pd.to_timedelta(
            rng.integers(
                0,
                365 * 24 * 60 * 60,
                TRANSACTION_COUNT,
            ),
            unit="s",
        )
    )

    amount = rng.lognormal(
        mean=3.3,
        sigma=0.85,
        size=TRANSACTION_COUNT,
    )

    # Inject 250 intentionally unusual observations so the anomaly stage
    # has a controlled signal to detect.
    unusual_idx = rng.choice(
        TRANSACTION_COUNT,
        size=250,
        replace=False,
    )
    amount[unusual_idx] *= rng.uniform(
        5,
        18,
        size=len(unusual_idx),
    )

    return pd.DataFrame({
        "transaction_id": [
            f"T{n:09d}" for n in range(1, TRANSACTION_COUNT + 1)
        ],
        "customer_id": rng.choice(
            customers["customer_id"],
            TRANSACTION_COUNT,
        ),
        "transaction_timestamp": timestamps,
        "amount": np.round(amount, 2),
        "category": rng.choice(CATEGORIES, TRANSACTION_COUNT),
        "merchant": [
            fake.company() for _ in range(TRANSACTION_COUNT)
        ],
        "region": rng.choice(REGIONS, TRANSACTION_COUNT),
        "channel": rng.choice(
            CHANNELS,
            TRANSACTION_COUNT,
            p=[0.45, 0.35, 0.10, 0.10],
        ),
        "card_type": rng.choice(
            CARD_TYPES,
            TRANSACTION_COUNT,
            p=[0.48, 0.40, 0.12],
        ),
    })


def main():
    output = Path("data/raw")
    output.mkdir(parents=True, exist_ok=True)

    customers = generate_customers()
    transactions = generate_transactions(customers)

    customers.to_csv(
        output / "customers.csv",
        index=False,
    )
    transactions.to_csv(
        output / "transactions.csv",
        index=False,
    )

    print(
        f"Generated {len(customers):,} customers and "
        f"{len(transactions):,} transactions."
    )


if __name__ == "__main__":
    main()
