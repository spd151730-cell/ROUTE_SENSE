import os
import pandas as pd

DATA_PATH = os.path.join("data", "route_sense_deliveries.csv")

def main():
    if not os.path.isfile(DATA_PATH):
        raise FileNotFoundError(
            f"Dataset not found at {DATA_PATH}. "
            "Make sure route_sense_deliveries.csv is inside the data folder."
        )

    df = pd.read_csv(DATA_PATH)

    required_columns = [
        "delivery_id", "area", "delivery_method", "pickup_datetime",
        "first_estimate_minutes", "expected_arrival", "delivery_status",
        "actual_duration_minutes", "record_type", "estimate_basis"
    ]
    missing_columns = [col for col in required_columns if col not in df.columns]

    print("\n===== ROUTE SENSE DATASET =====")
    print("Total deliveries:", len(df))

    print("\nDelivery status:")
    print(df["delivery_status"].value_counts(dropna=False))

    print("\nDelivery areas:")
    print(df["area"].value_counts(dropna=False))

    print("\nDelivery methods:")
    print(df["delivery_method"].value_counts(dropna=False))

    print("\n===== VALIDATION =====")
    print("Duplicate IDs:", df["delivery_id"].duplicated().sum())
    print("Missing delivery IDs:", df["delivery_id"].isna().sum())
    print("Missing first estimates:", df["first_estimate_minutes"].isna().sum())
    print("Missing actual durations:", df["actual_duration_minutes"].isna().sum())
    print("All records labelled synthetic:",
          bool(df["record_type"].eq("Synthetic").all()))

    if missing_columns:
        print("\nMissing required columns:", missing_columns)
        raise ValueError("Dataset schema validation failed.")

    if df["delivery_id"].duplicated().any():
        raise ValueError("Duplicate delivery IDs found.")

    if df["first_estimate_minutes"].isna().any():
        raise ValueError("Some first ETA estimates are missing.")

    print("\nDataset preview:")
    print(df.head(5).to_string(index=False))

    print("\nSUCCESS: Dataset loaded and basic checks passed.")

if __name__ == "__main__":
    main()
