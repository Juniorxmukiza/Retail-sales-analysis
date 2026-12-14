import pandas as pd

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