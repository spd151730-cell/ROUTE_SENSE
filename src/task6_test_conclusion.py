
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
TEST_DIR = DATA_DIR / "task6_tests"

TEST_DIR.mkdir(exist_ok=True)

ACCURACY_FILE = DATA_DIR / "task5_trip_accuracy.csv"
MESSAGES_FILE = DATA_DIR / "task2_estimates.csv"

# Read previous task outputs
accuracy = pd.read_csv(ACCURACY_FILE)
messages = pd.read_csv(MESSAGES_FILE)

print("\n===== ROUTE SENSE TASK 6 =====")

# -------------------------------------------------
# BASELINE
# -------------------------------------------------

def calculate_metrics(data):
    signed = data["actual_duration_minutes"] - data["first_estimate_minutes"]

    return {
        "trips": len(data),
        "average_signed_error": round(signed.mean(), 2),
        "average_absolute_error": round(signed.abs().mean(), 2)
    }

baseline = calculate_metrics(accuracy)

print("\nBASELINE RESULTS")
print(baseline)

# -------------------------------------------------
# TEST 1: CHANGE ONE REAL DELIVERY ESTIMATE
# RS033: original estimate = 9 minutes
# Actual duration = 7 minutes
# Change estimate to 15 minutes.
# -------------------------------------------------

test1 = accuracy.copy(deep=True)

selected = test1["delivery_id"] == "RS033"

if selected.sum() != 1:
    raise ValueError("RS033 was not found exactly once in Task 5 data.")

old_estimate = float(
    test1.loc[selected, "first_estimate_minutes"].iloc[0]
)

actual_duration = float(
    test1.loc[selected, "actual_duration_minutes"].iloc[0]
)

test1.loc[selected, "first_estimate_minutes"] = 15

before_error = actual_duration - old_estimate
after_error = actual_duration - 15

test1_result = calculate_metrics(test1)

test1.to_csv(
    TEST_DIR / "test1_changed_estimate.csv",
    index=False
)

# -------------------------------------------------
# NOTEBOOK EXAMPLE
# Illustrative assumption: pickup at 2:05 pm.
# Original estimate = 20 minutes.
# Actual arrival remains 2:25 pm.
# -------------------------------------------------

notebook = pd.DataFrame([
    {
        "case": "Before change",
        "pickup_time": "2:05 pm",
        "estimate_minutes": 20,
        "actual_arrival": "2:25 pm",
        "actual_duration_minutes": 20
    },
    {
        "case": "After change",
        "pickup_time": "2:05 pm",
        "estimate_minutes": 15,
        "actual_arrival": "2:25 pm",
        "actual_duration_minutes": 20
    }
])

notebook["signed_error_minutes"] = (
    notebook["actual_duration_minutes"]
    - notebook["estimate_minutes"]
)

notebook["absolute_error_minutes"] = (
    notebook["signed_error_minutes"].abs()
)

notebook.to_csv(
    TEST_DIR / "notebook_1425_test.csv",
    index=False
)

# -------------------------------------------------
# TEST 2: CONVERT MINUTES TO SECONDS
# Use the second RS033 estimate message.
# -------------------------------------------------

test2 = messages.copy(deep=True)

if "estimate_unit" not in test2.columns:
    raise ValueError("estimate_unit column not found in message file.")

if "estimate_value" not in test2.columns:
    raise ValueError("estimate_value column not found in message file.")

rs033_messages = test2[
    test2["delivery_id"].astype(str) == "RS033"
]

if len(rs033_messages) < 2:
    raise ValueError("RS033's second estimate message was not found.")

second_message_index = rs033_messages.index[1]

original_value = float(
    test2.loc[second_message_index, "estimate_value"]
)

original_unit = str(
    test2.loc[second_message_index, "estimate_unit"]
).strip().lower()

if original_unit not in ["minute", "minutes", "min"]:
    raise ValueError(
        "The selected RS033 message is not stored in minutes."
    )

seconds_value = original_value * 60

# Change only the test copy
test2.loc[second_message_index, "estimate_value"] = seconds_value
test2.loc[second_message_index, "estimate_unit"] = "seconds"

# Convert back to minutes for comparison
converted_back = seconds_value / 60

test2.to_csv(
    TEST_DIR / "test2_seconds_conversion.csv",
    index=False
)

# -------------------------------------------------
# TEST 3: ADD AN EXACT DUPLICATE MESSAGE
# -------------------------------------------------

test3 = messages.copy(deep=True)

original_message_count = len(test3)

# Select one complete message row
duplicate_message = test3.iloc[[0]].copy()

# Add an exact copy
test3_with_duplicate = pd.concat(
    [test3, duplicate_message],
    ignore_index=True
)

raw_count_after = len(test3_with_duplicate)

# Remove exact duplicate rows for analysis
test3_deduplicated = test3_with_duplicate.drop_duplicates()

unique_count_after = len(test3_deduplicated)

test3_with_duplicate.to_csv(
    TEST_DIR / "test3_with_duplicate.csv",
    index=False
)

test3_deduplicated.to_csv(
    TEST_DIR / "test3_deduplicated.csv",
    index=False
)

# -------------------------------------------------
# SAVE COMPARISON REPORT
# -------------------------------------------------

report = []

report.append("===== ROUTE SENSE TASK 6 REPORT =====")
report.append("")
report.append("BASELINE TASK 5 RESULTS")
report.append(f"Trips: {baseline['trips']}")
report.append(
    f"Average signed error: {baseline['average_signed_error']} minutes"
)
report.append(
    f"Average absolute error: {baseline['average_absolute_error']} minutes"
)

report.append("")
report.append("TEST 1: CHANGED ESTIMATE FOR RS033")
report.append(f"Original estimate: {old_estimate} minutes")
report.append("Changed estimate: 15 minutes")
report.append(f"Actual duration: {actual_duration} minutes")
report.append(f"Signed error before: {before_error} minutes")
report.append(f"Signed error after: {after_error} minutes")
report.append(f"Results after change: {test1_result}")

report.append("")
report.append("NOTEBOOK EXAMPLE: ARRIVAL AT 2:25 PM")
report.append(
    "Assumption for this illustration: pickup was at 2:05 pm."
)
report.append(
    "With a 20-minute estimate, signed error is 0 minutes."
)
report.append(
    "With a 15-minute estimate, signed error is +5 minutes."
)
report.append(
    "The actual arrival remains fixed at 2:25 pm."
)

report.append("")
report.append("TEST 2: MINUTES TO SECONDS")
report.append(f"Original value: {original_value} {original_unit}")
report.append(f"Converted value: {seconds_value} seconds")
report.append(f"Converted back: {converted_back} minutes")
report.append(
    f"Same value after conversion: {converted_back == original_value}"
)

report.append("")
report.append("TEST 3: EXACT DUPLICATE MESSAGE")
report.append(f"Original message rows: {original_message_count}")
report.append(f"Rows after adding duplicate: {raw_count_after}")
report.append(f"Rows after removing exact duplicates: {unique_count_after}")
report.append(
    "The duplicate increases the raw row count but not the unique message count."
)

report.append("")
report.append("CONCLUSION")
report.append(
    "Changing a real estimate can change the accuracy results. "
    "Changing minutes to equivalent seconds should not change the result. "
    "An exact duplicate should not affect analysis when duplicates are identified "
    "and removed before counting messages."
)
report.append(
    "All tests used separate copies. Original project datasets were not modified."
)

with open(
    TEST_DIR / "task6_test_report.txt",
    "w",
    encoding="utf-8"
) as file:
    file.write("\n".join(report))

# -------------------------------------------------
# DISPLAY RESULTS
# -------------------------------------------------

print("\nTEST 1: CHANGED ESTIMATE")
print("Delivery: RS033")
print("Original estimate:", old_estimate, "minutes")
print("New estimate: 15 minutes")
print("Actual duration:", actual_duration, "minutes")
print("Signed error before:", before_error, "minutes")
print("Signed error after:", after_error, "minutes")
print("New overall metrics:", test1_result)

print("\nNOTEBOOK EXAMPLE")
print(notebook.to_string(index=False))

print("\nTEST 2: UNIT CONVERSION")
print("Original:", original_value, original_unit)
print("Converted:", seconds_value, "seconds")
print("Converted back:", converted_back, "minutes")

print("\nTEST 3: DUPLICATE MESSAGE")
print("Original message rows:", original_message_count)
print("After adding duplicate:", raw_count_after)
print("After removing exact duplicates:", unique_count_after)

print("\nFiles created inside data/task6_tests:")
print("- test1_changed_estimate.csv")
print("- notebook_1425_test.csv")
print("- test2_seconds_conversion.csv")
print("- test3_with_duplicate.csv")
print("- test3_deduplicated.csv")
print("- task6_test_report.txt")

print("\nSUCCESS: Task 6 tests completed.")
print("Original datasets remain unchanged.")
