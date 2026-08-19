import pandas as pd

from src.etl import (
    validate_transactions,
    transform_transactions,
)


def sample_transactions():
    return pd.DataFrame({
        "transaction_id": ["T000000001"],
        "customer_id": ["C000001"],
        "transaction_timestamp": ["2025-01-01T12:00:00"],
        "amount": ["25.50"],
        "category": ["Dining"],
        "merchant": ["Example Merchant"],
        "region": ["Ontario"],
        "channel": ["POS"],
        "card_type": ["Visa"],
    })


def test_validation_accepts_expected_schema():
    frame = sample_transactions()

    result = validate_transactions(frame)

    assert len(result) == 1
    assert "transaction_id" in result.columns


def test_transform_converts_amount_to_numeric():
    result = transform_transactions(
        sample_transactions()
    )

    assert result["amount"].iloc[0] == 25.50
    assert result["category"].iloc[0] == "Dining"


def test_transform_handles_missing_dimensions():
    frame = sample_transactions()
    frame.loc[0, "region"] = None

    result = transform_transactions(frame)

    assert result["region"].iloc[0] == "Unknown"
