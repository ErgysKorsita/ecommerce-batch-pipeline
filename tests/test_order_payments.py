from tabnanny import check
import pandas as pd 
import numpy as np 
from pandas.core.ops import invalid
import pytest 

from src.transform import validate_order_payments, check_payment_anomalies

REQUIRED_COLUMNS = [
    "order_id", 
    "payment_sequential", 
    "payment_type", 
    "payment_installments", 
    "payment_value"
]

NUMERIC_COLUMNS = [
    "payment_sequential", 
    "payment_installments", 
    "payment_value"
]

INVALID_NUMERIC_DTYPES = [
    str, 
    bool, 
    complex
]

NON_FINITE_VALUES = [
    np.inf, 
    -np.inf
]

INVALID_SEQUENCES = [0, -1, -0.5, 1.5]

INVALID_INSTALLMENTS = [1.2, 1.4, 0.5, -1]

INVALID_PAYMENT_VALUES = [-100, -1, -2, -0.001]

INVALID_PAYMENT_TYPES = ["paypal", "cash", "venmo", "apple pay"]


@pytest.fixture
def valid_order_payments_df():
    return pd.DataFrame({
        "order_id": ["order_1","order_1", "order_2", "order_3"], 
        "payment_sequential": [1, 2, 1, 1], 
        "payment_type": ["credit_card", "voucher", "boleto", "debit_card"],
        "payment_installments": [3, 1, 1, 1],
        "payment_value": [150.00, 20.00, 85.50, 120.00]
    })

def test_validate_order_payments_valid_data(valid_order_payments_df):
    assert validate_order_payments(valid_order_payments_df) is None

@pytest.mark.parametrize("col", REQUIRED_COLUMNS)

def test_validate_order_payments_missing_columns(valid_order_payments_df, col):
    df_invalid = valid_order_payments_df.drop(columns = col)

    with pytest.raises(ValueError, match = f"Missing required column: {col}"):
        validate_order_payments(df_invalid)

@pytest.mark.parametrize("col", REQUIRED_COLUMNS)
def test_validate_order_payments_missing_values(valid_order_payments_df, col):
    df_invalid = valid_order_payments_df.copy()
    df_invalid.loc[0, col] = np.nan

    with pytest.raises(ValueError, match = f"Missing values in {col}"):
        validate_order_payments(df_invalid)

def test_validate_order_payments_duplicate_composite_key(valid_order_payments_df):
    df_invalid = valid_order_payments_df.copy()
    df_invalid.loc[1, "payment_sequential"] = 1

    with pytest.raises(ValueError, match = "Duplicate composite key"):
        validate_order_payments(df_invalid)

@pytest.mark.parametrize("col", NUMERIC_COLUMNS)
@pytest.mark.parametrize("invalid_dtype", INVALID_NUMERIC_DTYPES)

def test_validate_order_payments_invalid_numeric_dtype(
    valid_order_payments_df, col, invalid_dtype
):
    df_invalid = valid_order_payments_df.copy()
    df_invalid[col] = df_invalid[col].astype(invalid_dtype)

    with pytest.raises(ValueError, match = f"Invalid data type in {col}"):
        validate_order_payments(df_invalid)

@pytest.mark.parametrize("col", NUMERIC_COLUMNS)
@pytest.mark.parametrize("invalid_value", NON_FINITE_VALUES)

def test_validate_order_payments_non_finite_values(
    valid_order_payments_df, col, invalid_value
):
    df_invalid = valid_order_payments_df.copy()
    df_invalid[col] = df_invalid[col].astype(float)
    df_invalid.loc[0, col] = invalid_value

    with pytest.raises(ValueError, match = f"Non-finite values in {col}"):
        validate_order_payments(df_invalid)


@pytest.mark.parametrize("invalid_sequence", INVALID_SEQUENCES)
def test_validate_order_payments_invalid_sequence(
    valid_order_payments_df, invalid_sequence
):
    df_invalid = valid_order_payments_df.copy()
    df_invalid["payment_sequential"] = df_invalid["payment_sequential"].astype(float)
    df_invalid.loc[0, "payment_sequential"] = invalid_sequence

    with pytest.raises(ValueError, match = "Invalid payment_sequential"):
        validate_order_payments(df_invalid)

@pytest.mark.parametrize("invalid_installments", INVALID_INSTALLMENTS)
def test_validate_order_payments_invalid_installments(
    valid_order_payments_df, invalid_installments
):
    df_invalid = valid_order_payments_df.copy()

    df_invalid["payment_installments"] = df_invalid["payment_installments"].astype(float)
    df_invalid.loc[1, "payment_installments"] = invalid_installments

    with pytest.raises(ValueError, match = "Invalid payment_installments"):
        validate_order_payments(df_invalid)

@pytest.mark.parametrize("invalid_payment_value", INVALID_PAYMENT_VALUES)
def test_validate_order_payments_invalid_value(
    valid_order_payments_df, invalid_payment_value
):
    df_invalid = valid_order_payments_df.copy()
    df_invalid.loc[2, "payment_value"] = invalid_payment_value

    with pytest.raises(ValueError, match = "Invalid payment_value"):
        validate_order_payments(df_invalid)

@pytest.mark.parametrize("invalid_payment_types", INVALID_PAYMENT_TYPES)
def test_validate_order_payments_invalid_type(
    valid_order_payments_df, invalid_payment_types
):
    df_invalid = valid_order_payments_df.copy()
    df_invalid.loc[2, "payment_type"] = invalid_payment_types

    with pytest.raises(ValueError, match = "Invalid payment_type"):
        validate_order_payments(df_invalid)

def test_validate_order_payments_allows_zero_installments(
    valid_order_payments_df
):
    df_valid = valid_order_payments_df.copy()
    df_valid.loc[1, "payment_installments"] = 0

    assert validate_order_payments(df_valid) is None

def test_validate_order_payments_allows_zero_payment_value(valid_order_payments_df):
    df_valid = valid_order_payments_df.copy()
    df_valid.loc[2, "payment_value"] = 0

    assert validate_order_payments(df_valid) is None

def test_validate_order_payments_allows_not_defined_type(valid_order_payments_df):
    df_valid = valid_order_payments_df.copy()
    df_valid.loc[2, "payment_type"] = "not_defined"

    assert validate_order_payments(df_valid) is None

def test_check_payment_anomalies_zero_payment_value(
    valid_order_payments_df
):
    df = valid_order_payments_df.copy()

    df.loc[2, "payment_value"] = 0

    result = check_payment_anomalies(df)

    assert result["zero_payment_value"].tolist() == [False, False, True, False]

def test_check_payment_anomalies_zero_installments(
    valid_order_payments_df
):

    df = valid_order_payments_df.copy()

    df.loc[0, "payment_installments"] = 0

    result = check_payment_anomalies(df)

    assert result["zero_installments"].tolist() == [True, False, False, False]

def test_check_payment_anomalies_undefined_payment_type(
    valid_order_payments_df
):
    df = valid_order_payments_df.copy()

    df.loc[0, "payment_type"] = "not_defined"
    result = check_payment_anomalies(df)

    assert result["undefined_payment_type"].tolist() == [True, False, False, False]

def test_check_payment_anomalies_preserves_original(
    valid_order_payments_df
):

    df = valid_order_payments_df.copy()

    df_before = df.copy()

    check_payment_anomalies(df)

    pd.testing.assert_frame_equal(df_before, df)