
# Exploratory Data Analysis — Findings

> **Scope:** Preliminary EDA of the nine Olist e-commerce source datasets. The notebook contains the underlying checks; this document summarizes decisions and follow-up work. Findings flagged for investigation are **not** confirmed data errors.

## Executive Summary

The datasets are generally usable for the planned batch pipeline.

The main Silver-layer work includes:
- Parsing timestamps.
- Preserving five-character ZIP code prefixes.
- Correcting misspelled product column names.
- Validating relationships and payment sequences.
- Handling incomplete product and category information.
- Investigating unusual dates, coordinates, payments, and shipping charges.

**Important:** Repeated business identifiers and statistical outliers are not inherently data errors.

---

## Dataset Findings

### 1. Customers

**Baseline:**
- No missing values or fully duplicated rows.
- `customer_id` identifies individual customer records.
- `customer_unique_id` can repeat when customers place multiple orders (over 3,000 repeated occurrences).

**Follow-up:**
- 23,995 ZIP code prefixes appear with four rather than five digits.
- Verify ZIP formatting against the raw CSV.
- Preserve ZIP prefixes as five-character strings.
- Use `customer_id` for joins with Orders and `customer_unique_id` for customer-level analytics.

### 2. Orders

**Baseline:**
- `customer_id` is unique in this table.
- No fully duplicated rows or column-name spelling issues.
- `order_status` contains no missing values.
- Date columns were imported as strings.

**Follow-up:**
- Convert date columns to timestamps in Silver.
- Investigate missing approval, carrier-handoff, and customer-delivery timestamps by `order_status`.
- Investigate **680** carrier-handoff timestamps occurring before approval and **20** customer deliveries occurring before carrier handoff.
- **6,535** orders were delivered after their estimated delivery date. This is a business metric, not a cleaning issue.
- Repeated carrier-handoff timestamps (16,640 repeated non-null occurrences; 1,782 repeated missing occurrences) and customer-delivery timestamps (812 repeated non-null occurrences; 2,965 missing values) do not automatically indicate duplicated orders.

**Date semantics:**
- `order_delivered_carrier_date`: Carrier handoff.
- `order_delivered_customer_date`: Customer delivery.
- `order_estimated_delivery_date`: Expected delivery date.

### 3. Products

**Baseline:**
- `product_id` is unique.
- No fully duplicated rows.
- Repeated product categories are expected.
- No negative values in checked numeric columns.

**Follow-up:**
- Rename `product_name_lenght` and `product_description_lenght` to use `length` in Silver.
- **610** missing values in each of category, name length, description length, and photo quantity.
- **2** missing values in each of weight, length, height, and width.
- Investigate whether missing attributes occur in the same product records.

**Silver verification**

- All 32,951 Products rows passed `product_id` validation.
- 609 products are missing all four descriptive fields only, 1 is missing all four physical measurements only, and 1 is missing all eight fields. Silver preserved all 611 affected rows and their nulls.
- All 112,650 Order Items rows passed the `product_id` reference check against Silver Products.

### 4. Sellers

**Baseline:**
- Unique `seller_id`.
- No missing values or fully duplicated rows.
- No column-name spelling issues.
- No unexpected state codes.

**Follow-up:**
- Seller ZIP prefixes may have lost leading zeros.
- Verify the raw values and preserve ZIP prefixes as five-character strings.


**Silver-Layer Verification:**

- Successfully processed all 3,095 seller records.
- Identified 1,027 four-digit ZIP prefixes (33.18%) and 2,068 five-digit ZIP prefixes (66.82%).
- Normalized all ZIP prefixes to five-character strings, preserving leading zeros.
- All seller identifiers passed uniqueness and non-null validation.
- No missing values were detected across the dataset.
- All 112,650 Order Items records passed the `seller_id` reference check against Silver Sellers.

**Silver-Layer Decisions:**

- Preserve all original seller records.
- Store ZIP prefixes as five-character strings.
- Enforce seller identifier uniqueness and completeness.
- Validate seller referential integrity before loading Order Items into Silver.
- Successfully generate `sellers.parquet` with 3,095 rows and 4 columns.


### 5. Order Items

**Baseline:**
- No missing values or fully duplicated rows.
- Repeated `order_id`, `product_id`, `seller_id`, and `order_item_id` values are expected.
- The composite key (`order_id`, `order_item_id`) was verified unique.
- Identifiers support relationships with Orders, Products, and Sellers.

**Follow-up:**
- Convert `shipping_limit_date` to timestamp in Silver. All checked values parsed successfully.
- Prices contain no missing, zero, or negative values.
  - Minimum: R$0.85
  - Maximum: R$6,735.00
  - Mean: R$120.65
  - Median: R$74.99
- Freight contains no missing or negative values.
  - Zero freight: 383 records
  - Maximum: R$409.68
  - Mean: R$19.99
  - Median: R$16.26
- IQR analysis identified **8,427** price outliers.
- Freight outlier count requires verification against the notebook (originally recorded as `12,1234`).
- Some freight charges exceed product prices. Investigate relationships with product dimensions, weight, and shipping distance.
- Preserve statistical outliers unless business-rule validation identifies actual errors.

### 6. Order Payments

**Baseline:**
- No missing values, fully duplicated rows, or column-name spelling issues.
- Repeated `order_id` values are expected.
- `payment_sequential` identifies separate payment entries, not installments.
- Payment sequences range from 1 to 29 (mean 1.09, median 1).
- One investigated order contained 29 voucher entries and another payment entry.

**Follow-up:**
- Investigate `payment_type = not_defined`.
- Investigate **9** zero-value payments.
- Payment values:
  - Reported maximum: R$13,663.08
  - Mean: R$154.10
  - Median: R$100.00
- Investigate **2** records with zero installments.
- Installments range up to 24 (mean 2.85, median 1).
- **80 orders** have payment sequences starting at 2:
  - 78 contain only sequence 2.
  - 2 contain sequences 2 and 3.
- IQR identified:
  - 7,981 payment-value outliers.
  - 4,526 payment-sequence outliers.
  - 6,331 installment outliers.
- Aggregate payments and order items separately by order before comparing totals to avoid inflated results from many-to-many joins.

**Verification:** The original findings contain two different maximum payment values (R$13,663.08 and R$13,664.08). Confirm the correct value in the notebook.


**Silver-Layer Verification:**
- Successfully processed all 103,886 payment records.
- All five original columns have the expected data types.
- No explicit data type transformations were required.
- Composite key (`order_id`, `payment_sequential`) is unique.
- All required-column, numerical and payment-type validation checks passed.
- All payment records reference existing orders.

**Confirmed Payment Anomalies:**

| Anomaly | Records | Handling |
|---|---:|---|
| Zero payment value | 9 | Preserved and flagged |
| Zero installments | 2 | Preserved and flagged |
| Undefined payment type | 3 | Preserved and flagged |

**Silver-Layer Decisions:**
- Preserve all original payment records.
- Distinguish hard validation failures from nonfatal anomalies.
- Add three boolean data quality flags:
  - `zero_payment_value`
  - `zero_installments`
  - `undefined_payment_type`
- Defer detailed payment behavior analysis and order-level financial reconciliation to the Gold layer.
- Successfully generate `order_payments.parquet` with 103,886 rows and 8 columns.

### 7. Order Reviews

**Baseline:**
- Missing review titles and messages are expected because comments are optional.
- No missing values in other columns.
- No fully duplicated rows or column-name spelling issues.
- Review scores fall within the expected range of 1–5 and are predominantly positive.
- No chronological inconsistencies between review creation and answer timestamps.

**Follow-up:**
- `review_id` and `order_id` contain repeated values.
- Investigate identifier repetition and join cardinality before aggregating reviews.
- Convert `review_creation_date` and `review_answer_timestamp` to timestamps in Silver.

**Silver-Layer Verification:**
- Successfully processed all 99,224 review records.
- Identified 814 repeated `review_id` occurrences beyond their first occurrence.
- Repeated review identifiers can reference different orders.
- Composite key (`review_id`, `order_id`) is unique.
- All required-column, identifier and review score validation checks passed.
- Successfully converted both timestamp columns to datetime using explicit ISO8601 parsing.
- No invalid or missing timestamps were detected.
- No chronological inconsistencies were detected.
- All 99,224 review records passed the `order_id` reference check against Silver Orders.

**Silver-Layer Decisions:**
- Preserve all original review records.
- Use (`review_id`, `order_id`) as the composite key.
- Preserve missing review titles and messages without imputation.
- Enforce integer review scores between 1 and 5.
- Add the boolean data quality flag `review_chronology_issue`.
- Preserve and flag records with potential nonfatal chronology issues.
- Account for multiple reviews per order during downstream joins and aggregations.
- Defer customer satisfaction and review score analysis to the Gold layer.
- Successfully generate `order_reviews.parquet` with 99,224 rows and 8 columns.

### 8. Geolocation

**Baseline:**
- No missing values or column-name spelling issues.
- 27 distinct state codes, consistent with Brazil's 26 states and Federal District.
- All coordinates fall within globally valid latitude and longitude ranges.

**Follow-up:**
- **245,733** ZIP prefixes contain four digits.
- **754,430** ZIP prefixes contain five digits.
- Preserve five-character ZIP prefixes, restoring leading zeros where appropriate.
- **42** coordinates fall outside Brazil's approximate geographical boundaries. Investigate before correcting or excluding them.
- Approximately **19,000** unique ZIP prefixes exist across approximately **1 million** records.
- Multiple coordinates can share the same ZIP prefix.
- Create a one-row-per-prefix geolocation lookup with a documented representative-coordinate rule to avoid row multiplication during joins.

### 9. Product Category Translations

**Baseline:**
- No missing values.
- No duplicated category identifiers or fully duplicated rows.
- No column-name spelling issues.
- Suitable as a category translation lookup table.

**Follow-up:**
- Two categories have no English translations:
  - `portateis_cozinha_e_preparadores_de_alimentos`
  - `pc_gamer`
- Add translations or implement a fallback strategy.
- Avoid inner joins that silently exclude products with missing translations.

#### Translation Coverage Analysis

A comparison between Silver Products and the category translation
dataset identified two untranslated categories.

| Category | Affected Products |
|---|---:|
| portateis_cozinha_e_preparadores_de_alimentos | 10 |
| pc_gamer | 3 |
| **Total** | **13** |

- Total products: 32,951
- Products with untranslated categories: 13
- Percentage of total products affected: 0.039%
- Products with missing category names were excluded from this analysis.

#### Decision

- Preserve the original translation dataset in Silver.
- Use a LEFT JOIN during Gold layer enrichment.
- Retain the Portuguese category name when an English translation
  is unavailable.
- Do not reject products because of incomplete translation coverage.

#### Pipeline Validation Results

- Records processed: 71
- Records rejected: 0
- Category Translation unit tests: 8 passed
- Full project test suite: 161 passed
- Silver Parquet output successfully generated.

---

## Silver-Layer Action Checklist

- [x] **Data types:** Convert Orders date columns to timestamps.
- [x] **Data types:** Convert Order Items shipping deadlines to timestamps.
- [x] **Data types:** Verify Order Payments data types.
- [x] **Data types:** Convert Reviews date columns to timestamps.
- [x] **ZIP prefixes:** Preserve five-character strings in Customers.
- [x] **ZIP prefixes:** Preserve five-character strings in Sellers.
- [ ] **ZIP prefixes:** Preserve five-character strings in Geolocation.
- [x] **Schema:** Correct the two misspelled `*_lenght` product column names.
- [x] **Keys:** Validate Order Items composite keys.
- [x] **Keys:** Validate Order Payments composite keys.
- [x] **Keys:** Validate Order Reviews composite keys.
- [x] **Relationships:** Validate Order Items references against Orders.
- [x] **Relationships:** Validate Order Payments references against Orders.
- [x] **Relationships:** Validate Order Items references against Products and Sellers.
- [x] **Relationships:** Validate Order Reviews references against Orders.
- [ ] **Relationships:** Validate remaining foreign key relationships.
- [x] **Reviews:** Investigate repeated review identifiers.
- [x] **Reviews:** Validate review scores and required timestamps.
- [x] **Reviews:** Preserve missing optional review comments.
- [x] **Reviews:** Implement review chronology checks.
- [ ] **Geolocation:** Create a unique ZIP-prefix lookup and investigate 42 out-of-bounds coordinates.
- [x] **Missing data:** Investigate missing order timestamps.
- [x] **Missing data:** Investigate missing product attributes.
- [x] **Payments:** Validate payment sequences, installments, values and payment types.
- [x] **Payments:** Detect and flag zero-value payments, zero installments and undefined payment types.
- [ ] **Categories:** Handle the two missing category translations.
- [x] **Business anomalies:** Investigate Orders chronological inconsistencies.
- [x] **Business anomalies:** Investigate Order Items shipping deadline chronology.
- [ ] **Verification:** Confirm the freight-outlier count and maximum payment value against the EDA notebook.
- [x] **Silver output:** Generate and verify `customers.parquet`.
- [x] **Silver output:** Generate and verify `orders.parquet`.
- [x] **Silver output:** Generate and verify `products.parquet`.
- [x] **Silver output:** Generate and verify `order_items.parquet`.
- [x] **Silver output:** Generate and verify `order_payments.parquet`.
- [x] **Silver output:** Generate and verify `sellers.parquet`.
- [x] **Silver output:** Generate and verify `order_reviews.parquet`.
- [x] **Silver output:** Generate and verify the category translation dataset.
- [ ] **Silver output:** Generate and verify the geolocation dataset.

---



## Deferred Analytics

The following topics are reserved for downstream analysis rather than automatic data cleaning:

- Late deliveries and fulfillment performance.
- Customer review scores and satisfaction.
- Freight-to-price ratios.
- Relationships between shipping costs, product dimensions, and geography.
- Unusual freight charges and statistical monetary outliers.
- Payment method preferences and installment behavior.
- Detailed investigation of zero-value payments and undefined payment types.
- Payment sequence irregularities.
- Voucher usage and payment method combinations.
- Order-level financial reconciliation between payments and order items.

The EDA notebook remains the reproducible source for detailed checks,
distributions, and exploratory calculations.

The data quality analysis notebook documents validation results and
anomaly detection during the Bronze-to-Silver transformation process.

