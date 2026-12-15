"""Data contract tests: catch a renamed column before it reaches training or production."""

import pandas as pd
import pytest

from src import schema
from src.train import train


def test_training_data_matches_schema():
    """The data file the pipeline will train on has every column the model needs."""
    schema.validate(pd.read_csv(train.DATA_FILE))


def test_v2_renamed_column_is_normalized():
    """The upstream v2 name is mapped to the canonical model feature."""
    df = schema.validate(pd.read_csv("data/churn_v2.csv"))

    assert "monthly_charges" in df.columns
    assert "monthly_fee" not in df.columns
    assert df[schema.FEATURES].notna().all().all()


def test_conflicting_column_names_are_rejected():
    """Do not silently overwrite data if both old and canonical names are present."""
    df = pd.DataFrame(
        {
            "tenure_months": [1],
            "monthly_fee": [50.0],
            "monthly_charges": [55.0],
            "contract": ["one-year"],
            "internet_service": ["dsl"],
            "support_calls": [1],
            "churn": [0],
        }
    )

    with pytest.raises(schema.SchemaError, match="conflicting renamed columns"):
        schema.validate(df)


def test_missing_column_gives_a_clear_error():
    df = pd.DataFrame({"tenure_months": [1], "contract": ["one-year"]})
    with pytest.raises(schema.SchemaError, match="monthly_charges"):
        schema.validate(df)
