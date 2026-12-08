from multiprocessing import Value
import pandas as pd
import numpy as np
from pandas.core.ops import invalid
import pytest

from src.transform import (
    transform_geolocation,
    validate_geolocation,
    check_geolocation_anomalies
)


@pytest.fixture
def valid_geolocation_df():
    return pd.DataFrame({
        "geolocation_zip_code_prefix": [
            "01001", "01001", "20040", "53990"
        ],
        "geolocation_lat": [
            -23.5505, -23.5510, -22.9068, -3.8454
        ],
        "geolocation_lng": [
            -46.6333, -46.6340, -43.1729, -32.4133
        ],
        "geolocation_city": [
            "sao paulo", "sao paulo",
            "rio de janeiro", "fernando de noronha"
        ],
        "geolocation_state": [
            "SP", "SP", "RJ", "PE"
        ]
    })


def test_validate_geolocation_valid(valid_geolocation_df):
    validate_geolocation(valid_geolocation_df)


@pytest.mark.parametrize("column", [
    "geolocation_zip_code_prefix",
    "geolocation_lat",
    "geolocation_lng",
    "geolocation_city",
    "geolocation_state"
])
def test_validate_geolocation_missing_columns(
    valid_geolocation_df, column
):

    valid_geolocation_df = valid_geolocation_df.drop(columns=[column])

    with pytest.raises(ValueError, match="Missing required columns"):
        validate_geolocation(valid_geolocation_df)


@pytest.mark.parametrize("column", [
    "geolocation_zip_code_prefix",
    "geolocation_lat",
    "geolocation_lng",
    "geolocation_city",
    "geolocation_state"
])
def test_validate_geolocation_missing_values(
    valid_geolocation_df, column
):

    df = valid_geolocation_df.copy()

    df.loc[0, column] = None

    with pytest.raises(ValueError, match="Missing values in required geolocation columns"):
        validate_geolocation(df)


def test_validate_geolocation_zip_dtype(
    valid_geolocation_df
):
    df = valid_geolocation_df.copy()

    df["geolocation_zip_code_prefix"] = df["geolocation_zip_code_prefix"].astype(
        int)

    with pytest.raises(ValueError, match="Invalid geolocation ZIP prefix dtype"):
        validate_geolocation(df)


@pytest.mark.parametrize("invalid_zip", [
    "1001", "123456", "12a45", "12.45", ""
])
def test_validate_geolocation_invalid_zip_format(
    valid_geolocation_df, invalid_zip
):
    df = valid_geolocation_df.copy()

    df.loc[0, "geolocation_zip_code_prefix"] = invalid_zip

    with pytest.raises(ValueError, match="Invalid geolocation ZIP prefix format"):
        validate_geolocation(df)


@pytest.mark.parametrize("column", [
    "geolocation_lat",
    "geolocation_lng"
])
@pytest.mark.parametrize("invalid_dtype", [
    str, bool, complex
])
def test_validate_geolocation_invalid_coordinate_dtype(
    valid_geolocation_df, column, invalid_dtype
):
    df = valid_geolocation_df.copy()

    df[column] = df[column].astype(invalid_dtype)

    with pytest.raises(ValueError, match=f"Invalid numeric dtype in {column}"):
        validate_geolocation(df)


@pytest.mark.parametrize("column", [
    "geolocation_lat",
    "geolocation_lng"
])
@pytest.mark.parametrize("invalid_value", [
    np.inf, -np.inf
])
def test_validate_geolocation_non_finite_coordinates(
    valid_geolocation_df, column, invalid_value
):

    df = valid_geolocation_df.copy()

    df.loc[0, column] = invalid_value

    with pytest.raises(ValueError, match=f"Non-finite values in {column}"):
        validate_geolocation(df)


@pytest.mark.parametrize("column, invalid_value, error_message", [
    ("geolocation_lat", -90.1, "Invalid geolocation latitude range"),
    ("geolocation_lat", 90.1, "Invalid geolocation latitude range"),
    ("geolocation_lng", -180.1, "Invalid geolocation longitude range"),
    ("geolocation_lng", 180.1, "Invalid geolocation longitude range")
])
def test_validate_geolocation_invalid_coordinate_range(
    valid_geolocation_df, column, invalid_value, error_message
):
    df = valid_geolocation_df.copy()

    df.loc[0, column] = invalid_value

    with pytest.raises(ValueError, match=error_message):
        validate_geolocation(df)


@pytest.mark.parametrize("invalid_state", [
    "XX", "sp", "SP ", ""
])
def test_validate_geolocation_invalid_state(
    valid_geolocation_df, invalid_state
):
    df = valid_geolocation_df.copy()

    df.loc[0, "geolocation_state"] = invalid_state

    with pytest.raises(ValueError, match="Invalid geolocation state code"):
        validate_geolocation(df)


@pytest.mark.parametrize("invalid_value", [
    123, 12.5, True
])
def test_validate_geolocation_invalid_city_dtype(
    valid_geolocation_df, invalid_value
):
    df = valid_geolocation_df.copy()

    df["geolocation_city"] = invalid_value

    with pytest.raises(ValueError, match="Invalid geolocation city dtype"):
        validate_geolocation(df)


@pytest.mark.parametrize("invalid_city", [
    "", " ", "   ", "\t"
])
def test_validate_geolocation_empty_city(
    valid_geolocation_df, invalid_city
):
    df = valid_geolocation_df.copy()

    df.loc[0, "geolocation_city"] = invalid_city

    with pytest.raises(ValueError, match="Empty geolocation city name"):
        validate_geolocation(df)


def test_validate_geolocation_duplicate_records(
    valid_geolocation_df
):
    df = valid_geolocation_df.copy()

    df = pd.concat([df, df.iloc[[0]]], ignore_index=True)

    with pytest.raises(ValueError, match="Duplicate geolocation records"):
        validate_geolocation(df)


def test_transform_geolocation_zip_normalization(
    valid_geolocation_df
):
    df = valid_geolocation_df.copy()

    df["geolocation_zip_code_prefix"] = [
        1001, 1001, 20040, 53990
    ]

    result = transform_geolocation(df)

    assert result["geolocation_zip_code_prefix"].tolist() == [
        "01001", "01001", "20040", "53990"
    ]

    assert pd.api.types.is_string_dtype(
        result["geolocation_zip_code_prefix"]
    )


def test_transform_geolocation_city_normalization(
    valid_geolocation_df
):
    df = valid_geolocation_df.copy()

    df["geolocation_city"] = [
        "  São Paulo  ",
        "SÃO PAULO",
        "Rio de Janeiro ",
        " FERNANDO DE NORONHA"
    ]

    result = transform_geolocation(df)

    assert result["geolocation_city"].tolist() == [
        "sao paulo",
        "sao paulo",
        "rio de janeiro",
        "fernando de noronha"
    ]


def test_transform_geolocation_removes_duplicates(
    valid_geolocation_df
):
    df = valid_geolocation_df.copy()

    df = pd.concat(
        [df, df.iloc[[0]]],
        ignore_index=True
    )

    result = transform_geolocation(df)

    assert len(result) == 4
    assert not result.duplicated().any()


def test_transform_geolocation_removes_normalized_duplicates(
    valid_geolocation_df
):
    df = valid_geolocation_df.copy()

    duplicate = df.iloc[[0]].copy()
    duplicate["geolocation_city"] = "  SÃO PAULO  "

    df = pd.concat([df, duplicate], ignore_index=True)

    result = transform_geolocation(df)

    assert len(result) == 4
    assert not result.duplicated().any()


def test_transform_geolocation_preserves_distinct_records(
    valid_geolocation_df
):
    df = valid_geolocation_df.copy()

    result = transform_geolocation(df)

    assert len(result) == len(df)

    assert (
        result["geolocation_zip_code_prefix"] == "01001"
    ).sum() == 2

    assert result["geolocation_lat"].tolist() == (
        df["geolocation_lat"].tolist()
    )

    assert result["geolocation_lng"].tolist() == (
        df["geolocation_lng"].tolist()
    )


def test_transform_geolocation_preserves_original(
    valid_geolocation_df
):
    df = valid_geolocation_df.copy()

    df["geolocation_zip_code_prefix"] = [
        1001, 1001, 20040, 53990
    ]

    df.loc[0, "geolocation_city"] = "  São Paulo  "

    df_before = df.copy()

    transform_geolocation(df)

    pd.testing.assert_frame_equal(df, df_before)


def test_check_geolocation_anomalies_valid(
    valid_geolocation_df
):
    result = check_geolocation_anomalies(
        valid_geolocation_df
    )

    assert not result["coordinate_issue"].any()
    assert not result["state_conflict_issue"].any()

@pytest.mark.parametrize("column, invalid_value", [
    ("geolocation_lat", -34.1),
    ("geolocation_lat", 6.1),
    ("geolocation_lng", -74.1),
    ("geolocation_lng", -31.9)
])
def test_check_geolocation_anomalies_coordinate_issue(
    valid_geolocation_df, column, invalid_value
):
    df = valid_geolocation_df.copy()

    df.loc[0, column] = invalid_value

    result = check_geolocation_anomalies(df)

    assert result["coordinate_issue"].tolist() == [
        True, False, False, False
    ]


@pytest.mark.parametrize("column, boundary_value", [
    ("geolocation_lat", -34),
    ("geolocation_lat", 6),
    ("geolocation_lng", -74),
    ("geolocation_lng", -32)
])
def test_check_geolocation_anomalies_coordinate_boundary(
    valid_geolocation_df, column, boundary_value
):
    df = valid_geolocation_df.copy()

    df.loc[0, column] = boundary_value

    result = check_geolocation_anomalies(df)

    assert not result["coordinate_issue"].any()


def test_check_geolocation_anomalies_state_conflict(
    valid_geolocation_df
):
    df = valid_geolocation_df.copy()

    conflicting_row = df.iloc[[0]].copy()
    conflicting_row["geolocation_state"] = "RN"

    df = pd.concat(
        [df, conflicting_row],
        ignore_index=True
    )

    result = check_geolocation_anomalies(df)

    assert result["state_conflict_issue"].tolist() == [
        False, False, False, False, True
    ]

def test_check_geolocation_anomalies_state_tie(
    valid_geolocation_df
):
    df = valid_geolocation_df.copy()

    df.loc[0, "geolocation_state"] = "RN"

    result = check_geolocation_anomalies(df)

    assert not result["state_conflict_issue"].any()

def test_check_geolocation_anomalies_preserves_original(
    valid_geolocation_df
):
    df = valid_geolocation_df.copy()
    df_before = df.copy()

    check_geolocation_anomalies(df)

    pd.testing.assert_frame_equal(df, df_before)

def test_check_geolocation_anomalies_preserves_records(
    valid_geolocation_df
):
    df = valid_geolocation_df.copy()

    df.loc[0, "geolocation_lat"] = -35

    result = check_geolocation_anomalies(df)

    assert len(result) == len(df)

    pd.testing.assert_frame_equal(
        result[df.columns],
        df
    )

def test_check_geolocation_anomalies_flag_dtypes(
    valid_geolocation_df
):
    result = check_geolocation_anomalies(
        valid_geolocation_df
    )

    assert pd.api.types.is_bool_dtype(
        result["coordinate_issue"]
    )

    assert pd.api.types.is_bool_dtype(
        result["state_conflict_issue"]
    )