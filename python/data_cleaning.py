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