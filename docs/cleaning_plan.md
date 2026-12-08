
# Silver Layer - Data Cleaning Plan

## Objective

Transform raw Bronze datasets into clean, consistent, and validated Silver datasets stored in Parquet format.

## Cleaning Strategy

- Preserve original Bronze data without modifications.
- Apply transformations only when necessary.
- Investigate anomalies before modifying or removing records.
- Validate data quality before writing to Silver.
- Document all cleaning decisions.

## Dataset Cleaning Plans

### 1. Customers

| Issue | Planned Action | Status |
|---|---|---|
| ZIP code prefixes | Preserve as five-character strings with leading zeros | Implemented |
| Customer identifiers | Validate uniqueness of customer_id | Implemented |
| Repeated customer_unique_id | Preserve as expected behavior | Implemented |
| Missing values | Validate absence of unexpected nulls | Implemented |

**Implementation progress**
- Transformation: Implemented
- Validation: Implemented
- Unit tests: Passing
- Silver Parquet output: Generated
- Integration test: Passed


### 2. Orders

| Issue | Planned Action | Status |
|---|---|---|
| Date columns stored as strings | Convert five date columns to datetime | Implemented |
| Order identifiers | Validate uniqueness and absence of nulls in `order_id` | Implemented |
| Customer identifiers | Validate absence of nulls in `customer_id`; preserve for joins | Implemented |
| Missing timestamps | Preserve expected nulls; flag inconsistencies based on order status | Implemented |
| Invalid dates | Detect parsing failures without silently losing original information | Implemented |
| Date chronology | Check seven chronological conditions and flag suspicious records | Implemented |
| Order statuses | Preserve original statuses and validate relevant timestamp requirements | Implemented |
| Quality flags | Add `chronology_issue` and `status_timestamp_issue` | Implemented |

**Implementation Progress**
- Transformation: Implemented
- Validation: Implemented
- Chronology checks: Implemented
- Status-dependent timestamp checks: Implemented
- Unit tests: Passing
- Silver Parquet output: Generated
- Pipeline execution: Successful
- Automated end-to-end integration test: Pending

**Data Quality Findings**

A total of 99,441 orders were processed.

**Chronology Issues**
- 1,382 orders (1.39%) violate at least one chronological validation rule.
- 1,359 orders have carrier handoff timestamps before payment approval.
- 166 orders have carrier handoff timestamps before purchase.
- 61 orders have customer delivery timestamps before payment approval.
- 23 orders have customer delivery timestamps before carrier handoff.
- Individual rule counts overlap because orders may violate multiple conditions.

**Carrier Handoff Before Payment Approval**
- Median discrepancy: 17.17 hours.
- Mean discrepancy: 24.75 hours.
- 178 orders have discrepancies greater than 48 hours.
- Maximum discrepancy: approximately 171.2 days.

**Status-Dependent Timestamp Issues**
- Eight delivered orders have missing customer delivery timestamps.
- One of these orders also has a missing carrier handoff timestamp.
- No shipped orders were found with missing carrier handoff timestamps.

**Cleaning Decisions**
- Preserve all records with nonfatal chronology or status-timestamp issues.
- Flag affected records instead of automatically removing them.
- Do not modify inconsistent timestamps without supporting evidence.
- Use quality flags when filtering data for Gold-layer analytics.
- Keep the original order statuses unchanged.

**Documentation**
- Detailed findings: `docs/silver_data_quality.md`

---

### 3. Order Items

| Issue | Planned Action | Status |
|---|---|---|
| Shipping deadline stored as string | Convert `shipping_limit_date` to datetime | Implemented |
| Composite key | Validate uniqueness of (`order_id`, `order_item_id`) | Implemented |
| Missing values | Validate absence of nulls in required columns | Implemented |
| Order item identifiers | Validate positive integer values | Implemented |
| Product prices | Reject zero and negative prices | Implemented |
| Freight values | Reject negative freight values; allow zero | Implemented |
| Order references | Validate referential integrity against Silver Orders | Implemented |
| Product references | Validate `product_id` against Silver Products | Implemented |
| Seller references | Validate `seller_id` against Silver Sellers | Implemented |
| Shipping deadline chronology | Check deadlines against purchase and approval timestamps | Implemented |
| Quality flags | Add `shipping_deadline_issue` | Implemented |
| Statistical outliers | Preserve unless confirmed as data errors | Implemented |
| Late carrier handoff | Investigate as a fulfillment performance metric in Gold | Deferred |

**Implementation Progress**
- Transformation: Implemented
- Single-table validation: Implemented
- Reusable referential integrity validation: Implemented
- Cross-table chronology checks: Implemented
- Unit tests: Passing
- Silver Parquet output: Generated
- Pipeline execution: Successful
- Manual Silver output verification: Passed
- Automated end-to-end integration test: Pending

**Data Quality Findings**

A total of 112,650 order item records were processed.

**Referential Integrity**
- All order item records reference existing orders.
- No unmatched order identifiers were detected.
- The composite key remains unique after processing.
- Many-to-one merge validation prevents accidental row multiplication.

**Shipping Deadline Chronology**
- 127 order items (0.11%) have detected shipping deadline chronology issues.
- These records belong to 116 distinct orders.
- No shipping deadlines occur before the purchase timestamp.
- 127 shipping deadlines occur before the approval timestamp.
- 15 order items have missing approval timestamps.
- Missing approval timestamps alone do not trigger a chronology flag.

**Approval After Shipping Deadline**
- Median discrepancy: 19.58 hours.
- Mean discrepancy: 45.62 hours.
- 41 records have discrepancies greater than 48 hours.
- Maximum discrepancy: approximately 445.03 hours (18.54 days).

**Fulfillment Performance**
- 10,423 order items have carrier handoff timestamps after their shipping deadlines.
- 1,194 order items have missing carrier handoff timestamps.
- Approximately 9.35% of records with available carrier handoff timestamps exceed their shipping deadlines.
- These findings are reserved for Gold-layer analytics rather than treated as data errors.
- Carrier handoff timestamps are recorded at order level and therefore serve as a proxy for item-level fulfillment.

**Cleaning Decisions**
- Preserve all records with nonfatal shipping deadline chronology issues.
- Flag affected records using `shipping_deadline_issue`.
- Do not modify inconsistent timestamps without supporting evidence.
- Preserve missing approval timestamps without imputation.
- Preserve valid zero-freight records.
- Preserve statistical price and freight outliers unless confirmed as errors.
- Remove temporary Orders timestamps after cross-table validation.
- Defer fulfillment delay calculations to the Gold layer.

**Pipeline Dependencies**
- Bronze: `olist_order_items_dataset.csv`
- Silver: `orders.parquet`
- The Orders pipeline must execute before the Order Items pipeline.

**Silver Output**
- File: `data/silver/order_items.parquet`
- Records: 112,650
- Columns: 8
- Records with detected chronology issues: 127
- Records without detected chronology issues: 112,523
- Duplicate composite keys: 0
- Quality flag data type: Boolean

---

### 4. Products

| Item | Silver decision | Status |
|---|---|---|
| Misspelled column names | Rename `product_name_lenght` and `product_description_lenght` to `product_name_length` and `product_description_length` | Implemented |
| Product identifier | Require `product_id` to be present, non-null, and unique | Implemented |
| Missing attributes | Keep product rows and preserve missing descriptive attributes and physical measurements as nulls | Verified |
| Silver output | Write 32,951 rows to `data/silver/products.parquet` | Verified |


### 5. Sellers

| Issue | Planned Action | Status |
|---|---|---|
| ZIP code prefixes | Preserve as five-character strings with leading zeros | Implemented |
| Seller identifiers | Validate presence, uniqueness and absence of nulls in `seller_id` | Implemented |
| Missing values | Validate absence of nulls across the dataset | Implemented |
| Seller references | Validate Order Items references against Silver Sellers | Implemented |

**Implementation Progress**
- Transformation: Implemented
- Validation: Implemented
- Unit tests: 9 passed
- Silver Parquet output: Generated
- Pipeline execution: Successful
- Manual referential integrity verification: Passed

**Data Quality Findings**
- Total seller records: 3,095
- Original five-digit ZIP prefixes: 2,068 (66.82%)
- Original four-digit ZIP prefixes: 1,027 (33.18%)
- ZIP prefixes after transformation: All 3,095 contain five characters.
- Unmatched seller references in Order Items: 0
- Records removed: 0

**Pipeline Dependencies**
- Bronze: `olist_sellers_dataset.csv`
- The Sellers pipeline must execute before the Order Items pipeline.

**Silver Output**
- File: `data/silver/sellers.parquet`
- Records: 3,095
- Columns: 4



### 6. Order Payments

| Issue | Planned Action | Status |
|---|---|---|
| Data types | Verify expected data types without unnecessary conversions | Implemented |
| Required columns | Validate presence of all required columns | Implemented |
| Missing values | Reject missing values in required columns | Implemented |
| Composite key | Validate uniqueness of (`order_id`, `payment_sequential`) | Implemented |
| Numerical data types | Reject non-numeric, boolean and complex values | Implemented |
| Non-finite values | Reject infinite numerical values | Implemented |
| Payment sequences | Validate positive integer values | Implemented |
| Payment installments | Validate non-negative integer values | Implemented |
| Payment values | Reject negative values; preserve zero values | Implemented |
| Payment types | Validate against recognized source categories | Implemented |
| Order references | Validate referential integrity against Silver Orders | Implemented |
| Zero-value payments | Preserve and flag affected records | Implemented |
| Zero installments | Preserve and flag affected records | Implemented |
| Undefined payment types | Preserve and flag affected records | Implemented |
| Statistical outliers | Preserve unless confirmed as data errors | Implemented |
| Unusual payment sequences | Investigate if required for downstream analytics | Deferred |
| Order-level financial reconciliation | Compare aggregated payments and order items | Deferred |

**Implementation Progress**
- Data type verification: Passed
- Explicit data type transformation: Not required
- Single-table validation: Implemented
- Payment anomaly detection: Implemented
- Referential integrity validation: Implemented
- Unit tests: Passing
- Silver Parquet output: Generated
- Pipeline execution: Successful
- Manual validation against source data: Passed
- Automated end-to-end integration test: Pending

**Data Quality Findings**

A total of 103,886 payment records were processed.

**Schema and Validation**
- All five original columns have the expected data types.
- No explicit data type conversions were necessary.
- No missing values were detected in required columns.
- No duplicate composite keys were detected.
- All numerical validation checks passed.
- All payment types belong to the recognized source categories.

**Referential Integrity**
- All payment records reference existing orders.
- No unmatched order identifiers were detected.
- Multiple payment records per order are preserved as expected.

**Payment Anomalies**

| Anomaly | Affected Records | Percentage |
|---|---:|---:|
| Zero payment value | 9 | 0.0087% |
| Zero installments | 2 | 0.0019% |
| Undefined payment type | 3 | 0.0029% |

Individual anomaly counts may overlap because a payment record
can satisfy multiple anomaly conditions.

**Cleaning Decisions**
- Preserve all records with nonfatal payment anomalies.
- Flag zero-value payments using `zero_payment_value`.
- Flag zero installments using `zero_installments`.
- Flag undefined payment types using `undefined_payment_type`.
- Preserve original payment values and payment categories.
- Do not impute or modify unusual payment values without supporting evidence.
- Preserve statistical outliers unless confirmed as data errors.
- Defer payment behavior analysis and financial reconciliation to the Gold layer.
- Aggregate payments and order items separately before comparing order-level totals to prevent many-to-many join inflation.

**Pipeline Dependencies**
- Bronze: `olist_order_payments_dataset.csv`
- Silver: `orders.parquet`
- The Orders pipeline must execute before the Order Payments pipeline.

**Silver Output**
- File: `data/silver/order_payments.parquet`
- Records: 103,886
- Columns: 8
- Duplicate composite keys: 0
- Unmatched order references: 0
- Quality flag data type: Boolean
- Records removed: 0

---


### 7. Order Reviews

| Issue | Planned Action | Status |
|---|---|---|
| Date columns stored as strings | Convert `review_creation_date` and `review_answer_timestamp` to datetime | Implemented |
| Invalid timestamps | Use explicit ISO8601 parsing and detect conversion failures | Implemented |
| Required columns | Validate presence of all seven original columns | Implemented |
| Review identifiers | Validate absence of nulls in `review_id` and `order_id` | Implemented |
| Repeated review identifiers | Preserve repeated `review_id` values associated with different orders | Implemented |
| Composite key | Validate uniqueness of (`review_id`, `order_id`) | Implemented |
| Missing review comments | Preserve missing titles and messages as expected nulls | Implemented |
| Review scores | Validate non-null numeric integer values between 1 and 5 | Implemented |
| Missing timestamps | Reject missing review creation and answer timestamps | Implemented |
| Timestamp data types | Validate datetime data types after transformation | Implemented |
| Review chronology | Detect answers occurring before review creation | Implemented |
| Quality flags | Add `review_chronology_issue` | Implemented |
| Order references | Validate referential integrity against Silver Orders | Implemented |

**Implementation Progress**
- Transformation: Implemented
- Single-table validation: Implemented
- Chronology checks: Implemented
- Referential integrity validation: Implemented
- Unit tests: 28 passed
- Silver Parquet output: Generated
- Pipeline execution: Successful
- Manual data quality verification: Passed
- Automated end-to-end integration test: Pending

**Data Quality Findings**

A total of 99,224 review records were processed.

**Identifiers and Composite Key**
- 814 repeated `review_id` occurrences beyond their first occurrence were detected.
- Repeated review identifiers can be associated with different orders.
- No duplicate composite keys (`review_id`, `order_id`) were detected.
- Neither identifier is required to be individually unique.
- No records were removed based on repeated identifiers.

**Schema and Validation**
- All seven required columns are present.
- Missing review titles and messages are expected.
- No missing values were detected in required non-null columns.
- All review scores satisfy the expected integer range of 1–5.
- Both timestamp columns were successfully converted to datetime.
- No timestamp parsing failures were detected.

**Review Chronology**
- No review answers occur before their creation timestamps.
- All 99,224 records have `review_chronology_issue = False`.
- The chronology flag is retained to support future data quality monitoring.

**Referential Integrity**
- All review records reference existing orders.
- No unmatched order identifiers were detected.

**Cleaning Decisions**
- Preserve all original review records.
- Use (`review_id`, `order_id`) as the composite key.
- Preserve missing review titles and messages without imputation.
- Reject invalid review scores and missing required identifiers.
- Use explicit ISO8601 timestamp parsing to ensure consistent conversion.
- Flag nonfatal chronological inconsistencies instead of removing records.
- Defer customer satisfaction and review score analysis to the Gold layer.
- Account for multiple reviews per order when performing downstream joins and aggregations.

**Pipeline Dependencies**
- Bronze: `olist_order_reviews_dataset.csv`
- Silver: `orders.parquet`
- The Orders pipeline must execute before the Order Reviews pipeline.

**Silver Output**
- File: `data/silver/order_reviews.parquet`
- Records: 99,224
- Columns: 8
- Duplicate composite keys: 0
- Unmatched order references: 0
- Records with detected chronology issues: 0
- Records without detected chronology issues: 99,224
- Quality flag data type: Boolean
- Records removed: 0

---

### 8. Geolocation

| Issue | Planned Action | Status |
|---|---|---|
| ZIP code prefixes | Normalize to five-character strings with leading zeros | Implemented |
| City name inconsistencies | Normalize capitalization, whitespace and accents | Implemented |
| Exact duplicate records | Remove duplicates after normalization | Implemented |
| Repeated ZIP prefixes | Preserve distinct geographical observations | Implemented |
| Required columns | Validate presence of all five original columns | Implemented |
| Missing values | Reject missing values in required columns | Implemented |
| ZIP prefix format | Validate string dtype and exactly five numeric characters | Implemented |
| Coordinate data types | Require integer or floating-point values | Implemented |
| Non-finite coordinates | Reject infinite coordinate values | Implemented |
| Global coordinate ranges | Validate latitude between -90 and 90 and longitude between -180 and 180 | Implemented |
| State codes | Validate against the 27 official Brazilian state and Federal District codes | Implemented |
| City names | Require non-empty string values | Implemented |
| Duplicate validation | Reject remaining exact duplicate records | Implemented |
| Geographical anomalies | Flag coordinates outside approximate Brazilian boundaries | Implemented |
| Conflicting state codes | Flag minority state observations within each ZIP prefix | Implemented |
| Representative geographical lookup | Create a unique lookup suitable for downstream joins | Deferred to Gold |

**Implementation Progress**
- Transformation: Implemented
- Single-table validation: Implemented
- Coordinate anomaly detection: Implemented
- State conflict detection: Implemented
- Unit tests: 63 passed
- Silver Parquet output: Generated
- Pipeline execution: Successful
- Manual Silver output verification: Passed
- Automated end-to-end integration test: Pending

**Data Quality Findings**

A total of 1,000,163 raw geolocation observations were processed.

**ZIP Prefixes**
- 245,733 original ZIP prefixes contain four digits.
- 754,430 original ZIP prefixes contain five digits.
- All ZIP prefixes were normalized to five-character strings.
- 19,015 distinct ZIP prefixes were identified.
- Repeated ZIP prefixes are expected and do not represent duplicate records.

**City Name Normalization**
- City names were converted to lowercase.
- Leading and trailing whitespace was removed.
- Accented characters were normalized to ASCII.
- Before normalization, 8,556 ZIP prefixes were associated with multiple city names.
- After normalization, this number decreased to 549.
- Normalization resolved city-name inconsistencies for 8,007 ZIP prefixes (93.58%).
- Remaining city-name variations were preserved without unsupported corrections.

**Duplicate Records**

| Metric | Records |
|---|---:|
| Original observations | 1,000,163 |
| Original exact duplicates | 261,831 |
| Additional duplicates identified after normalization | 17,837 |
| Total removed duplicates | 279,668 |
| Final Silver observations | 720,495 |

- Duplicate removal reduced the dataset size by 27.96%.
- All 19,015 distinct ZIP prefixes were preserved.
- Distinct geographical observations sharing the same ZIP prefix were retained.

**Coordinate Anomalies**
- All coordinates satisfy globally valid latitude and longitude ranges.
- Approximate Brazilian geographical boundaries were defined as:
  - Latitude: -34 to 6.
  - Longitude: -74 to -32.
- The longitude boundary was extended to include Fernando de Noronha.
- 27 observations fall outside the selected geographical boundaries.
- A rectangular bounding box is an approximate geographical check and does not establish whether a coordinate lies within Brazil's actual national borders.
- Flagged observations are preserved rather than automatically removed.

**State Conflicts**
- Eight ZIP prefixes are associated with more than one state code.
- Each conflicting ZIP prefix contains one minority state observation.
- Eight observations were flagged using relative state frequency within each ZIP prefix.
- State frequency is used as an anomaly indicator, not as proof of geographical correctness.
- Equally frequent leading state codes are not flagged by the current minority-state rule.

**Cleaning Decisions**
- Preserve the original Bronze dataset.
- Normalize ZIP prefixes and city names before removing duplicates.
- Preserve distinct geographical observations sharing the same ZIP prefix.
- Preserve remaining city-name variations without manual correction.
- Reject structurally invalid records through validation.
- Preserve and flag nonfatal geographical anomalies.
- Add two boolean data quality flags:
  - `coordinate_issue`
  - `state_conflict_issue`
- Do not automatically correct coordinates or state codes without supporting evidence.
- Defer representative coordinate selection to the Gold layer.
- Prevent row multiplication by creating a unique geographical lookup before enriching customer and seller records.

**Pipeline Dependencies**
- Bronze: `olist_geolocation_dataset.csv`
- No Silver dataset dependencies.

**Silver Output**
- File: `data/silver/geolocation.parquet`
- Records: 720,495
- Columns: 7
- Unique ZIP prefixes: 19,015
- Duplicate records: 0
- Records with coordinate issues: 27
- Records with minority state conflicts: 8
- Quality flag data type: Boolean
- Records removed: 279,668

### 9. Category Translations

| Data Quality Rule | Cleaning Strategy | Status |
|---|---|---|
| Required columns | Validate both category name columns | Implemented |
| Missing values | Reject missing Portuguese or English category names | Implemented |
| Primary key uniqueness | Reject duplicate Portuguese category names | Implemented |
| Data types | Ensure both columns contain strings | Implemented |
| Missing translation coverage | Preserve Portuguese category names as a fallback in the Gold layer | Deferred to Gold |

#### Processing Strategy

- No transformations required.
- Preserve all 71 original translation records.
- Validate the dataset before loading it into Silver.
- Store the validated dataset in Parquet format.

#### Missing Translation Strategy

Two Portuguese categories have no corresponding English translation,
affecting 13 products.

Use a LEFT JOIN when enriching products in the Gold layer.
If an English translation is unavailable, retain the original
Portuguese category name.

This prevents product records from being lost during enrichment
and avoids introducing manually maintained translations.

**Silver output:** `data/silver/category_translation.parquet`

**Status:** Silver pipeline implemented and tested.


---

## Silver-Layer Implementation Summary

All nine source datasets have been successfully processed
through the Bronze-to-Silver pipeline.

| Dataset | Bronze Records | Silver Records | Status |
|---|---:|---:|---|
| Customers | 99,441 | 99,441 | Verified |
| Orders | 99,441 | 99,441 | Verified |
| Products | 32,951 | 32,951 | Verified |
| Sellers | 3,095 | 3,095 | Verified |
| Order Items | 112,650 | 112,650 | Verified |
| Order Payments | 103,886 | 103,886 | Verified |
| Order Reviews | 99,224 | 99,224 | Verified |
| Category Translations | 71 | 71 | Verified |
| Geolocation | 1,000,163 | 720,495 | Verified |
| **Total** | **1,550,922** | **1,271,254** | **Verified** |

### Implementation Achievements

- Nine modular Bronze-to-Silver pipelines.
- Reusable CSV extraction and Parquet loading functions.
- Dataset-specific transformation and validation functions.
- Reusable referential integrity validation.
- Explicit schema, identifier and numerical validation.
- Nonfatal data quality anomaly detection.
- Preservation of original Bronze datasets.
- Removal of 279,668 duplicate geographical observations.
- Successful generation of all nine Silver Parquet datasets.
- 224 passing unit tests.
- Successful execution of the complete Silver pipeline.
- Documented data quality findings and cleaning decisions.

### Remaining Technical Improvements

- Automated end-to-end integration testing.
- Verification of outstanding relationship checks.
- Resolution of outstanding preliminary EDA discrepancies.

### Gold-Layer Responsibilities

- Design analytical data models and define table granularity.
- Create representative geographical lookup tables.
- Enrich products with translated category names.
- Aggregate order items and payments without join inflation.
- Apply data quality flags according to analytical requirements.
- Develop business metrics and analytical datasets.
- Prepare Gold datasets for PostgreSQL serving.

**Status:** Core Bronze-to-Silver implementation completed and
manually verified.