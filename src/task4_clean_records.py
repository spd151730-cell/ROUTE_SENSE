
import pandas as pd
from pathlib import Path

# Project folders
PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_DIR / "data"

INPUT_FILE = DATA_DIR / "route_sense_deliveries.csv"

CLEAN_FILE = DATA_DIR / "task4_clean_deliveries.csv"
DECISION_FILE = DATA_DIR / "task4_decision_log.csv"

COMPLETED_FILE = DATA_DIR / "task4_completed.csv"
UNFINISHED_FILE = DATA_DIR / "task4_unfinished.csv"
CANCELLED_FILE = DATA_DIR / "task4_cancelled.csv"
UNRESOLVED_FILE = DATA_DIR / "task4_unresolved.csv"


def main():

    print("\n===== ROUTE SENSE TASK 4 =====")

    # 1. Load original dataset
    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            "Original dataset not found in the data folder."
        )

    original = pd.read_csv(INPUT_FILE)

    # Create a separate working copy
    df = original.copy(deep=True)

    # Give every original entry a unique reference
    df.insert(
        0,
        "original_row_id",
        [f"OR{i:03d}" for i in range(1, len(df) + 1)]
    )

    print("Original records:", len(df))

    # 2. Convert date columns
    date_columns = [
        "pickup_datetime",
        "actual_arrival"
    ]

    for column in date_columns:
        if column in df.columns:
            df[column] = pd.to_datetime(
                df[column], errors="coerce"
            )

    # 3. Prepare cleaning decision columns
    df["calculated_duration_minutes"] = pd.NA
    df["review_status"] = "Needs review"
    df["cleaning_decision"] = ""
    df["decision_reason"] = ""
    df["can_verify"] = "No"
    df["evidence_needed"] = ""

    # 4. Inspect every delivery
    for index, row in df.iterrows():

        status = str(row.get("delivery_status", "")).strip().lower()

        pickup = row.get("pickup_datetime")
        arrival = row.get("actual_arrival")

        actual_duration = row.get("actual_duration_minutes")

        # Calculate journey duration when timestamps are available
        duration = None

        if pd.notna(pickup) and pd.notna(arrival):
            duration = (arrival - pickup).total_seconds() / 60

            df.at[index, "calculated_duration_minutes"] = round(
                duration, 2
            )

        # A. Cancelled deliveries
        if status == "cancelled":

            df.at[index, "review_status"] = "Cancelled"
            df.at[index, "cleaning_decision"] = "KEEP"
            df.at[index, "decision_reason"] = (
                "Cancelled delivery retained for reporting."
            )
            df.at[index, "can_verify"] = "Yes"
            df.at[index, "evidence_needed"] = (
                "Cancellation record and reason"
            )

        # B. Unfinished deliveries
        elif status == "unfinished":

            df.at[index, "review_status"] = "Unfinished"
            df.at[index, "cleaning_decision"] = "KEEP"
            df.at[index, "decision_reason"] = (
                "Parcel has not completed its journey. "
                "Missing arrival time is expected."
            )
            df.at[index, "can_verify"] = "Partially"
            df.at[index, "evidence_needed"] = (
                "Latest rider GPS update and delivery confirmation"
            )

        # C. Completed deliveries
        elif status == "completed":

            if pd.isna(pickup) or pd.isna(arrival):

                df.at[index, "review_status"] = "Unresolved"
                df.at[index, "cleaning_decision"] = "SET ASIDE"
                df.at[index, "decision_reason"] = (
                    "Completed delivery has a missing pickup or "
                    "arrival timestamp."
                )
                df.at[index, "can_verify"] = "No"
                df.at[index, "evidence_needed"] = (
                    "Original rider log and delivery proof"
                )

            elif duration < 0:

                df.at[index, "review_status"] = "Unresolved"
                df.at[index, "cleaning_decision"] = "SET ASIDE"
                df.at[index, "decision_reason"] = (
                    "Arrival is earlier than pickup. "
                    "Possible date or recording error."
                )
                df.at[index, "can_verify"] = "No"
                df.at[index, "evidence_needed"] = (
                    "GPS history and original timestamps"
                )

            elif duration > 180:

                df.at[index, "review_status"] = "Needs investigation"
                df.at[index, "cleaning_decision"] = "SET ASIDE"
                df.at[index, "decision_reason"] = (
                    "Journey exceeds 180 minutes. "
                    "It may be a genuine delay or recording mistake."
                )
                df.at[index, "can_verify"] = "Partially"
                df.at[index, "evidence_needed"] = (
                    "Rider GPS history, route details and delivery proof"
                )

            else:

                df.at[index, "review_status"] = "Verified from available data"
                df.at[index, "cleaning_decision"] = "KEEP"
                df.at[index, "decision_reason"] = (
                    "Completed journey has valid pickup and arrival "
                    "timestamps and a non-negative duration."
                )
                df.at[index, "can_verify"] = "Yes"
                df.at[index, "evidence_needed"] = (
                    "Retain original delivery record"
                )

        # D. Unknown status
        else:

            df.at[index, "review_status"] = "Unresolved"
            df.at[index, "cleaning_decision"] = "SET ASIDE"
            df.at[index, "decision_reason"] = (
                "Delivery status is missing or not recognised."
            )
            df.at[index, "can_verify"] = "No"
            df.at[index, "evidence_needed"] = (
                "Original order and delivery status records"
            )

    # 5. Check possible duplicate events
    comparison_columns = [
        "area",
        "pickup_location",
        "drop_location",
        "delivery_method",
        "pickup_datetime",
        "actual_arrival"
    ]

    available_columns = [
        col for col in comparison_columns if col in df.columns
    ]

    if available_columns:

        duplicate_mask = df.duplicated(
            subset=available_columns,
            keep=False
        )

        df["possible_duplicate"] = duplicate_mask

        # Do not delete similar-looking entries.
        df.loc[
            duplicate_mask,
            "decision_reason"
        ] += " Similar event details found; verify parcel and order IDs."

        df.loc[
            duplicate_mask,
            "review_status"
        ] = "Needs duplicate review"

    else:
        df["possible_duplicate"] = False

    # 6. Save complete clean working copy
    df.to_csv(CLEAN_FILE, index=False)

    # 7. Save decision log
    decision_columns = [
        "original_row_id",
        "delivery_id",
        "delivery_status",
        "review_status",
        "cleaning_decision",
        "decision_reason",
        "can_verify",
        "evidence_needed",
        "possible_duplicate"
    ]

    decision_log = df[decision_columns].copy()
    decision_log.to_csv(DECISION_FILE, index=False)

    # 8. Separate delivery categories
    df[df["review_status"] == "Verified from available data"].to_csv(
        COMPLETED_FILE, index=False
    )

    df[df["review_status"] == "Unfinished"].to_csv(
        UNFINISHED_FILE, index=False
    )

    df[df["review_status"] == "Cancelled"].to_csv(
        CANCELLED_FILE, index=False
    )

    df[
        df["review_status"].isin([
            "Unresolved",
            "Needs investigation",
            "Needs duplicate review"
        ])
    ].to_csv(UNRESOLVED_FILE, index=False)

    # 9. Display summary
    print("\n===== CLEANING SUMMARY =====")

    print("Original records:", len(original))
    print("Records in clean copy:", len(df))

    print("\nReview categories:")
    print(df["review_status"].value_counts().to_string())

    print("\nCleaning decisions:")
    print(df["cleaning_decision"].value_counts().to_string())

    print("\nVerification status:")
    print(df["can_verify"].value_counts().to_string())

    # 10. Validate that no original entries were lost
    assert len(df) == len(original)
    assert df["original_row_id"].is_unique
    assert df["delivery_id"].equals(original["delivery_id"])

    print("\nFiles created:")
    print("- data/task4_clean_deliveries.csv")
    print("- data/task4_decision_log.csv")
    print("- data/task4_completed.csv")
    print("- data/task4_unfinished.csv")
    print("- data/task4_cancelled.csv")
    print("- data/task4_unresolved.csv")

    print("\nSUCCESS: Task 4 cleaning completed.")
    print("Every original delivery entry is retained.")
    print("Original dataset remains unchanged.")


if __name__ == "__main__":
    main()
