
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]

INPUT_FILE = (
    PROJECT_ROOT
    / "dataset"
    / "processed"
    / "depguard_features_stage2.csv"
)

OUTPUT_FILE = (
    PROJECT_ROOT
    / "dataset"
    / "processed"
    / "depguard_ml_candidate_stage3.csv"
)

REPORT_FILE = (
    PROJECT_ROOT
    / "dataset"
    / "processed"
    / "ml_candidate_report.txt"
)


def main():

    print("Loading Stage 2 dataset...")

    df = pd.read_csv(INPUT_FILE)

    # Candidate model features
    feature_columns = [
        "group_id",
        "artifact_id",
        "current_version_raw",
        "target_version_raw",
        "scope_feature",
        "has_module_metadata",
        "is_optional",
        "is_auto",
        "java_version_feature",
        "has_classifier",
        "is_target_newer",
        "is_target_older",
        "is_same_version",
        "version_comparison_missing",
    ]

    # Metadata retained for grouping and traceability
    metadata_columns = [
        "current_dep_notransitive_id",
        "mvn_project_detail_notransitive_id",
        "repository_url",
    ]

    required_columns = (
        feature_columns
        + metadata_columns
        + ["outcome_label"]
    )

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    # Remove records where target version is unavailable
    missing_target_mask = (
        df["target_version_raw"].isna()
        | df["target_version_raw"].astype(str).str.strip().eq("")
    )

    excluded_records = int(missing_target_mask.sum())

    candidate = df.loc[
        ~missing_target_mask,
        required_columns
    ].copy()

    # Check target labels
    if not candidate["outcome_label"].isin([0, 1]).all():
        raise ValueError("Unexpected target label detected.")

    # Verify identifiers
    if candidate["current_dep_notransitive_id"].duplicated().any():
        raise ValueError("Duplicate dependency IDs detected.")

    # Save candidate dataset
    candidate.to_csv(OUTPUT_FILE, index=False)

    # Generate report
    report = [
        "DEPGUARD ML CANDIDATE DATASET - STAGE 3",
        "=" * 45,
        f"Original records: {len(df)}",
        f"Excluded missing target versions: {excluded_records}",
        f"Candidate records: {len(candidate)}",
        f"Candidate columns: {len(candidate.columns)}",
        "",
        "Target distribution:",
        candidate["outcome_label"].value_counts().sort_index().to_string(),
        "",
        "Model feature candidates:",
        *feature_columns,
        "",
        "Metadata columns:",
        *metadata_columns,
        "",
        "Missing values:",
        candidate.isna().sum().to_string(),
        "",
        f"Output: {OUTPUT_FILE}",
    ]

    REPORT_FILE.write_text(
        "\n".join(report),
        encoding="utf-8"
    )

    print("\nML candidate preparation completed.")
    print(f"Original records: {len(df)}")
    print(f"Excluded records: {excluded_records}")
    print(f"Candidate records: {len(candidate)}")
    print(f"Candidate columns: {len(candidate.columns)}")
    print("\nTarget distribution:")
    print(candidate["outcome_label"].value_counts().to_string())
    print(f"\nSaved to: {OUTPUT_FILE}")
    print(f"Report: {REPORT_FILE}")


if __name__ == "__main__":
    main()
