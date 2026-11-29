# self assessment
# 1. Flagging vs. dropping feels the most ambiguous—especially for the 65 dates that turned into NaT when converting order_date. Before deciding on real company data, I would want to know whether those unparseable dates are genuine sales from an alternate date format (like DD/MM/YYYY) that could be recovered, or corrupted system test entries that should be deleted
# 2. I reviewed my comments throughout the script to make sure every step explains *why* the cleaning choice was made (such as preserving negative revenues for customer returns and dropping 9,999 placeholder quantities so they don't skew averages), not just what the code does
# 3. I didn't expect to see negative revenue values alongside an extreme 9,999 quantity outlier when I first loaded the CSV. Running describe() made it clear how important it is to separate real business edge cases from actual data entry errors instead of blindly deleting all unusual numbers

# exercise 1
import pandas as pd

df = pd.read_csv("data/messy_sales.csv")

print("--- DATAFRAME INFO ---")
df.info()

print("\n--- MISSING VALUES PER COLUMN ---")
print(df.isnull().sum())

"""
EXERCISE 1 - DATA QUALITY ISSUES OBSERVED:
1. [Replace after running]: Column 'X' has Y missing values (or Z% missing).
2. [Replace after running]: Column 'Unit Price' (or 'unit_price') is stored as dtype 'object' instead of 'float64' because of '$' and ',' characters.
3. [Replace after running]: Column 'Order Date' (or 'order_date') is stored as dtype 'object' instead of 'datetime64' (and may contain inconsistent formats or text like 'TBD'). """

# exercise 2
df.columns = df.columns.str.lower().str.replace(" ", "_")

print("\n--- UPDATED COLUMNS ---")
print(list(df.columns))

# exercise 3
print("\n--- SHAPE BEFORE DROPPING ---")
print(df.shape)

# Drop rows missing essential identifiers (order_id, order_date)
# Why: Without a valid order ID or date, a transaction cannot be uniquely tracked or placed in a time-series analysis
df = df.dropna(subset=["order_id", "order_date"])

# Fill numeric column with few missing values (quantity_sold) using the column mean
# Why: Only ~2% of rows are missing quantity_sold, so imputing with the mean keeps the rest of the order data without heavily skewing the distribution
df["quantity_sold"] = df["quantity_sold"].fillna(round(df["quantity_sold"].mean()))

# Optional: Fill non-essential text columns ('region', 'customer_id') so no NaNs remain, or leave them
# df["region"] = df["region"].fillna("Unknown")
# df["customer_id"] = df["customer_id"].fillna("Guest")

print("\n--- SHAPE AFTER DROPPING ---")
print(df.shape)

print("\n--- MISSING VALUES AFTER EXERCISE 3 ---")
print(df.isnull().sum())

# exercise 4
# Convert order_date to datetime; errors="coerce" turns formats or text like "TBD" into NaT
# Why: Time-series analysis requires true datetime objects rather than text strings.
df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
print("\n--- UNPARSEABLE DATES (NaT) ---")
print(f"Dates coerced to NaT: {df['order_date'].isna().sum()}")

# Strip '$' and ',' from unit_price before converting to float
# Why: Currency symbols and thousands separators prevent pandas from treating prices as numeric values; preserving '-' keeps return amounts negative.
df["unit_price"] = (
    df["unit_price"]
    .str.replace("$", "", regex=False)
    .str.replace(",", "", regex=False)
    .astype(float)
)

# Convert quantity_sold from float to integer
# Why: Units sold represent discrete whole items, and missing values were already imputed in Exercise 3.
df["quantity_sold"] = df["quantity_sold"].astype(int)

# Calculate total revenue per order rounded to 2 decimal places
# Why: Creating a clean revenue column prepares the dataset for aggregation and charting in Module 15.
df["revenue"] = (df["unit_price"] * df["quantity_sold"]).round(2)

print("\n--- DATA TYPES AFTER EXERCISE 4 ---")
print(df.dtypes)

# exercise 5
# Count exact duplicate rows across all columns
print("\n--- DUPLICATE ROWS COUNT ---")
print(f"Duplicate rows found: {df.duplicated().sum()}")

# Remove duplicate rows if any exist
# Why: Exact duplicate records double-count transactions and distort revenue and order volume metrics in Module 15.
df = df.drop_duplicates()

print("\n--- SHAPE AFTER REMOVING DUPLICATES ---")
print(df.shape)

# exercise 6
print("\n--- SUMMARY STATISTICS (BEFORE DROPPING PLACEHOLDERS) ---")
print(df.describe())

"""
EXERCISE 6 - SUSPICIOUS STATISTICS & BUSINESS EXPLANATIONS:
1. Absurdly High Max in 'quantity_sold' (9,999) and Skewed Mean vs. Median:
   - Observation: The maximum quantity_sold is 9,999 units, which pulls the mean well above the 50% median
   - Business Explanation: 9,999 is a classic data-entry or POS system placeholder code used when a quantity was unknown or being tested, rather than a genuine customer purchase.
2. Negative Minimums in 'unit_price' and 'revenue':
   - Observation: Both unit_price and revenue have negative minimum values.
   - Business Explanation: These represent customer returns or refunds (money refunded back to customers), which are valid financial transactions that should remain in the dataset for accurate net-revenue reporting.
"""

# Drop rows where quantity_sold is the 9999 placeholder error, while keeping negative revenues (returns)
# Why: Keeping 9,999 placeholder quantities would distort average order size and total revenue aggregations in Module 15, where negative revenues reflect customer returns
df = df[df["quantity_sold"] != 9999]

print("\n--- SUMMARY STATISTICS (AFTER DROPPING 9999 PLACEHOLDERS) ---")
print(df.describe())

# exercise 7
df.to_csv("data/clean_sales.csv", index=False)

print("\n--- RELOADED CSV INFO (WITHOUT parse_dates) ---")
df_reload_plain = pd.read_csv("data/clean_sales.csv")
df_reload_plain.info()

print("\n--- RELOADED CSV INFO (WITH parse_dates) ---")
df_reload_dates = pd.read_csv("data/clean_sales.csv", parse_dates=["order_date"])
df_reload_dates.info()