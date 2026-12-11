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

