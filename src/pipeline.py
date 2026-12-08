from pathlib import Path

from numpy import extract
import pandas as pd

from src.extract import extract_csv, extract_customers
from src.load import load_to_parquet
from src.transform import (
    check_payment_anomalies,
    transform_customers,
    transform_order_items,
    transform_orders,
    transform_sellers,
    validate_customers,
    validate_order_items,
    validate_order_payments,
    validate_order_reviews,
    validate_orders,
    transform_products,
    validate_products,
    transform_sellers,
    validate_sellers,
    transform_order_reviews,
    validate_order_reviews,
    check_review_chronology,
    validate_category_translation,
    transform_geolocation,
    validate_geolocation,
    check_geolocation_anomalies,
)
from src.validation import (
    check_shipping_deadline_chronology,
    validate_referential_integrity,
)


def run_customers_pipeline() -> None:
    bronze_path = Path(
        "data/bronze/ecommerce_Brazil_dataset/olist_customers_dataset.csv"
    )

    silver_path = Path("data/silver/customers.parquet")

    # Extract
    df = extract_customers(bronze_path)

    # Transform
    df_silver = transform_customers(df)

    # Validate
    validate_customers(df_silver)

    # Load
    load_to_parquet(df_silver, silver_path)

    print(f"Customers pipeline completed: {len(df_silver)} rows processed.")


def run_orders_pipeline() -> None:
    bronze_path = Path(
        "data/bronze/ecommerce_Brazil_dataset/olist_orders_dataset.csv")

    silver_path = Path("data/silver/orders.parquet")

    # Extract
    df = extract_csv(bronze_path)

    # Transform
    df_silver = transform_orders(df)

    # Validate
    validate_orders(df_silver)

    # Load
    load_to_parquet(df_silver, silver_path)

    print(f"Orders pipeline completed: {len(df_silver)} rows processed.")


def run_order_items_pipeline() -> None:

    bronze_path = Path(
        "data/bronze/ecommerce_Brazil_dataset/" "olist_order_items_dataset.csv"
    )

    orders_path = Path("data/silver/orders.parquet")

    silver_path = Path("data/silver/order_items.parquet")

    # Extract
    df = extract_csv(bronze_path)

    # Transform
    df_silver = transform_order_items(df)

    # Validate
    validate_order_items(df_silver)

    # Load parent dataset
    orders_df = pd.read_parquet(orders_path)

    # Validate referential integrity
    validate_referential_integrity(
        child_df=df_silver,
        parent_df=orders_df,
        child_key="order_id",
        parent_key="order_id",
    )

    products_df = pd.read_parquet("data/silver/products.parquet")

    validate_referential_integrity(
        child_df=df_silver,
        parent_df=products_df,
        child_key="product_id",
        parent_key="product_id",
    )

    sellers_df = pd.read_parquet("data/silver/sellers.parquet")

    validate_referential_integrity(
        child_df=df_silver,
        parent_df=sellers_df,
        child_key="seller_id",
        parent_key="seller_id"
    )

    # Data quality checks
    df_silver = check_shipping_deadline_chronology(
        order_items_df=df_silver, orders_df=orders_df
    )

    # Load
    load_to_parquet(df_silver, silver_path)

    print(f"Order Items pipeline completed: {len(df_silver)} rows processed.")


def run_order_payments_pipeline() -> None:
    bronze_path = Path(
        "data/bronze/ecommerce_Brazil_dataset/" "olist_order_payments_dataset.csv"
    )

    orders_path = Path("data/silver/orders.parquet")

    silver_path = Path("data/silver/order_payments.parquet")

    # Extract
    df = extract_csv(bronze_path)

    # Validate
    validate_order_payments(df)

    # Enrich
    df_silver = check_payment_anomalies(df)

    # Load parent dataset
    orders_df = pd.read_parquet(orders_path)

    # Validate referential integrity
    validate_referential_integrity(
        child_df=df_silver, parent_df=orders_df, child_key="order_id", parent_key="order_id"
    )

    # Load
    load_to_parquet(df_silver, silver_path)

    print(
        f"Order Payments pipeline completed: {len(df_silver)} rows processed.")


def run_products_pipeline() -> None:

    bronze_path = Path(
        "data/bronze/ecommerce_Brazil_dataset/olist_products_dataset.csv")

    silver_path = Path("data/silver/products.parquet")

    # Extract
    df = extract_csv(bronze_path)

    # Transform

    df_silver = transform_products(df)

    # Validate
    validate_products(df_silver)

    # Load
    load_to_parquet(df_silver, silver_path)

    print(f"Products pipeline completed: {len(df_silver):,} rows processed.")


def run_sellers_pipeline() -> None:

    bronze_path = Path(
        "data/bronze/ecommerce_Brazil_dataset/olist_sellers_dataset.csv")

    silver_path = Path("data/silver/sellers.parquet")

    # Extract
    df = extract_csv(bronze_path)

    # Transform
    df_silver = transform_sellers(df)

    # validate
    validate_sellers(df_silver)

    # Load
    load_to_parquet(df_silver, silver_path)

    print(f"Sellers pipeline completed: {len(df_silver):,} rows processed.")


def run_order_reviews_pipeline() -> None:

    bronze_path = (
        "data/bronze/ecommerce_Brazil_dataset/"
        "olist_order_reviews_dataset.csv"
    )

    orders_path = "data/silver/orders.parquet"

    silver_path = "data/silver/order_reviews.parquet"

    df = extract_csv(bronze_path)

    df_silver = transform_order_reviews(df)

    validate_order_reviews(df_silver)

    df_silver = check_review_chronology(df_silver)

    orders_df = pd.read_parquet(orders_path)

    validate_referential_integrity(
        child_df=df_silver,
        parent_df=orders_df,
        child_key="order_id",
        parent_key="order_id"
    )
    load_to_parquet(df_silver, silver_path)

    print(
        f"Order reviews pipeline completed: {len(df_silver):,} rows processed.")


def run_category_translation_pipeline() -> None:

    bronze_path = (
        "data/bronze/ecommerce_Brazil_dataset/"
        "product_category_name_translation.csv"
    )

    silver_path = "data/silver/category_translation.parquet"

    df = extract_csv(bronze_path)

    validate_category_translation(df)

    load_to_parquet(df, silver_path)

    print(
        f"Category Translation pipeline completed: "
        f"{len(df):,} rows processed."
    )


def run_geolocation_pipeline() -> None:

    bronze_path = (
        "data/bronze/ecommerce_Brazil_dataset/"
        "olist_geolocation_dataset.csv"
    )

    silver_path = "data/silver/geolocation.parquet"

    # Extract
    df = extract_csv(bronze_path)

    # Transform
    df_silver = transform_geolocation(df)

    # Validate
    validate_geolocation(df_silver)

    # Detect anomalies
    df_silver = check_geolocation_anomalies(df_silver)

    # Load
    load_to_parquet(df_silver, silver_path)

    print(
        f"Geolocation pipeline completed: "
        f"{len(df_silver):,} rows processed."
    )


if __name__ == "__main__":
    run_customers_pipeline()
    run_orders_pipeline()
    run_products_pipeline()
    run_sellers_pipeline()
    run_order_items_pipeline()
    run_order_payments_pipeline()
    run_order_reviews_pipeline()
    run_category_translation_pipeline()
    run_geolocation_pipeline()
