import sys

import pandas as pd

# Some product names contain characters that Windows cannot print.
sys.stdout.reconfigure(errors="backslashreplace")

# 1. Load the data and preview the first five rows
df = pd.read_csv(
    "data/Raw/Sample - Superstore.csv",
    encoding="latin1",
)

# Read the month first, as it appears in the CSV.
order_dates = pd.to_datetime(
    df["Order Date"],
    format="%m/%d/%Y",
    errors="coerce",
)

ship_dates = pd.to_datetime(
    df["Ship Date"],
    format="%m/%d/%Y",
    errors="coerce",
)

# Keep the original values for profiling and format dates only for display.
report = df.copy()
report["Order Date"] = order_dates.dt.strftime("%d/%m/%Y").fillna(df["Order Date"])
report["Ship Date"] = ship_dates.dt.strftime("%d/%m/%Y").fillna(df["Ship Date"])

print("--- FIRST FIVE RECORDS ---")
print(report.head().to_string())

print("\n--- DATASET DIMENSIONS ---")
print(df.shape)

print("\n--- COLUMN NAMES ---")
print(df.columns.tolist())

print("\n--- DATA TYPES ---")
df.info()

# 2. Check for missing values and duplicates
print("\n--- MISSING VALUES ---")
missing_values = df.isna().sum()
print(missing_values)

print("\n--- DUPLICATE RECORDS ---")
print(df.duplicated().sum())

print("\n--- PRIMARY KEY VALIDATION ---")
# Each row should have its own Row ID, even when an order has several items.
duplicate_row_ids = df["Row ID"].duplicated().sum()
print("Row ID is unique:", # Each row should have its own Row ID, even when an order has several items.
duplicate_row_ids == 0)
print("Missing Row IDs:", missing_values["Row ID"])
print("Duplicate Row IDs:", duplicate_row_ids)

# 3. Count unique values and review the summary statistics
print("\n--- UNIQUE VALUES ---")
print(df.nunique())

print("\n--- FULL DESCRIPTIVE STATISTICS ---")
print(df.describe().to_string())

# 4. Check sales, quantities and discounts
# Sales and quantities should be above zero. Discounts can range from 0% to 100%.
print("\n--- INVALID SALES ---")
invalid_sales = df[df["Sales"] <= 0]
print("Total violations:", len(invalid_sales))
if not invalid_sales.empty:
    print(report.loc[invalid_sales.index].to_string())

print("\n--- INVALID QUANTITY ---")
invalid_quantity = df[df["Quantity"] <= 0]
print("Total violations:", len(invalid_quantity))
if not invalid_quantity.empty:
    print(report.loc[invalid_quantity.index].to_string())

print("\n--- INVALID DISCOUNTS ---")
invalid_discounts = df[(df["Discount"] < 0) | (df["Discount"] > 1)]
print("Total violations:", len(invalid_discounts))
if not invalid_discounts.empty:
    print(report.loc[invalid_discounts.index].to_string())

# 5. Review loss-making sales
# Each row represents one item in an order, so we count losses by row.
print("\n--- LOSS-MAKING RECORDS ---")
loss_records = (df["Profit"] < 0).sum()
total_records = df.shape[0]
loss_percentage = (loss_records / total_records) * 100
print("Loss-making records:", loss_records)
print(f"Percentage of loss-making records: {loss_percentage:.2f}%")

print("\n--- LARGEST LOSS RECORD ---")
largest_loss_index = df["Profit"].idxmin()
largest_loss_record = report.loc[largest_loss_index]
print(largest_loss_record.to_string())

# 6. List the discount rates used
print("\n--- UNIQUE DISCOUNT VALUES ---")
unique_discounts = sorted(df["Discount"].unique().tolist())
print(unique_discounts)

# 7. Find product IDs with more than one product name
print("\n--- PRODUCT ID CONSISTENCY ---")
product_check = df.groupby("Product ID")["Product Name"].nunique()

conflicting_counts = product_check[product_check > 1]
print(conflicting_counts.to_string())

print("\n--- CONFLICTING PRODUCT DETAILS ---")
conflicting_ids = conflicting_counts.index
conflicting_products = df[df["Product ID"].isin(conflicting_ids)]

print(
    conflicting_products[
        ["Product ID", "Product Name", "Category", "Sub-Category"]
    ]
    .drop_duplicates()
    .sort_values("Product ID")
    .to_string(index=False)
)

print("\n--- CONFLICTING PRODUCT ID COUNT ---")
print(len(conflicting_ids))

print("\n--- AFFECTED PRODUCT RECORDS ---")
print(conflicting_products.shape[0])

# 8. Check order dates, ship dates and shipping times
# Pandas marks dates it cannot read as NaT. Count these before comparing dates.
print("\n--- DATE VALIDATION ---")
print("Invalid order dates:", order_dates.isna().sum())
print("Invalid ship dates:", ship_dates.isna().sum())

print("\n--- INVALID SHIPPING DATES ---")
invalid_shipping = df[ship_dates < order_dates]
print("Total violations:", len(invalid_shipping))
if not invalid_shipping.empty:
    print(report.loc[invalid_shipping.index].to_string())

print("\n--- SHIPPING DURATION ---")
shipping_days = (ship_dates - order_dates).dt.days
shipping_summary = shipping_days.describe()
print(shipping_summary)

print("\n--- AVERAGE SHIPPING DURATION ---")
print(f"{shipping_summary['mean']:.2f} days")

print("\n--- LONGEST SHIPPING DURATION ---")
print(f"{shipping_summary['max']:g} days")

print("\n--- DATASET PERIOD ---")
print("Earliest order:", order_dates.min().strftime("%d/%m/%Y"))
print("Latest order:", order_dates.max().strftime("%d/%m/%Y"))

# 9. Check postal code lengths
# Read postal codes as text so we can count any zeros at the start.
print("\n--- POSTAL CODE VALIDATION ---")
postal_codes = pd.read_csv(
    "data/Raw/Sample - Superstore.csv",
    encoding="latin1",
    dtype={"Postal Code": "string"},
    usecols=["Postal Code"],
)

print(
    postal_codes["Postal Code"]
    .str.len()
    .value_counts()
    .sort_index()
)

# 10. Check if any customer ID has more than one name
print("\n--- CUSTOMER NAME CONSISTENCY ---")
customer_check = df.groupby("Customer ID")["Customer Name"].nunique()

print(customer_check[customer_check > 1])
