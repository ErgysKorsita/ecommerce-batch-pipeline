import pandas as pd 
import pytest 

from src.transform import validate_category_translation

@pytest.fixture
def valid_category_translation_df():
    return pd.DataFrame({
        "product_category_name": 
        ["beleza_saude", "informatica_acessorios", "moveis_decoracao"],
        "product_category_name_english" : 
        ["health_beauty", "computers_accessories", "furniture_decor"]
    })


def test_validate_category_translation_valid(
    valid_category_translation_df
):
    validate_category_translation(valid_category_translation_df)


@pytest.mark.parametrize("column", [
    "product_category_name",
    "product_category_name_english"
])

def test_validate_category_translation_missing_columns(
    valid_category_translation_df, column
):

    df = valid_category_translation_df.drop(columns = [column])

    with pytest.raises(ValueError, match = "Missing required columns"):
        validate_category_translation(df)


@pytest.mark.parametrize("column", [
    "product_category_name",
    "product_category_name_english"
])
def test_validate_category_translation_missing_values(
    valid_category_translation_df, column
):

    df = valid_category_translation_df.copy()

    df.loc[0, column] = None

    with pytest.raises(ValueError, match = "Missing category translation values"):
        validate_category_translation(df)


def test_validate_category_translation_duplicate_names(
    valid_category_translation_df
):
    df = valid_category_translation_df.copy()

    df.loc[1, "product_category_name"] = "beleza_saude"

    with pytest.raises(ValueError, match = "Duplicate product category names"):
        validate_category_translation(df)



@pytest.mark.parametrize("column", [
    "product_category_name",
    "product_category_name_english"
])
def test_validate_category_translation_invalid_dtype(
    valid_category_translation_df, column
):

    df = valid_category_translation_df.copy()

    df[column] = [1, 2, 3]

    with pytest.raises(ValueError, match = f"Column {column} must contain strings"):
        validate_category_translation(df)