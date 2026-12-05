import pandas as pd 
from pandas.core.ops import invalid
import pytest

from src.transform import (
    transform_order_reviews, 
    validate_order_reviews, 
    check_review_chronology
)

@pytest.fixture
def valid_order_reviews_df():
    return pd.DataFrame({
         "review_id": ["r1", "r1", "r2", "r3"],
        "order_id": ["o1", "o2", "o3", "o3"],
        "review_score": [5, 5, 1, 3],
        "review_comment_title": [
            "Excellent", "Excellent", None, None
        ],
        "review_comment_message": [
            "Great product", "Great product", "Late delivery", None
        ],
        "review_creation_date": pd.to_datetime([
            "2018-03-01",
            "2018-03-01",
            "2018-03-05",
            "2018-03-10"
        ]),
        "review_answer_timestamp": pd.to_datetime([
            "2018-03-02 10:00:00",
            "2018-03-02 10:00:00",
            "2018-03-07 14:30:00",
            "2018-03-12 09:00:00"
        ])   
    })


def test_validate_order_reviews_valid(valid_order_reviews_df):
    validate_order_reviews(valid_order_reviews_df)

@pytest.mark.parametrize("missing_columns", [
    "review_id", 
    "order_id", 
    "review_score", 
    "review_comment_title", 
    "review_comment_message", 
    "review_creation_date", 
    "review_answer_timestamp"
])

def test_validate_order_reviews_missing_columns(
    valid_order_reviews_df, missing_columns
):
    df = valid_order_reviews_df.drop(columns = [missing_columns])

    with pytest.raises(ValueError, match = "Missing required columns"):
        validate_order_reviews(df)


@pytest.mark.parametrize("column", ["review_id", "order_id"])
def test_validate_order_reviews_missing_identifiers(
    valid_order_reviews_df, column
):
    df = valid_order_reviews_df.copy()

    df.loc[0, column] = None

    with pytest.raises(ValueError, match = "Missing review identifiers"):
        validate_order_reviews(df)

def test_validate_order_reviews_duplicate_composite_key(
    valid_order_reviews_df
):

    df = valid_order_reviews_df.copy()

    df.loc[1, "order_id"] = "o1"

    with pytest.raises(ValueError, match = "Duplicate Composite key"):
        validate_order_reviews(df)


def test_validate_order_reviews_missing_score(
    valid_order_reviews_df
):
    df = valid_order_reviews_df.copy()

    df.loc[0, "review_score"] = None

    with pytest.raises(ValueError, match = "Missing review score"):
        validate_order_reviews(df)


def test_validate_order_reviews_non_numeric_score(
    valid_order_reviews_df
):
     df = valid_order_reviews_df.copy()

     df["review_score"] = df["review_score"].astype(str)

     with pytest.raises(ValueError, match = "Review score must be numeric"):
        validate_order_reviews(df)


def test_validate_order_reviews_fractional_score(
    valid_order_reviews_df
):
    df = valid_order_reviews_df.copy()

    df["review_score"] = df["review_score"].astype(float)
    df.loc[0, "review_score"] = 2.5

    with pytest.raises(ValueError, match = "Review score must be integers"):
        validate_order_reviews(df)


@pytest.mark.parametrize("invalid_score", [-1, 0, 6])
def test_validate_order_reviews_invalid_score_range(
    valid_order_reviews_df, invalid_score
):
    df = valid_order_reviews_df.copy()

    df.loc[0, "review_score"] = invalid_score

    with pytest.raises(ValueError, match = "Review score must be between 1 and 5"):
        validate_order_reviews(df)

@pytest.mark.parametrize("column", [
    "review_creation_date", 
    "review_answer_timestamp"
])

def test_validate_order_reviews_missing_timestamps(
    valid_order_reviews_df, column
):

    df = valid_order_reviews_df.copy()

    df.loc[0, column] = pd.NaT

    with pytest.raises(ValueError, match = "Missing review timestamps"):
        validate_order_reviews(df)


@pytest.mark.parametrize("column", [
    "review_creation_date", 
    "review_answer_timestamp"
])
def test_validate_order_reviews_invalid_timestamp_dtype(
    valid_order_reviews_df, column
):
    df = valid_order_reviews_df.copy()

    df[column] = df[column].astype(str)

    with pytest.raises(ValueError, match = f"Column {column} must be datetime"):
        validate_order_reviews(df)


def test_transform_order_reviews_timestamp_conversion(
    valid_order_reviews_df
):

    df = valid_order_reviews_df.copy()

    timestamp_columns = [
        "review_creation_date", 
        "review_answer_timestamp"
    ]

    for col in timestamp_columns:
        df[col] = df[col].astype(str)

    result = transform_order_reviews(df)

    for col in timestamp_columns:
        assert pd.api.types.is_datetime64_any_dtype(result[col])


@pytest.mark.parametrize("column", [
    "review_creation_date",
    "review_answer_timestamp"
])
def test_transform_order_reviews_invalid_timestamp(
    valid_order_reviews_df, column
):
    df = valid_order_reviews_df.copy()

    df[column] = df[column].astype(str)

    df.loc[0, column] = "invalid_date"

    with pytest.raises (ValueError, match = f"Column {column}: 1 invalid dates found"):
        transform_order_reviews(df)


def test_transform_order_reviews_preserves_original(
    valid_order_reviews_df
):
    df = valid_order_reviews_df.copy()

    timestamp_columns = [
        "review_creation_date",
        "review_answer_timestamp"
    ]

    df[timestamp_columns] = df[timestamp_columns].astype(str)

    df_before = df.copy()

    transform_order_reviews(df)

    pd.testing.assert_frame_equal(df_before, df)


def test_check_review_chronology_valid(
    valid_order_reviews_df
):
    
    result = check_review_chronology(valid_order_reviews_df)

    assert result["review_chronology_issue"].tolist() == [False, False, False, False]


def test_check_review_chronology_invalid(
    valid_order_reviews_df
):
    
    df = valid_order_reviews_df.copy()

    df.loc[0, "review_answer_timestamp"] = pd.Timestamp("2018-02-28")
    result = check_review_chronology(df)

    assert result["review_chronology_issue"].tolist() == [True, False, False, False]

def test_check_review_chronology_preserves_original(
    valid_order_reviews_df
):
    df = valid_order_reviews_df.copy()

    df_before = df.copy()

    check_review_chronology(df)

    pd.testing.assert_frame_equal(df_before, df)