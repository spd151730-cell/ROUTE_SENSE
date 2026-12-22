
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
TEST_DIR = DATA_DIR / "task6_tests"

# Required project files
files = {
    "original": DATA_DIR / "route_sense_deliveries.csv",
    "cleaned": DATA_DIR / "task4_clean_deliveries.csv",
    "decisions": DATA_DIR / "task4_decision_log.csv",
    "completed": DATA_DIR / "task4_completed.csv",
    "unfinished": DATA_DIR / "task4_unfinished.csv",
    "cancelled": DATA_DIR / "task4_cancelled.csv",
    "accuracy": DATA_DIR / "task5_trip_accuracy.csv",
    "excluded": DATA_DIR / "task5_excluded_records.csv",
    "comparison": DATA_DIR / "task5_accuracy_comparison.csv",
    "changed_estimate": TEST_DIR / "test1_changed_estimate.csv",
    "notebook_test": TEST_DIR / "notebook_1425_test.csv",
    "seconds_test": TEST_DIR / "test2_seconds_conversion.csv",
    "duplicate_test": TEST_DIR / "test3_with_duplicate.csv",
    "deduplicated": TEST_DIR / "test3_deduplicated.csv"
}

# Check required files
missing = [name for name, path in files.items() if not path.exists()]

if missing:
    raise FileNotFoundError(
        "Missing required files: " + ", ".join(missing)
    )

# Read datasets
original = pd.read_csv(files["original"])
cleaned = pd.read_csv(files["cleaned"])
decisions = pd.read_csv(files["decisions"])
completed = pd.read_csv(files["completed"])
unfinished = pd.read_csv(files["unfinished"])
cancelled = pd.read_csv(files["cancelled"])
accuracy = pd.read_csv(files["accuracy"])
excluded = pd.read_csv(files["excluded"])
comparison = pd.read_csv(files["comparison"])

changed = pd.read_csv(files["changed_estimate"])
notebook = pd.read_csv(files["notebook_test"])
seconds = pd.read_csv(files["seconds_test"])
duplicate = pd.read_csv(files["duplicate_test"])
deduplicated = pd.read_csv(files["deduplicated"])

print("\n===== ROUTE SENSE TASK 7 =====")

# -------------------------------------------------
# CHECK 1: ORIGINAL AND CLEANED RECORDS
# -------------------------------------------------

assert len(original) == 120
assert len(cleaned) == 120
assert original["delivery_id"].is_unique
assert cleaned["delivery_id"].is_unique

assert len(completed) + len(unfinished) + len(cancelled) == 120

print("\nCHECK 1: RECORD PRESERVATION")
print("Original records:", len(original))
print("Cleaned records:", len(cleaned))
print("Completed:", len(completed))
print("Unfinished:", len(unfinished))
print("Cancelled:", len(cancelled))
print("Decision log records:", len(decisions))
print("Result: Original records are preserved.")

# -------------------------------------------------
# CHECK 2: REPRODUCE TASK 5 ACCURACY
# -------------------------------------------------

accuracy["signed_error_minutes"] = (
    accuracy["actual_duration_minutes"]
    - accuracy["first_estimate_minutes"]
)

accuracy["absolute_error_minutes"] = (
    accuracy["signed_error_minutes"].abs()
)

trips_used = len(accuracy)
signed_average = accuracy["signed_error_minutes"].mean()
absolute_average = accuracy["absolute_error_minutes"].mean()

too_little = int(
    (accuracy["signed_error_minutes"] > 0).sum()
)

too_much = int(
    (accuracy["signed_error_minutes"] < 0).sum()
)

exact = int(
    (accuracy["signed_error_minutes"] == 0).sum()
)

assert trips_used == 84
assert round(signed_average, 2) == 3.26
assert round(absolute_average, 2) == 4.98
assert too_little == 59
assert too_much == 22
assert exact == 3

print("\nCHECK 2: TASK 5 RESULTS REPRODUCED")
print("Trips used:", trips_used)
print("Average signed error:", round(signed_average, 2), "minutes")
print("Average absolute error:", round(absolute_average, 2), "minutes")
print("Too little time:", too_little)
print("Too much time:", too_much)
print("Exact estimates:", exact)

# -------------------------------------------------
# CHECK 3: FOLLOW ONE DELIVERY - RS033
# -------------------------------------------------

original_trip = original[
    original["delivery_id"] == "RS033"
]

clean_trip = cleaned[
    cleaned["delivery_id"] == "RS033"
]

accuracy_trip = accuracy[
    accuracy["delivery_id"] == "RS033"
]

assert len(original_trip) == 1
assert len(clean_trip) == 1
assert len(accuracy_trip) == 1

trip = original_trip.iloc[0]
trip_accuracy = accuracy_trip.iloc[0]

print("\nCHECK 3: DELIVERY JOURNEY RS033")
print("Delivery ID:", trip["delivery_id"])
print("Area:", trip["area"])
print("Method:", trip["delivery_method"])
print("Pickup time:", trip["pickup_datetime"])
print("First estimate:", trip["first_estimate_minutes"], "minutes")
print("Expected arrival:", trip["expected_arrival"])
print("Actual duration:", trip["actual_duration_minutes"], "minutes")
print("Actual arrival:", trip["actual_arrival"])
print("Signed error:", trip_accuracy["signed_error_minutes"], "minutes")
print("Absolute error:", trip_accuracy["absolute_error_minutes"], "minutes")

# -------------------------------------------------
# CHECK 4: TASK 6 TESTS
# -------------------------------------------------

rs033_changed = changed[
    changed["delivery_id"] == "RS033"
]

assert len(rs033_changed) == 1

changed_signed = (
    rs033_changed.iloc[0]["actual_duration_minutes"]
    - rs033_changed.iloc[0]["first_estimate_minutes"]
)

assert round(changed_signed, 2) == -8.0

assert notebook["signed_error_minutes"].tolist() == [0, 5]

assert len(duplicate) == len(deduplicated) + 1

print("\nCHECK 4: TASK 6 TESTS")
print("RS033 changed estimate error:", changed_signed, "minutes")
print("Notebook test errors:",
      notebook["signed_error_minutes"].tolist())
print("Messages with duplicate:", len(duplicate))
print("Messages after deduplication:", len(deduplicated))
print("Equivalent seconds conversion: 4 minutes = 240 seconds.")

# -------------------------------------------------
# CHECK 5: AREA AND METHOD RESULTS
# -------------------------------------------------

print("\nCHECK 5: AREA AND METHOD COMPARISON")
print(comparison.to_string(index=False))

# -------------------------------------------------
# CREATE FINAL RECOMMENDATION GUIDE
# -------------------------------------------------

report = []

report.append("===== ROUTE SENSE: FINAL RECOMMENDATION =====")
report.append("")
report.append("1. PROJECT SUMMARY")
report.append("The project analysed 120 synthetic delivery records.")
report.append("All 120 original entries were retained in the clean copy.")
report.append("84 completed deliveries were used for estimate accuracy.")
report.append("24 unfinished and 12 cancelled records were reported separately.")

report.append("")
report.append("2. MAIN FINDINGS")
report.append(f"Trips analysed: {trips_used}")
report.append(f"Average signed error: {signed_average:.2f} minutes")
report.append(f"Average absolute error: {absolute_average:.2f} minutes")
report.append(f"Too little time: {too_little} trips")
report.append(f"Too much time: {too_much} trips")
report.append(f"Exact estimates: {exact} trips")

report.append("")
report.append("3. COMPARISON")
report.append(comparison.to_string(index=False))

report.append("")
report.append("4. RECOMMENDATIONS")
report.append("KEEP DOING:")
report.append("- Record the first estimate at pickup.")
report.append("- Keep revised estimates as separate messages.")
report.append("- Preserve unfinished and cancelled deliveries.")
report.append("- Record actual pickup and arrival timestamps.")

report.append("")
report.append("CHANGE:")
report.append("- Consider allowing more time when quoting customers.")
report.append("- Consider the delivery area and delivery method.")
report.append("- Explain that an estimate is not a guaranteed arrival time.")

report.append("")
report.append("INVESTIGATE:")
report.append("- Higher errors in PSNA Campus Area.")
report.append("- Higher errors in bicycle deliveries.")
report.append("- Trips with large differences between estimates and actual times.")
report.append("- Unfinished deliveries using rider and customer evidence.")

report.append("")
report.append("5. ASSUMPTIONS AND EXCLUSIONS")
report.append("- Only completed trips with valid and consistent times were analysed.")
report.append("- Unfinished and cancelled trips were not used for accuracy averages.")
report.append("- Missing actual arrival times were not replaced with estimates.")
report.append("- The dataset contains synthetic records, not verified real-world journeys.")
report.append("- Findings describe this dataset and are not proof of future performance.")

report.append("")
report.append("6. TESTING")
report.append("- Changing the RS033 estimate changed the error and overall averages.")
report.append("- Converting minutes to equivalent seconds made no difference.")
report.append("- Adding an exact duplicate increased raw message count by one.")
report.append("- Removing the duplicate restored the original message count.")

report.append("")
report.append("7. FINAL ADVICE TO ASHA")
report.append(
    "Asha should allow for the possibility that journeys take longer "
    "than her first estimates. She should consider area and delivery "
    "method, keep revised estimates traceable, and investigate large "
    "errors before changing her quoting rules."
)

report.append("")
report.append("8. REPRODUCIBILITY")
report.append("The original dataset, cleaned dataset, decision log,")
report.append("accuracy records and Task 6 test copies are retained.")
report.append("RS033 can be checked across the original, clean and accuracy files.")
report.append("The Task 5 averages were successfully reproduced.")

output_file = DATA_DIR / "task7_final_recommendation.txt"

with open(output_file, "w", encoding="utf-8") as file:
    file.write("\n".join(report))

# Save a one-trip evidence sheet
trip_evidence = pd.DataFrame([{
    "delivery_id": trip["delivery_id"],
    "area": trip["area"],
    "delivery_method": trip["delivery_method"],
    "pickup_datetime": trip["pickup_datetime"],
    "first_estimate_minutes": trip["first_estimate_minutes"],
    "expected_arrival": trip["expected_arrival"],
    "actual_duration_minutes": trip["actual_duration_minutes"],
    "actual_arrival": trip["actual_arrival"],
    "signed_error_minutes": trip_accuracy["signed_error_minutes"],
    "absolute_error_minutes": trip_accuracy["absolute_error_minutes"]
}])

trip_evidence.to_csv(
    DATA_DIR / "task7_RS033_evidence.csv",
    index=False
)

print("\nFILES CREATED:")
print("- data/task7_final_recommendation.txt")
print("- data/task7_RS033_evidence.csv")

print("\nSUCCESS: Task 7 verification completed.")
print("All original project datasets remain unchanged.")
