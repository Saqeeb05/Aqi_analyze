import pandas as pd
from pathlib import Path

project_folder = Path(__file__).parent
input_file = project_folder / "data" / "processed" / "air_quality_clean.csv"
output_folder = project_folder / "data" / "processed"

df = pd.read_csv(input_file)

# Check how many readings are present for each pollutant
print("Available readings by pollutant:")
for pollutant, group in df.groupby("pollutant_id"):
    valid = group["pollutant_avg"].notna().sum()
    total = len(group)
    print(f"{pollutant}: {valid} readings out of {total}")

# Keep only PM2.5 rows that have an average reading
pm25 = df[
    (df["pollutant_id"] == "PM2.5")
    & df["pollutant_avg"].notna()
].copy()

print(f"\nUsable PM2.5 readings: {len(pm25)}")

# Summarize the available readings by city
city_summary = (
    pm25.groupby("city")
    .agg(
        reading_count=("pollutant_avg", "count"),
        average_pm25=("pollutant_avg", "mean"),
        median_pm25=("pollutant_avg", "median"),
        min_pm25=("pollutant_avg", "min"),
        max_pm25=("pollutant_avg", "max"),
    )
    .reset_index()
    .sort_values("average_pm25", ascending=False)
)

# Save the summary so it can be opened in Excel
output_file = output_folder / "pm25_city_summary.csv"
city_summary.to_csv(output_file, index=False)

print("\nPM2.5 summary by city:")
print(city_summary.to_string(index=False))
print(f"\nSaved city summary to:\n{output_file}")