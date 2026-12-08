import pandas as pd
import numpy as np


def transform_customers(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    df['customer_zip_code_prefix'] = (
        df['customer_zip_code_prefix']
        .astype('string')
        .str.zfill(5)
    )

    return df


def validate_customers(df: pd.DataFrame) -> None:
    if df['customer_id'].duplicated().any():
        raise ValueError('Duplicate customer_id values found!')

    if df.isna().any().any():
        raise ValueError('Missing values found in customers dataset')


def transform_orders(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    date_columns = [
        'order_purchase_timestamp',
        'order_approved_at',
        'order_delivered_carrier_date',
        'order_delivered_customer_date',
        'order_estimated_delivery_date'
    ]

    for column in date_columns:
        missing_before = df[column].isna().sum()

        df[column] = pd.to_datetime(df[column], errors='coerce')

        missing_after = df[column].isna().sum()

        invalid_dates = missing_after - missing_before

        if invalid_dates > 0:
            raise ValueError(
                f'Column {column}: {invalid_dates} invalid dates found'
            )
    df = check_order_chronology(df)
    df = check_order_status_timestamps(df)

    return df


def validate_orders(df: pd.DataFrame) -> None:
    if df["order_id"].duplicated().any():
        raise ValueError("Duplicate order_id values found!")

    if df["order_id"].isna().any():
        raise ValueError("Missing order_id values found!")

    if df["customer_id"].isna().any():
        raise ValueError("Missing customer_id values found!")


def check_order_chronology(df: pd.DataFrame):
    df = df.copy()

    carrier_before_purchase = (
        df['order_delivered_carrier_date']
        < df['order_purchase_timestamp']
    )

    customer_before_carrier = (
        df['order_delivered_customer_date']
        < df['order_delivered_carrier_date']
    )

    approval_before_purchase = (
        df['order_approved_at']
        < df['order_purchase_timestamp']
    )

    customer_before_purchase = (
        df['order_delivered_customer_date']
        < df['order_purchase_timestamp']
    )

    carrier_before_approval = (
        df['order_delivered_carrier_date']
        < df['order_approved_at']
    )

    customer_before_approval = (
        df['order_delivered_customer_date']
        < df['order_approved_at']
    )

    estimated_before_purchase = (
        df['order_estimated_delivery_date']
        < df['order_purchase_timestamp']
    )

    df['chronology_issue'] = (
        carrier_before_purchase
        | customer_before_carrier
        | approval_before_purchase
        | customer_before_purchase
        | carrier_before_approval
        | customer_before_approval
        | estimated_before_purchase
    )
    return df


def check_order_status_timestamps(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    delivered_missing_timestamp = (
        (df["order_status"] == "delivered")
        & (df["order_delivered_customer_date"].isna())
    )

    shipped_missing_timestamp = (
        (df["order_status"] == "shipped")
        & (df["order_delivered_carrier_date"].isna())
    )

    df["status_timestamp_issue"] = (
        delivered_missing_timestamp
        | shipped_missing_timestamp
    )

    return df


def transform_order_items(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    column = "shipping_limit_date"

    missing_before = df[column].isna().sum()
    df[column] = pd.to_datetime(df[column], errors="coerce")
    missing_after = df[column].isna().sum()

    invalid_dates = missing_after - missing_before

    if invalid_dates > 0:
        raise ValueError(
            f"Column {column}:{invalid_dates} invalid dates found.")

    return df


def validate_order_items(df: pd.DataFrame) -> None:

    required_columns = [
        "order_id",
        "order_item_id",
        "product_id",
        "seller_id",
        "price",
        "freight_value",
        "shipping_limit_date"
    ]

    if df.duplicated(subset=["order_id", "order_item_id"]).any():
        raise ValueError(
            "Duplicate composite key (order_id, order_item_id) found!"
        )

    for col in required_columns:
        if df[col].isna().any():
            raise ValueError(f"Missing values in {col}!")

    if (
        (df["order_item_id"] <= 0)
        | (df["order_item_id"] % 1 != 0)
    ).any():
        raise ValueError("Invalid order_item_id")

    if (df["price"] <= 0).any():
        raise ValueError("Invalid price")

    if (df["freight_value"] < 0).any():
        raise ValueError("Invalid freight_value")


def validate_order_payments(df: pd.DataFrame) -> None:

    required_columns = [
        "order_id",
        "payment_sequential",
        "payment_type",
        "payment_installments",
        "payment_value"
    ]

    valid_payment_types = [
        "credit_card",
        "debit_card",
        "boleto",
        "voucher",
        "not_defined"
    ]

    numeric_columns = [
        "payment_sequential",
        "payment_installments",
        "payment_value"
    ]

    for col in required_columns:
        if col not in df.columns:
            raise ValueError(f"Missing required column: {col}")

        if df[col].isna().any():
            raise ValueError(f"Missing values in {col}")

    for col in numeric_columns:
        if (
            not pd.api.types.is_numeric_dtype(df[col])
            or pd.api.types.is_bool_dtype(df[col])
            or pd.api.types.is_complex_dtype(df[col])
        ):
            raise ValueError(f"Invalid data type in {col}")

        if not np.isfinite(df[col]).all():
            raise ValueError(f"Non-finite values in {col}")

    if df.duplicated(
        subset=["order_id", "payment_sequential"]
    ).any():
        raise ValueError("Duplicate composite key")

    if (
        (df["payment_sequential"] <= 0)
        | (df["payment_sequential"] % 1 != 0)
    ).any():
        raise ValueError("Invalid payment_sequential")

    if (
        (df["payment_installments"] < 0)
        | (df["payment_installments"] % 1 != 0)
    ).any():
        raise ValueError("Invalid payment_installments")

    if (df["payment_value"] < 0).any():
        raise ValueError("Invalid payment_value")

    if (~df["payment_type"].isin(valid_payment_types)).any():
        raise ValueError("Invalid payment_type")


def check_payment_anomalies(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    df["zero_payment_value"] = df["payment_value"] == 0
    df["zero_installments"] = df["payment_installments"] == 0
    df["undefined_payment_type"] = df["payment_type"] == "not_defined"

    return df


def transform_products(df: pd.DataFrame) -> pd.DataFrame:
    return df.rename(columns={
        "product_name_lenght": "product_name_length",
        "product_description_lenght": "product_description_length"
    })


def validate_products(df: pd.DataFrame) -> None:
    if "product_id" not in df.columns:
        raise ValueError("Missing required column: product_id")

    product_ids = df["product_id"]

    if product_ids.isna().any():
        raise ValueError("Missing values in product_id")

    if product_ids.duplicated().any():
        raise ValueError("Duplicate product_id values found")


def transform_sellers(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    df["seller_zip_code_prefix"] = (
        df["seller_zip_code_prefix"]
        .astype("string")
        .str.zfill(5)
    )

    return df


def validate_sellers(df: pd.DataFrame) -> None:
    if "seller_id" not in df.columns:
        raise ValueError("Missing required column: seller_id")

    seller_ids = df["seller_id"]

    if seller_ids.isna().any():
        raise ValueError("Missing values in seller_id")

    if seller_ids.duplicated().any():
        raise ValueError("Duplicate seller_id values found")

    # Checking for missing values in the whole DataFrame
    if df.isna().any().any():
        raise ValueError("Missing values in the sellers table found")


def transform_order_reviews(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    timestamp_columns = [
        "review_creation_date",
        "review_answer_timestamp"
    ]

    for col in timestamp_columns:
        missing_before = df[col].isna().sum()

        df[col] = pd.to_datetime(
            df[col],
            format="ISO8601",
            errors="coerce"
        )

        missing_after = df[col].isna().sum()

        invalid_dates = missing_after - missing_before

        if invalid_dates > 0:
            raise ValueError(
                f"Column {col}: {invalid_dates} invalid dates found"
            )

    return df


def validate_order_reviews(df: pd.DataFrame) -> None:

    required_columns = [
        "review_id",
        "order_id",
        "review_score",
        "review_comment_title",
        "review_comment_message",
        "review_creation_date",
        "review_answer_timestamp"
    ]

    missing_columns = set(required_columns) - set(df.columns)

    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")

    identifier_columns = ["review_id", "order_id"]

    if df[identifier_columns].isna().any().any():
        raise ValueError("Missing review identifiers")

    if df[identifier_columns].duplicated().any():
        raise ValueError("Duplicate Composite key")

    if df["review_score"].isna().any():
        raise ValueError("Missing review score.")

    if (
        not pd.api.types.is_numeric_dtype(df["review_score"])
        or pd.api.types.is_bool_dtype(df["review_score"])
        or pd.api.types.is_complex_dtype(df["review_score"])
    ):
        raise ValueError("Review score must be numeric")

    if (df["review_score"] % 1 != 0).any():
        raise ValueError("Review score must be integers")

    if (~df["review_score"].between(1, 5)).any():
        raise ValueError("Review score must be between 1 and 5")

    timestamp_columns = [
        "review_creation_date",
        "review_answer_timestamp"
    ]

    if df[timestamp_columns].isna().any().any():
        raise ValueError("Missing review timestamps")

    for col in timestamp_columns:
        if not pd.api.types.is_datetime64_any_dtype(df[col]):
            raise ValueError(f"Column {col} must be datetime")


def check_review_chronology(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    df["review_chronology_issue"] = (
        df["review_answer_timestamp"] < df["review_creation_date"]
    )

    return df


def validate_category_translation(df: pd.DataFrame) -> None:

    required_columns = {
        "product_category_name",
        "product_category_name_english"
    }

    missing_columns = required_columns - set(df.columns)

    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")

    if df[list[required_columns]].isna().any().any():
        raise ValueError("Missing category translation values")

    if df["product_category_name"].duplicated().any():
        raise ValueError("Duplicate product category names")

    for col in required_columns:
        if not pd.api.types.is_string_dtype(df[col]):
            raise ValueError(f"Column {col} must contain strings")


def transform_geolocation(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    df["geolocation_zip_code_prefix"] = (
        df["geolocation_zip_code_prefix"]
        .astype("string")
        .str.zfill(5)
    )

    df["geolocation_city"] = (
        df["geolocation_city"]
        .str.lower()
        .str.strip()
        .str.normalize("NFKD")
        .str.encode("ascii", errors="ignore")
        .str.decode("utf-8")
    )

    df = df.drop_duplicates(ignore_index=True)

    return df


def validate_geolocation(df: pd.DataFrame) -> None:

    required_columns = [
        "geolocation_zip_code_prefix",
        "geolocation_lat",
        "geolocation_lng",
        "geolocation_city",
        "geolocation_state"
    ]

    missing_columns = set(required_columns) - set(df.columns)

    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")

    if df[required_columns].isna().any().any():
        raise ValueError("Missing values in required geolocation columns")

    if not pd.api.types.is_string_dtype(df["geolocation_zip_code_prefix"]):
        raise ValueError("Invalid geolocation ZIP prefix dtype")

    if not df["geolocation_zip_code_prefix"].str.fullmatch(r"[0-9]{5}").all():
        raise ValueError("Invalid geolocation ZIP prefix format")

    coordinate_columns = [
        "geolocation_lat",
        "geolocation_lng"
    ]

    for col in coordinate_columns:
        if not (
            pd.api.types.is_integer_dtype(df[col])
            or pd.api.types.is_float_dtype(df[col])
        ):
            raise ValueError(f"Invalid numeric dtype in {col}")

        if not np.isfinite(df[col]).all():
            raise ValueError(f"Non-finite values in {col}")

    if not df["geolocation_lat"].between(-90, 90).all():
        raise ValueError("Invalid geolocation latitude range")

    if not df["geolocation_lng"].between(-180, 180).all():
        raise ValueError("Invalid geolocation longitude range")

    valid_states = {
        "AC", "AL", "AP", "AM", "BA", "CE", "DF",
        "ES", "GO", "MA", "MT", "MS", "MG", "PA",
        "PB", "PR", "PE", "PI", "RJ", "RN", "RS",
        "RO", "RR", "SC", "SP", "SE", "TO"
    }

    if not df["geolocation_state"].isin(valid_states).all():
        raise ValueError("Invalid geolocation state code")

    if not pd.api.types.is_string_dtype(df["geolocation_city"]):
        raise ValueError("Invalid geolocation city dtype")

    if (
        df["geolocation_city"]
        .str.strip()
        .eq("")
        .any()
    ):
        raise ValueError("Empty geolocation city name")

    if df.duplicated().any():
        raise ValueError("Duplicate geolocation records")


def check_geolocation_anomalies(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    valid_latitude = df["geolocation_lat"].between(-34, 6)
    valid_longitude = df["geolocation_lng"].between(-74, -32)

    df["coordinate_issue"] = ~(valid_latitude & valid_longitude)

    state_counts = df.groupby([
        "geolocation_zip_code_prefix",
        "geolocation_state"
    ])["geolocation_state"].transform("size")

    max_state_counts = (
        state_counts
        .groupby(df["geolocation_zip_code_prefix"])
        .transform("max"))
    
    df["state_conflict_issue"] = state_counts < max_state_counts

    return df
