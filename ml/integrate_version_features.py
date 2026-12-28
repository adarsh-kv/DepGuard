
from pathlib import Path

import pandas as pd


# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Input files
FEATURES_FILE = (
    PROJECT_ROOT
    / "dataset"
    / "processed"
    / "depguard_features_stage1.csv"
)

VERSION_RESULTS_FILE = (
    PROJECT_ROOT
    / "dataset"
    / "processed"
    / "version_comparison_sample.csv"
)

# Output file
OUTPUT_FILE = (
    PROJECT_ROOT
    / "dataset"
    / "processed"
    / "depguard_features_stage2.csv"
)


def main():

    print("Loading Stage 1 feature dataset...")

    features = pd.read_csv(FEATURES_FILE)

    print("Loading Maven version comparison results...")

    versions = pd.read_csv(
        VERSION_RESULTS_FILE,
        dtype={"id": str}
    )

    # Rename ID so both datasets use the same column name
    versions = versions.rename(
        columns={"id": "current_dep_notransitive_id"}
    )

    # Ensure matching ID data types
    features["current_dep_notransitive_id"] = (
        features["current_dep_notransitive_id"].astype(str)
    )

    # Check for duplicate IDs
    if versions["current_dep_notransitive_id"].duplicated().any():
        raise ValueError("Duplicate IDs found in version results.")

    if features["current_dep_notransitive_id"].duplicated().any():
        raise ValueError("Duplicate IDs found in feature dataset.")

    # Keep only the required comparison information
    versions = versions[
        ["current_dep_notransitive_id", "comparison"]
    ]

    print("Merging version comparison results...")

    merged = features.merge(
        versions,
        on="current_dep_notransitive_id",
        how="left",
        validate="one_to_one"
    )

    # Verify every feature record received a comparison result
    missing_comparisons = merged["comparison"].isna().sum()

    if missing_comparisons > 0:
        raise ValueError(
            f"{missing_comparisons} records did not receive "
            "a version comparison result."
        )

    # Create numerical indicator features
    merged["is_target_newer"] = (
        merged["comparison"] == "TARGET_IS_NEWER"
    ).astype(int)

    merged["is_target_older"] = (
        merged["comparison"] == "TARGET_IS_OLDER"
    ).astype(int)

    merged["is_same_version"] = (
        merged["comparison"] == "SAME_VERSION"
    ).astype(int)

    merged["version_comparison_missing"] = (
        merged["comparison"] == "MISSING_VERSION"
    ).astype(int)

    # Save the Stage 2 dataset
    merged.to_csv(OUTPUT_FILE, index=False)

    print("\nVersion feature integration completed.")

    print(f"Stage 1 records: {len(features)}")
    print(f"Stage 2 records: {len(merged)}")
    print(f"Missing comparisons: {missing_comparisons}")

    print("\nComparison categories:")
    print(merged["comparison"].value_counts().to_string())

    print("\nOutput saved to:")
    print(OUTPUT_FILE)


if __name__ == "__main__":
    main()
