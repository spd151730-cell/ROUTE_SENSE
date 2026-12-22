
import pandas as pd
from pathlib import Path

# Locate project folders
PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_DIR / "data"

ORIGINAL_FILE = DATA_DIR / "route_sense_deliveries.csv"
DELIVERIES_COPY = DATA_DIR / "task2_deliveries.csv"
ESTIMATES_FILE = DATA_DIR / "task2_estimates.csv"


def main():

    # Check whether the original dataset exists
    if not ORIGINAL_FILE.exists():
        raise FileNotFoundError(
            "Original dataset not found. "
            "Check the data folder and CSV filename."
        )

    # Read original dataset
    original = pd.read_csv(ORIGINAL_FILE)

    # Create a separate working copy
    working = original.copy(deep=True)

    # Assign unique original row IDs
    working.insert(
        0,
        "original_row_id",
        [f"OR{i:03d}" for i in range(1, len(working) + 1)]
    )

    # Save delivery working copy
    working.to_csv(DELIVERIES_COPY, index=False)

    # Create initial estimate records
    estimate_rows = []

    for _, row in working.iterrows():

        estimate_rows.append({
            "estimate_id": f"EST-{row['delivery_id']}-01",
            "delivery_id": row["delivery_id"],
            "original_row_id": row["original_row_id"],
            "estimate_number": 1,
            "estimate_type": "Initial estimate",
            "estimate_made_at": row["pickup_datetime"],
            "information_received_at": row["pickup_datetime"],
            "estimate_value": int(row["first_estimate_minutes"]),
            "estimate_unit": "minutes",
            "expected_arrival": row["expected_arrival"],
            "information_source": "Pickup-time details",
            "message_to_customer": (
                f"Your parcel is expected in "
                f"{int(row['first_estimate_minutes'])} minutes."
            ),
            "estimate_basis": row["estimate_basis"],
            "record_type": "Synthetic"
        })

    # Add a rider update for delivery RS033
    target_id = "RS033"

    target = working.loc[
        working["delivery_id"] == target_id
    ]

    if target.empty:
        raise ValueError("Delivery RS033 was not found.")

    target_row = target.iloc[0]

    # Rider update received 4 minutes after pickup
    update_time = (
        pd.Timestamp(target_row["pickup_datetime"])
        + pd.Timedelta(minutes=4)
    )

    revised_minutes = 4

    revised_arrival = (
        update_time + pd.Timedelta(minutes=revised_minutes)
    )

    estimate_rows.append({
        "estimate_id": "EST-RS033-02",
        "delivery_id": "RS033",
        "original_row_id": target_row["original_row_id"],
        "estimate_number": 2,
        "estimate_type": "Revised estimate",
        "estimate_made_at": update_time,
        "information_received_at": update_time,
        "estimate_value": revised_minutes,
        "estimate_unit": "minutes",
        "expected_arrival": revised_arrival,
        "information_source": "Rider update: parcel is nearby",
        "message_to_customer": (
            "Rider update: your parcel is nearby and "
            "should arrive in approximately 4 minutes."
        ),
        "estimate_basis": (
            "Synthetic rider update received during the journey; "
            "4 minutes remaining was estimated at the update time."
        ),
        "record_type": "Synthetic"
    })

    # Create estimates DataFrame
    estimates = pd.DataFrame(estimate_rows)

    # Save estimates
    estimates.to_csv(ESTIMATES_FILE, index=False)

    # Display results
    print("\n===== ROUTE SENSE TASK 2 =====")
    print("Original dataset rows:", len(original))
    print("Working delivery rows:", len(working))
    print("Estimate messages:", len(estimates))

    print("\nFiles created:")
    print("- data/task2_deliveries.csv")
    print("- data/task2_estimates.csv")

    # Display RS033 journey
    print("\n===== TRACE ONE DELIVERY: RS033 =====")

    trace = estimates[
        estimates["delivery_id"] == "RS033"
    ].sort_values("estimate_number")

    print(
        trace[
            [
                "estimate_id",
                "delivery_id",
                "estimate_number",
                "estimate_type",
                "information_received_at",
                "estimate_value",
                "estimate_unit",
                "expected_arrival",
                "information_source"
            ]
        ].to_string(index=False)
    )

    # Validation
    assert len(working) == len(original)
    assert working["delivery_id"].is_unique
    assert working["original_row_id"].is_unique
    assert estimates["estimate_id"].is_unique

    assert set(estimates["delivery_id"]).issubset(
        set(working["delivery_id"])
    )

    assert (
        estimates["delivery_id"] == "RS033"
    ).sum() == 2

    print("\nSUCCESS: Task 2 journey records created and validated.")
    print("The original CSV was not modified.")


if __name__ == "__main__":
    main()
