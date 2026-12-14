import pandas as pd
import math
import sys
from pathlib import Path

sys.stdout.reconfigure(errors="backslashreplace")

# 1. Copy of the sales data
# Reading postal codes as text keeps zeros at the start.
df = pd.read_csv(
    "data/Raw/Sample - Superstore.csv",
    encoding="latin1",
    dtype={"Postal Code": "string"},
)

df_clean = df.copy()

print("Original dataset:", df.shape)
print("Cleaning dataset:", df_clean.shape)

# 2. Rows that match
# Each row has its own number. The check skips it so matches in the other columns stand out.
business_columns = df_clean.columns.drop("Row ID")

# The report shows all rows in each group, including the first, so they are easy to compare.
business_duplicates = df_clean.duplicated(
    subset=business_columns,
    keep=False,
)

print("\n--- BUSINESS-LEVEL DUPLICATES ---")
print("Affected records:", business_duplicates.sum())
print(df_clean[business_duplicates].to_string(index=False))

# 3. Removing repeated rows
# The first matching row stays and the other matching rows are removed.

records_before = len(df_clean)

df_clean = df_clean.drop_duplicates(
    subset=business_columns,
    keep="first"
).copy()

records_after = len(df_clean)

print("\n--- DUPLICATE REMOVAL ---")
print("Records before:", records_before)
print("Records after:", records_after)
print("Records removed:", records_before - records_after)

# 4. Changes in sales and profit
# The totals show how much sales and profit change after removing repeated rows.

sales_before = df["Sales"].sum()
sales_after = df_clean["Sales"].sum()

profit_before = df["Profit"].sum()
profit_after = df_clean["Profit"].sum()

print("\n--- FINANCIAL IMPACT ---")

print(f"Sales before: {sales_before:,.4f}")
print(f"Sales after: {sales_after:,.4f}")
print(f"Sales change: {sales_after - sales_before:,.4f}")

print(f"Profit before: {profit_before:,.4f}")
print(f"Profit after: {profit_after:,.4f}")
print(f"Profit change: {profit_after - profit_before:,.4f}")

# 5. Checking the cleaned data
# These checks show if any repeated rows or row numbers remain.

remaining_duplicates = df_clean.duplicated(
    subset=business_columns
).sum()

remaining_duplicate_ids = df_clean["Row ID"].duplicated().sum()

print("\n--- CHECKS AFTER DUPLICATE REMOVAL ---")
print("Remaining repeated rows:", remaining_duplicates)
print("Repeated Row IDs:", remaining_duplicate_ids)
print("Original dataset:", df.shape)
print("Cleaned dataset:", df_clean.shape)

# 6. Checking special characters
# The check finds product names that may contain symbols that do not show correctly.

special_characters = df_clean["Product Name"].str.contains(
    r"[\x80-\x9f]",
    regex=True,
    na=False
)

affected_products = df_clean[special_characters]

print("\n--- SPECIAL CHARACTER CHECK ---")
print("Affected records:", len(affected_products))

print(
    affected_products[["Row ID", "Product Name"]]
    .head(10)
    .to_string(index=False)
)
# Reading the same file in a different way helps check how the symbols appear.

df_encoding_test = pd.read_csv(
    "data/Raw/Sample - Superstore.csv",
    encoding="cp1252",
    dtype={"Postal Code": "string"}
)

print("\n--- ENCODING COMPARISON ---")

for index in affected_products.index[:10]:
    print("Row ID:", df.loc[index, "Row ID"])
    print("Latin1:", repr(df.loc[index, "Product Name"]))
    print("CP1252:", repr(df_encoding_test.loc[index, "Product Name"]))
    print()

# The check shows which columns change when the file is read in a different way.

print("\n--- ENCODING CHANGES BY COLUMN ---")

for column in df.columns:
    changed_values = (
        df[column] != df_encoding_test[column]
    ).sum()

    if changed_values > 0:
        print(f"{column}: {changed_values} changed values")
# These checks show if the new way of reading the file changes any numbers.

print("\n--- ENCODING CHECKS ---")

print("Same number of rows:",
    len(df) == len(df_encoding_test))

print("Same columns:",
    df.columns.equals(df_encoding_test.columns))

print("Same sales:",
    df["Sales"].equals(df_encoding_test["Sales"]))

print("Same profit:",
    df["Profit"].equals(df_encoding_test["Profit"]))

print("Same quantities:",
    df["Quantity"].equals(df_encoding_test["Quantity"]))

print("Same discounts:",
    df["Discount"].equals(df_encoding_test["Discount"]))

print("Same Row IDs:",
    df["Row ID"].equals(df_encoding_test["Row ID"]))

# 7. Fixing special characters
# The correct product names replace the names with hidden symbols.

df_clean["Product Name"] = df_encoding_test.loc[
    df_clean.index, "Product Name"
]

print("\n--- SPECIAL CHARACTERS FIXED ---")
print("Product names fixed:", len(affected_products))

# These checks show if hidden symbols remain and if the sales and profit totals stay the same.

remaining_special_characters = df_clean["Product Name"].str.contains(
    r"[\x80-\x9f]",
    regex=True,
    na=False
).sum()

print("\n--- CHECKS AFTER FIXING CHARACTERS ---")

print("Remaining hidden characters:", remaining_special_characters)
print("Total records:", len(df_clean))
print("Same sales total:", df_clean["Sales"].sum() == sales_after)
print("Same profit total:", df_clean["Profit"].sum() == profit_after)

print("\n--- FIXED PRODUCT NAMES ---")

print(
    df_clean.loc[affected_products.index, ["Row ID", "Product Name"]]
    .head(10)
    .to_string(index=False)
)

# 8. Checking postal codes
# This check counts how many digits each postal code has.

postal_lengths = df_clean["Postal Code"].str.len()

print("\n--- POSTAL CODE LENGTHS ---")
print(postal_lengths.value_counts().sort_index())

# This check finds postal codes with fewer than five digits.

short_postal_codes = df_clean[postal_lengths < 5]

print("\n--- SHORT POSTAL CODES ---")
print("Affected records:", len(short_postal_codes))

print(
    short_postal_codes[
        ["Row ID", "City", "State", "Postal Code"]
    ]
    .head(15)
    .to_string(index=False)
)
# These checks find missing postal codes and codes that contain other symbols.

missing_postal_codes = df_clean["Postal Code"].isna().sum()

invalid_postal_codes = df_clean[
    ~df_clean["Postal Code"].str.fullmatch(
        r"[0-9]+",
        na=False
    )
    & df_clean["Postal Code"].notna()
]

print("\n--- POSTAL CODE CHECKS ---")
print("Missing postal codes:", missing_postal_codes)
print("Codes that contain other symbols:", len(invalid_postal_codes))

# This list shows each different short postal code and its location.

postal_review = short_postal_codes[
    ["City", "State", "Postal Code"]
].drop_duplicates().copy()

# A zero at the start gives each short code five digits.

postal_review["Proposed Postal Code"] = (
    postal_review["Postal Code"].str.zfill(5)
)

print("\n--- PROPOSED POSTAL CODES ---")
print("Different location and code combinations:", len(postal_review))

print(
    postal_review.sort_values(["State", "City"])
    .to_string(index=False)
)
# 9. Fixing postal codes
# A zero at the start gives each short code five digits.

postal_codes_before = df_clean["Postal Code"].copy()

df_clean["Postal Code"] = df_clean["Postal Code"].str.zfill(5)

postal_codes_fixed = (
    postal_codes_before != df_clean["Postal Code"]
).sum()

print("\n--- POSTAL CODES FIXED ---")
print("Postal codes fixed:", postal_codes_fixed)
# These checks show if all postal codes have five digits.
# The sales and profit totals stay the same.

print("\n--- CHECKS AFTER FIXING POSTAL CODES ---")

print(
    df_clean["Postal Code"]
    .str.len()
    .value_counts()
    .sort_index()
)

invalid_postal_count = (
    ~df_clean["Postal Code"].str.fullmatch(
        r"[0-9]{5}",
        na=False
    )
).sum()

print("Invalid postal codes:", invalid_postal_count)
print("Total records:", len(df_clean))
print("Same sales total:", df_clean["Sales"].sum() == sales_after)
print("Same profit total:", df_clean["Profit"].sum() == profit_after)

# 10. Checking dates
# These checks show how the dates are stored before cleaning.

print("\n--- DATE TYPES BEFORE CLEANING ---")

print(df_clean[["Order Date", "Ship Date"]].dtypes)

print("\n--- ORIGINAL DATE VALUES ---")

print(
    df_clean[["Row ID", "Order Date", "Ship Date"]]
    .head(10)
    .to_string(index=False)
)

# 11. Fixing date formats
# The original dates use the month, day and year format.
# Dates that cannot be read become missing values.

df_clean["Order Date"] = pd.to_datetime(
    df_clean["Order Date"],
    format="%m/%d/%Y",
    errors="coerce"
)

df_clean["Ship Date"] = pd.to_datetime(
    df_clean["Ship Date"],
    format="%m/%d/%Y",
    errors="coerce"
)

print("\n--- DATE TYPES AFTER CLEANING ---")

print(df_clean[["Order Date", "Ship Date"]].dtypes)

print("\n--- CLEANED DATE VALUES ---")

print(
    df_clean[["Row ID", "Order Date", "Ship Date"]]
    .head(10)
    .to_string(index=False)
)
# These checks find missing dates and orders shipped too early.

missing_order_dates = df_clean["Order Date"].isna().sum()

missing_ship_dates = df_clean["Ship Date"].isna().sum()

invalid_shipping_dates = (
    df_clean["Ship Date"] < df_clean["Order Date"]
).sum()

print("\n--- DATE VALIDATION ---")

print("Missing order dates:", missing_order_dates)
print("Missing ship dates:", missing_ship_dates)
print("Orders shipped before order date:", invalid_shipping_dates)

print("Earliest order date:", df_clean["Order Date"].min())
print("Latest order date:", df_clean["Order Date"].max())

print("Total records:", len(df_clean))
print("Same sales total:", df_clean["Sales"].sum() == sales_after)
print("Same profit total:", df_clean["Profit"].sum() == profit_after)

# 12. Calculating shipping days
# The shipping date minus the order date gives the number of days before shipping.

df_clean["Shipping Days"] = (
    df_clean["Ship Date"] - df_clean["Order Date"]
).dt.days

print("\n--- SHIPPING DAYS ---")

print(
    df_clean[
        ["Row ID", "Order Date", "Ship Date", "Shipping Days"]
    ]
    .head(10)
    .to_string(index=False)
)

# This summary shows how long the company takes to ship orders.

print("\n--- SHIPPING DAYS SUMMARY ---")

print(df_clean["Shipping Days"].describe())

print("\n--- SHIPPING DAYS DISTRIBUTION ---")

print(
    df_clean["Shipping Days"]
    .value_counts()
    .sort_index()
)

# These checks find missing shipping days and values below zero.

print("\n--- SHIPPING DAYS VALIDATION ---")

print(
    "Missing shipping days:",
    df_clean["Shipping Days"].isna().sum()
)

print(
    "Negative shipping days:",
    (df_clean["Shipping Days"] < 0).sum()
)

print(
    "Same day shipping records:",
    (df_clean["Shipping Days"] == 0).sum()
)

print("Original dataset:", df.shape)
print("Cleaned dataset:", df_clean.shape)

print("Same sales total:", df_clean["Sales"].sum() == sales_after)
print("Same profit total:", df_clean["Profit"].sum() == profit_after)
# 13. Checking product IDs
# This check counts how many different names belong to each product ID.

product_name_counts = (
    df_clean.groupby("Product ID")["Product Name"]
    .nunique()
)

conflicting_product_ids = product_name_counts[
    product_name_counts > 1
]

print("\n--- PRODUCT ID CONFLICTS ---")

print(
    "Unique product IDs:",
    df_clean["Product ID"].nunique()
)

print(
    "Unique product names:",
    df_clean["Product Name"].nunique()
)

print(
    "Conflicting product IDs:",
    len(conflicting_product_ids)
)

print(conflicting_product_ids.to_string())
# This check finds all records with conflicting product IDs.

affected_product_records = df_clean[
    df_clean["Product ID"].isin(
        conflicting_product_ids.index
    )
]

print("\n--- AFFECTED PRODUCT RECORDS ---")

print("Affected records:", len(affected_product_records))

print(
    "Percentage affected:",
    round(len(affected_product_records) / len(df_clean) * 100, 2)
)
# This list shows the different products that share the same ID.

product_review = affected_product_records[
    ["Product ID", "Product Name", "Category", "Sub-Category"]
].drop_duplicates()

print("\n--- CONFLICTING PRODUCT DETAILS ---")

print(
    product_review.sort_values(
        ["Product ID", "Product Name"]
    ).to_string(index=False)
)
# These checks find product IDs that belong to different groups.

category_counts = (
    df_clean.groupby("Product ID")["Category"]
    .nunique()
)

subcategory_counts = (
    df_clean.groupby("Product ID")["Sub-Category"]
    .nunique()
)

print("\n--- PRODUCT CATEGORY CHECKS ---")

print(
    "IDs with different categories:",
    (category_counts > 1).sum()
)

print(
    "IDs with different subcategories:",
    (subcategory_counts > 1).sum()
)

# 14. Checking product combinations
# This list keeps one copy of each product ID and product name combination.

product_combinations = df_clean[
    ["Product ID", "Product Name"]
].drop_duplicates()

print("\n--- PRODUCT COMBINATIONS ---")

print("Unique product IDs:", df_clean["Product ID"].nunique())

print("Unique product names:", df_clean["Product Name"].nunique())

print("Unique product combinations:", len(product_combinations))

print(
    "Additional product combinations:",
    len(product_combinations) - df_clean["Product ID"].nunique()
)
# These checks find missing and empty product details.

print("\n--- PRODUCT INFORMATION CHECKS ---")

for column in ["Product ID", "Product Name"]:

    print(
        f"Missing {column}:",
        df_clean[column].isna().sum()
    )

    print(
        f"Empty {column}:",
        df_clean[column].str.strip().eq("").sum()
    )
# This test joins the product ID and name to identify each product.

proposed_product_key = (
    df_clean["Product ID"] + " | " + df_clean["Product Name"]
)

print("\n--- PROPOSED PRODUCT KEY ---")

print("Unique product keys:", proposed_product_key.nunique())

print("Missing product keys:", proposed_product_key.isna().sum())

print(
    "Same number of product combinations:",
    proposed_product_key.nunique() == len(product_combinations)
)

print("\n--- PRODUCT KEY EXAMPLES ---")

print(proposed_product_key.head(10).to_string(index=False))

# 15. Creating the product key
# The product ID and name together help identify each product.

df_clean["Product Key"] = proposed_product_key

print("\n--- PRODUCT KEY CREATED ---")

print("Total product keys:", len(df_clean["Product Key"]))
print("Unique product keys:", df_clean["Product Key"].nunique())
print("Missing product keys:", df_clean["Product Key"].isna().sum())
# These checks show if each product key belongs to one product.

product_key_checks = df_clean.groupby("Product Key")[
    ["Product ID", "Product Name", "Category", "Sub-Category"]
].nunique()

print("\n--- PRODUCT KEY CONSISTENCY ---")

for column in product_key_checks.columns:

    print(
        f"Keys with different {column} values:",
        (product_key_checks[column] > 1).sum()
    )
# These checks show if creating the product key changes the sales data.

print("\n--- CHECKS AFTER CREATING PRODUCT KEY ---")

print("Original dataset:", df.shape)
print("Cleaned dataset:", df_clean.shape)

print("Same sales total:", df_clean["Sales"].sum() == sales_after)
print("Same profit total:", df_clean["Profit"].sum() == profit_after)

print(
    "Repeated Row IDs:",
    df_clean["Row ID"].duplicated().sum()
)

print(
    "Original product IDs retained:",
    df_clean["Product ID"].equals(
        df.loc[df_clean.index, "Product ID"]
    )
)

# 16. Final data quality checks
# This check counts missing values in every column.

print("\n--- FINAL MISSING VALUES ---")

print(df_clean.isna().sum().to_string())

print(
    "Total missing values:",
    df_clean.isna().sum().sum()
)
# This check finds text values that are empty or only contain spaces.

print("\n--- FINAL EMPTY TEXT CHECK ---")

text_columns = df_clean.select_dtypes(
    include=["object", "string"]
).columns

for column in text_columns:

    empty_values = (
        df_clean[column].str.strip().eq("").sum()
    )

    print(f"{column}: {empty_values}")
# These checks find any repeated records that remain after cleaning.

print("\n--- FINAL DUPLICATE CHECKS ---")

print(
    "Repeated rows:",
    df_clean.duplicated().sum()
)

print(
    "Repeated business records:",
    df_clean.duplicated(subset=business_columns).sum()
)

print(
    "Repeated Row IDs:",
    df_clean["Row ID"].duplicated().sum()
)
# These checks show if the values follow the business rules.

print("\n--- FINAL BUSINESS RULE CHECKS ---")

print(
    "Invalid sales:",
    (df_clean["Sales"] <= 0).sum()
)

print(
    "Invalid quantities:",
    (df_clean["Quantity"] <= 0).sum()
)

print(
    "Invalid discounts:",
    (~df_clean["Discount"].between(0, 1)).sum()
)

print(
    "Invalid shipping dates:",
    (df_clean["Ship Date"] < df_clean["Order Date"]).sum()
)

print(
    "Negative shipping days:",
    (df_clean["Shipping Days"] < 0).sum()
)

print(
    "Invalid postal codes:",
    (~df_clean["Postal Code"].str.fullmatch(
        r"[0-9]{5}", na=False
    )).sum()
)

print(
    "Missing product keys:",
    df_clean["Product Key"].isna().sum()
)
# These checks compare the calculated columns with their original values.

print("\n--- FINAL CALCULATED COLUMN CHECKS ---")

expected_shipping_days = (
    df_clean["Ship Date"] - df_clean["Order Date"]
).dt.days

expected_product_keys = (
    df_clean["Product ID"] + " | " + df_clean["Product Name"]
)

print(
    "Shipping days match:",
    df_clean["Shipping Days"].equals(expected_shipping_days)
)

print(
    "Product keys match:",
    df_clean["Product Key"].equals(expected_product_keys)
)
# 17. Financial reconciliation
# This check finds records that are no longer in the cleaned data.

removed_records = df[
    ~df["Row ID"].isin(df_clean["Row ID"])
]

print("\n--- REMOVED RECORDS ---")

print("Total removed records:", len(removed_records))

print(
    removed_records[
        ["Row ID", "Order ID", "Product Name",
         "Sales", "Quantity", "Profit"]
    ].to_string(index=False)
)
# These totals show how much changed during cleaning.

print("\n--- FINAL FINANCIAL TOTALS ---")

for column in ["Sales", "Quantity", "Profit"]:

    original_total = df[column].sum()
    cleaned_total = df_clean[column].sum()
    removed_total = removed_records[column].sum()

    print(f"\n{column}")
    print(f"Original total: {original_total:,.4f}")
    print(f"Cleaned total: {cleaned_total:,.4f}")
    print(f"Removed total: {removed_total:,.4f}")
    print(f"Total change: {cleaned_total - original_total:,.4f}")

# These checks show if the removed records explain all changes in the totals.

print("\n--- FINANCIAL RECONCILIATION CHECKS ---")

for column in ["Sales", "Quantity", "Profit"]:

    expected_total = (
        df[column].sum() - removed_records[column].sum()
    )

    actual_total = df_clean[column].sum()

    totals_match = math.isclose(
        expected_total,
        actual_total,
        rel_tol=0,
        abs_tol=0.000001
    )

    print(f"{column} reconciled: {totals_match}")

# These columns should stay the same for every record that remains.

unchanged_columns = [
    column for column in df.columns
    if column not in [
        "Product Name",
        "Postal Code",
        "Order Date",
        "Ship Date"
    ]
]

original_remaining_records = (
    df.set_index("Row ID")
    .loc[df_clean["Row ID"]]
    .reset_index()
)

print("\n--- UNCHANGED COLUMN CHECKS ---")

for column in unchanged_columns:

    same_values = (
        original_remaining_records[column]
        .reset_index(drop=True)
        .equals(
            df_clean[column].reset_index(drop=True)
        )
    )

    print(f"{column} unchanged: {same_values}")

# 18. Saving the cleaned data
# This creates the folder if it does not already exist.

output_folder = Path("data/Clean")

output_folder.mkdir(parents=True, exist_ok=True)

output_file = output_folder / "superstore_cleaned.csv"

# The cleaned data is saved without adding extra row numbers.

df_clean.to_csv(
    output_file,
    index=False,
    encoding="utf-8",
    date_format="%Y-%m-%d"
)

print("\n--- CLEANED DATA EXPORT ---")

print("File saved:", output_file)
print("File exists:", output_file.exists())
print("Records exported:", len(df_clean))
print("Columns exported:", len(df_clean.columns))
print("File size in bytes:", output_file.stat().st_size)

# 19. Checking the saved data
# Reading postal codes as text keeps zeros at the start.

df_exported = pd.read_csv(
    output_file,
    encoding="utf-8",
    dtype={"Postal Code": "string"},
    parse_dates=["Order Date", "Ship Date"]
)

print("\n--- EXPORTED DATA CHECKS ---")

print("Cleaned dataset:", df_clean.shape)
print("Exported dataset:", df_exported.shape)

print(
    "Same number of records:",
    len(df_clean) == len(df_exported)
)

print(
    "Same columns:",
    df_clean.columns.equals(df_exported.columns)
)

print(
    "Missing values:",
    df_exported.isna().sum().sum()
)

print(
    "Repeated Row IDs:",
    df_exported["Row ID"].duplicated().sum()
)

# These checks show if saving the file changes any totals.

print("\n--- EXPORTED FINANCIAL CHECKS ---")

for column in ["Sales", "Quantity", "Profit"]:

    cleaned_total = df_clean[column].sum()
    exported_total = df_exported[column].sum()

    totals_match = math.isclose(
        cleaned_total,
        exported_total,
        rel_tol=0,
        abs_tol=0.000001
    )

    print(f"{column} total matches: {totals_match}")

# These checks show if the saved file keeps the corrected values.

print("\n--- EXPORTED COLUMN CHECKS ---")

columns_to_check = [
    "Product Name",
    "Postal Code",
    "Order Date",
    "Ship Date",
    "Shipping Days",
    "Product Key"
]

for column in columns_to_check:

    same_values = (
        df_clean[column]
        .reset_index(drop=True)
        .equals(
            df_exported[column].reset_index(drop=True)
        )
    )

    print(f"{column} matches: {same_values}")

print(
    "Invalid postal codes:",
    (~df_exported["Postal Code"].str.fullmatch(
        r"[0-9]{5}", na=False
    )).sum()
)

print(
    "Unique product keys:",
    df_exported["Product Key"].nunique()
)
# This check compares every value in the cleaned and saved data.

print("\n--- FULL EXPORTED DATA COMPARISON ---")

try:

    pd.testing.assert_frame_equal(
        df_clean.reset_index(drop=True),
        df_exported.reset_index(drop=True),
        check_dtype=False,
        check_exact=False,
        rtol=0,
        atol=0.000001
    )

    print("Full dataset comparison: Passed")

except AssertionError as error:

    print("Full dataset comparison: Failed")
    print(error)
