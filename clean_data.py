import pandas as pd
from pathlib import Path

# Find the project folder and set the input and output file paths
project_folder = Path(__file__).parent
input_file = project_folder / "data" / "raw" / "3b01bcb8-0b14-4abf-b6f2-c1bfd384ba69.csv"
output_file = project_folder / "data" / "processed" / "air_quality_clean.csv"

# Create the processed folder if it doesn't exist yet
output_file.parent.mkdir(parents=True, exist_ok=True)

# 1. Load the CSV. Treat "NA" and empty cells as missing values.
df = pd.read_csv(input_file, na_values=["NA", ""])

print("Rows and columns before cleaning:", df.shape)
print("\nColumn names:")
print(df.columns.tolist())

# 2. Remove spaces around text values
text_columns = ["country", "state", "city", "station", "pollutant_id"]
for column in text_columns:
    df[column] = df[column].astype("string").str.strip()

# 3. Convert the measurement columns into numbers
measurement_columns = ["pollutant_min", "pollutant_max", "pollutant_avg"]
for column in measurement_columns:
    df[column] = pd.to_numeric(df[column], errors="coerce")

# 4. Convert the timestamp text into a date and time
df["last_update"] = pd.to_datetime(
    df["last_update"],
    format="%d-%m-%Y %H:%M:%S",
    errors="coerce"
)

# 5. Check missing values before removing duplicates
print("\nMissing values before removing duplicates:")
print(df.isna().sum())

# 6. Remove rows that are exact copies of another row
rows_before = len(df)
df = df.drop_duplicates()
rows_after = len(df)

print(f"\nExact duplicate rows removed: {rows_before - rows_after}")
print("Rows after removing exact duplicates:", rows_after)

# 7. Check for impossible min/max pairs
bad_ranges = df[
    df["pollutant_min"].notna()
    & df["pollutant_max"].notna()
    & (df["pollutant_min"] > df["pollutant_max"])
]

print("\nRows where minimum is greater than maximum:", len(bad_ranges))

# 8. Check which dates are in the file
print("\nDate range:")
print("Earliest:", df["last_update"].min())
print("Latest:  ", df["last_update"].max())
print("Different timestamps:", df["last_update"].nunique())

# 9. Check available pollutants
print("\nRows by pollutant:")
print(df["pollutant_id"].value_counts(dropna=False))

# 10. Save the cleaned copy
df.to_csv(output_file, index=False)

print("\nCleaned file saved to:")
print(output_file)