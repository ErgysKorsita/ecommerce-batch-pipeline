import pandas as pd 
import pytest 

from src.transform import transform_sellers, validate_sellers

@pytest.fixture
def valid_sellers_df():
    return pd.DataFrame({
        "seller_id": ["s1", "s2", "s3", "s4"],
        "seller_zip_code_prefix": [13023, 4195, 20031, 1234],
        "seller_city": ["campinas", "sao paulo", "rio de janeiro", "sao paulo"],
        "seller_state": ["SP", "SP", "RJ", "SP"]
    })

def test_transform_sellers_zip_prefix(valid_sellers_df):
    result = transform_sellers(valid_sellers_df)

    assert result["seller_zip_code_prefix"].tolist() == [
        "13023", "04195", "20031", "01234"
    ]

def test_transform_sellers_preserves_original(valid_sellers_df):
    df_before = valid_sellers_df.copy()

    transform_sellers(valid_sellers_df)
    pd.testing.assert_frame_equal(df_before, valid_sellers_df)


def test_validate_sellers_valid(valid_sellers_df):
    validate_sellers(valid_sellers_df)

def test_validate_sellers_missing_id_column(valid_sellers_df):
    df = valid_sellers_df.drop(columns = "seller_id")
    with pytest.raises(ValueError, match = "Missing required column: seller_id"):
        validate_sellers(df)

def test_validate_sellers_null_id(valid_sellers_df):
    valid_sellers_df.loc[0, "seller_id"] = None

    with pytest.raises(ValueError, match = "Missing values in seller_id"):
        validate_sellers(valid_sellers_df)

def test_validate_sellers_duplicate_id(valid_sellers_df):
    valid_sellers_df.loc[1, "seller_id"] = "s1"

    with pytest.raises(ValueError, match = "Duplicate seller_id values found"):
        validate_sellers(valid_sellers_df)

@pytest.mark.parametrize("column", [
    "seller_zip_code_prefix", 
    "seller_city", 
    "seller_state"
])

def test_validate_sellers_missing_values(valid_sellers_df, column):
    valid_sellers_df.loc[0, column] = None

    with pytest.raises(ValueError, match = "Missing values in the sellers table found"):
        validate_sellers(valid_sellers_df)