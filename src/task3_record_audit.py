
import pandas as pd
from pathlib import Path

# Project paths
PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_DIR / "data"

INPUT_FILE = DATA_DIR / "route_sense_deliveries.csv"
CONCERNS_FILE = DATA_DIR / "task3_concerns.csv"
SUMMARY_FILE = DATA_DIR / "task3_audit_summary.txt"


def main():

    print("\n===== ROUTE SENSE TASK 3 =====")

    # Read the original dataset
    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            "Dataset not found inside the data folder."
        )

    df = pd.read_csv(INPUT_FILE)

    print("Records inspected:", len(df))

    # Convert date and time columns
    date_columns = [
        "pickup_datetime",
        "actual_arrival",
        "order_datetime"
    ]

    for column in date_columns:
        if column in df.columns:
            df[column] = pd.to_datetime(
                df[column], errors="coerce"
            )

    concerns = []

    def add_concern(row, issue, evidence, explanation, required_evidence):
        concerns.append({
            "delivery_id": row.get("delivery_id", "Unknown"),
            "issue": issue,
            "evidence": evidence,
            "why_it_matters": explanation,
            "evidence_needed": required_evidence,
            "record_type": row.get("record_type", "Unknown")
        })

    # 1. Check missing important information
    important_columns = [
        "delivery_id",
        "pickup_datetime",
        "actual_arrival"
    ]

    for column in important_columns:
        if column in df.columns:

            missing_rows = df[df[column].isna()]

            for _, row in missing_rows.iterrows():
                add_concern(
                    row,
                    "Missing information",
                    f"{column} is empty",
                    "The missing value may affect delivery analysis.",
                    "Original delivery log or rider record"
                )

    # 2. Check duplicate delivery IDs
    duplicate_ids = df[
        df.duplicated(
            subset=["delivery_id"], keep=False
        )
    ]

    for _, row in duplicate_ids.iterrows():
        add_concern(
            row,
            "Repeated delivery ID",
            f"Delivery ID {row['delivery_id']} appears more than once.",
            "The rows may represent duplicate records or multiple "
            "events belonging to one delivery.",
            "Order ID, parcel ID, and event history"
        )

    # 3. Check arrival before pickup
    if "pickup_datetime" in df.columns and "actual_arrival" in df.columns:

        for _, row in df.iterrows():

            pickup = row["pickup_datetime"]
            arrival = row["actual_arrival"]

            if pd.notna(pickup) and pd.notna(arrival):

                if arrival < pickup:

                    add_concern(
                        row,
                        "Arrival before pickup",
                        f"Pickup: {pickup}; Arrival: {arrival}",
                        "The arrival timestamp is earlier than pickup. "
                        "This may be a date rollover error or incorrect data.",
                        "Rider GPS history, delivery proof, and original timestamps"
                    )

    # 4. Check unusually long delivery durations
    if "pickup_datetime" in df.columns and "actual_arrival" in df.columns:

        for _, row in df.iterrows():

            pickup = row["pickup_datetime"]
            arrival = row["actual_arrival"]

            if pd.notna(pickup) and pd.notna(arrival):

                duration = (arrival - pickup).total_seconds() / 60

                if duration > 180:
                    add_concern(
                        row,
                        "Unusually long journey",
                        f"Recorded journey duration: {duration:.1f} minutes",
                        "A very long journey may affect average delivery time.",
                        "Rider tracking history and delivery confirmation"
                    )

    # 5. Find identical-looking records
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

        duplicate_rows = df[
            df.duplicated(
                subset=available_columns,
                keep=False
            )
        ]

        for _, row in duplicate_rows.iterrows():
            add_concern(
                row,
                "Possible duplicate event",
                "The route, method, pickup time, and arrival time "
                "match another record.",
                "These entries may describe the same event, "
                "but matching details alone do not prove duplication.",
                "Unique order ID, parcel ID, rider ID, and event log"
            )

    # 6. Check missing or negative journey duration
    if "actual_duration_minutes" in df.columns:

        for _, row in df.iterrows():

            duration = row["actual_duration_minutes"]

            if pd.notna(duration) and duration < 0:
                add_concern(
                    row,
                    "Negative journey duration",
                    f"Recorded duration: {duration} minutes",
                    "A negative duration is not valid for a completed journey.",
                    "Original pickup and delivery timestamps"
                )

    # Save concerns
    concerns_df = pd.DataFrame(concerns)

    if concerns_df.empty:
        concerns_df = pd.DataFrame(columns=[
            "delivery_id",
            "issue",
            "evidence",
            "why_it_matters",
            "evidence_needed",
            "record_type"
        ])

    concerns_df.to_csv(CONCERNS_FILE, index=False)

    # Prepare summary
    issue_counts = concerns_df["issue"].value_counts()

    report = [
        "ROUTE SENSE - TASK 3 AUDIT REPORT",
        "=================================",
        f"Total records inspected: {len(df)}",
        f"Total concerns identified: {len(concerns_df)}",
        "",
        "CONCERNS BY CATEGORY:"
    ]

    for issue, count in issue_counts.items():
        report.append(f"{issue}: {count}")

    report.extend([
        "",
        "IMPORTANT:",
        "A flagged record is not automatically an error.",
        "Verify the original evidence before correcting or removing it.",
        "The original dataset was not modified."
    ])

    SUMMARY_FILE.write_text(
        "\n".join(report),
        encoding="utf-8"
    )

    print("\n===== AUDIT RESULTS =====")
    print("Total concerns identified:", len(concerns_df))

    if len(concerns_df) > 0:
        print("\nConcern categories:")
        print(issue_counts.to_string())

        print("\nSample concerns:")
        print(
            concerns_df[
                ["delivery_id", "issue", "evidence"]
            ].head(10).to_string(index=False)
        )
    else:
        print("No concerns were identified by these checks.")

    print("\nFiles created:")
    print("- data/task3_concerns.csv")
    print("- data/task3_audit_summary.txt")

    print("\nSUCCESS: Task 3 audit completed.")
    print("Original dataset remains unchanged.")


if __name__ == "__main__":
    main()
