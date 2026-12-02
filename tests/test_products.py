import pandas as pd 
import pytest

from src.transform import transform_products, validate_products

def test_transform_products_renames_columns():
    test_data = {"product_name_lenght": [12], "product_description_lenght": [11]}
    df = pd.DataFrame(test_data)

    result = transform_products(df)
    result.columns.tolist()

    assert result.columns.tolist() == [
        "product_name_length", 
        "product_description_length"
    ]


def test_validate_products_missing_product_id_column():
    df = pd.DataFrame({
        "product_category_name": ["perfumaria"], 
        "product_name_length": [40], 
        "product_description_length": [287]
    })

    with pytest.raises(ValueError, match = "Missing required column: product_id"):
        validate_products(df)

def test_validate_products_missing_value_present():
    df = pd.DataFrame({
        "product_id": ["p1", None],
        "product_category_name": ["parfumeria", "scuteria"], 
        "product_name_length": [40,41], 
        "product_description_length": [287, 300]
    })

    with pytest.raises(ValueError, match = "Missing values in product_id"):
        validate_products(df)



def test_validate_products_duplicate_value_present():
    df = pd.DataFrame({
        "product_id": ["p1", "p1"],
        "product_category_name": ["parfumeria", "scuteria"], 
        "product_name_length": [40,41], 
        "product_description_length": [287, 300]
    })

    with pytest.raises(ValueError, match = "Duplicate product_id values found"):
        validate_products(df)


def test_validate_products_allows_missing_category():
    df = pd.DataFrame({
        "product_id": ["p1", "p2"],
        "product_category_name": ["parfumeria", None], 
        "product_name_length": [40,41], 
        "product_description_length": [287, 300]
    })

    assert validate_products(df) is None