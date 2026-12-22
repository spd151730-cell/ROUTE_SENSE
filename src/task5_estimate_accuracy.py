
import pandas as pd
from pathlib import Path

# Project folders
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

INPUT_FILE = DATA_DIR / "route_sense_deliveries.csv"

# Read original dataset
df = pd.read_csv(INPUT_FILE)

print("\n===== ROUTE SENSE TASK 5 =====")
print("Original records:", len(df))

# Convert required columns
df["first_estimate_minutes"] = pd.to_numeric(
    df["first_estimate_minutes"], errors="coerce"
)

df["actual_duration_minutes"] = pd.to_numeric(
    df["actual_duration_minutes"], errors="coerce"
)

df["pickup_datetime"] = pd.to_datetime(
    df["pickup_datetime"], errors="coerce"
)

df["actual_arrival"] = pd.to_datetime(
    df["actual_arrival"], errors="coerce"
)

# Check actual duration against original timestamps
df["timestamp_duration_minutes"] = (
    df["actual_arrival"] - df["pickup_datetime"]
).dt.total_seconds() / 60

df["duration_check"] = (
    df["timestamp_duration_minutes"]
    - df["actual_duration_minutes"]
).abs()

# Identify records suitable for accuracy calculation
completed = df["delivery_status"].astype(str).str.strip().str.lower() == "completed"

valid = (
    completed
    & df["first_estimate_minutes"].notna()
    & df["actual_duration_minutes"].notna()
    & df["pickup_datetime"].notna()
    & df["actual_arrival"].notna()
    & (df["timestamp_duration_minutes"] >= 0)
    & (df["duration_check"] <= 1)
)

# Create separate copies
used = df.loc[valid].copy()
excluded = df.loc[~valid].copy()

# Calculate estimate errors
used["signed_error_minutes"] = (
    used["actual_duration_minutes"]
    - used["first_estimate_minutes"]
)

used["absolute_error_minutes"] = (
    used["signed_error_minutes"].abs()
)

# Annotate every included trip
def explain_error(error):
    if error > 0:
        return "Allowed too little time"
    elif error < 0:
        return "Allowed too much time"
    return "Exact estimate"

used["estimate_result"] = used["signed_error_minutes"].apply(explain_error)

used["annotation"] = (
    "Actual: "
    + used["actual_duration_minutes"].round(1).astype(str)
    + " min; Estimate: "
    + used["first_estimate_minutes"].round(1).astype(str)
    + " min; Signed error: "
    + used["signed_error_minutes"].round(1).astype(str)
    + " min"
)

# Summary calculation
def calculate_summary(data, group_name):
    if len(data) == 0:
        return {
            "group": group_name,
            "trips_used": 0,
            "average_signed_error_minutes": None,
            "average_absolute_error_minutes": None,
            "too_little_time": 0,
            "too_much_time": 0,
            "exact_estimates": 0
        }

    return {
        "group": group_name,
        "trips_used": len(data),
        "average_signed_error_minutes": round(
            data["signed_error_minutes"].mean(), 2
        ),
        "average_absolute_error_minutes": round(
            data["absolute_error_minutes"].mean(), 2
        ),
        "too_little_time": int(
            (data["signed_error_minutes"] > 0).sum()
        ),
        "too_much_time": int(
            (data["signed_error_minutes"] < 0).sum()
        ),
        "exact_estimates": int(
            (data["signed_error_minutes"] == 0).sum()
        )
    }

# Overall result
overall = calculate_summary(used, "All eligible completed trips")

# Compare areas
area_results = []

for area, group in used.groupby("area"):
    area_results.append(calculate_summary(group, str(area)))

# Compare delivery methods
method_results = []

for method, group in used.groupby("delivery_method"):
    method_results.append(calculate_summary(group, str(method)))

# Combine comparisons
comparison = pd.DataFrame(
    [overall] + area_results + method_results
)

# Explain excluded records
def exclusion_reason(row):
    status = str(row["delivery_status"]).strip().lower()

    if status == "unfinished":
        return "Unfinished: no actual completed journey time"
    if status == "cancelled":
        return "Cancelled: no completed journey time"
    if status != "completed":
        return "Not marked as completed"
    if pd.isna(row["first_estimate_minutes"]):
        return "Missing first estimate"
    if pd.isna(row["actual_duration_minutes"]):
        return "Missing actual duration"
    if pd.isna(row["pickup_datetime"]) or pd.isna(row["actual_arrival"]):
        return "Missing original journey timestamp"
    if row["timestamp_duration_minutes"] < 0:
        return "Arrival timestamp is before pickup"
    if row["duration_check"] > 1:
        return "Actual duration does not match original timestamps"
    return "Not eligible for the accuracy calculation"

excluded["exclusion_reason"] = excluded.apply(
    exclusion_reason, axis=1
)

# Save outputs
used.to_csv(DATA_DIR / "task5_trip_accuracy.csv", index=False)
excluded.to_csv(DATA_DIR / "task5_excluded_records.csv", index=False)
comparison.to_csv(DATA_DIR / "task5_accuracy_comparison.csv", index=False)

# Create readable report
report = []

report.append("===== ROUTE SENSE TASK 5 REPORT =====")
report.append(f"Original records: {len(df)}")
report.append(f"Trips used in accuracy calculation: {len(used)}")
report.append(f"Records excluded from accuracy calculation: {len(excluded)}")
report.append("")

report.append("OVERALL ACCURACY")
report.append("-----------------")

if len(used) > 0:
    report.append(
        f"Average signed error: "
        f"{used['signed_error_minutes'].mean():.2f} minutes"
    )
    report.append(
        f"Average absolute error: "
        f"{used['absolute_error_minutes'].mean():.2f} minutes"
    )
    report.append(
        f"Allowed too little time: "
        f"{(used['signed_error_minutes'] > 0).sum()} trips"
    )
    report.append(
        f"Allowed too much time: "
        f"{(used['signed_error_minutes'] < 0).sum()} trips"
    )
    report.append(
        f"Exact estimates: "
        f"{(used['signed_error_minutes'] == 0).sum()} trips"
    )
else:
    report.append("No eligible completed trips were available.")

report.append("")
report.append("AREA AND DELIVERY METHOD COMPARISON")
report.append("------------------------------------")
report.append(comparison.to_string(index=False))

report.append("")
report.append("EXCLUDED RECORDS")
report.append("----------------")
report.append(
    excluded["exclusion_reason"].value_counts().to_string()
    if len(excluded) > 0 else "No records excluded."
)

report.append("")
report.append("NOTE")
report.append(
    "Positive signed error means the actual journey took longer "
    "than estimated. Negative signed error means the estimate "
    "allowed more time than the actual journey."
)
report.append(
    "Unfinished and cancelled trips are kept in the excluded file "
    "but are not used to calculate completed-trip estimate accuracy."
)
report.append(
    "Actual duration was checked against pickup and arrival timestamps. "
    "The original dataset was not modified."
)

with open(DATA_DIR / "task5_accuracy_report.txt", "w", encoding="utf-8") as file:
    file.write("\n".join(report))

# Display results
print("\n===== OVERALL ACCURACY =====")
print(comparison.head(1).to_string(index=False))

print("\n===== AREA AND METHOD COMPARISON =====")
print(comparison.to_string(index=False))

print("\n===== EXCLUDED RECORDS =====")
print(
    excluded["exclusion_reason"].value_counts()
    if len(excluded) > 0 else "No records excluded."
)

print("\nFiles created:")
print("- data/task5_trip_accuracy.csv")
print("- data/task5_excluded_records.csv")
print("- data/task5_accuracy_comparison.csv")
print("- data/task5_accuracy_report.txt")

print("\nSUCCESS: Task 5 analysis completed.")
print("Original dataset remains unchanged.")
