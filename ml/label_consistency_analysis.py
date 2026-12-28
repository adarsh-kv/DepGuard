from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    PROJECT_ROOT
    / "dataset"
    / "processed"
    / "depguard_ml_candidate_stage3.csv"
)

REPORT_FILE = (
    PROJECT_ROOT
    / "ml"
    / "label_consistency_report.txt"
)


def analyse_group(df, columns, description):
    grouped = (
        df.groupby(columns, dropna=False)
        .agg(
            records=("outcome_label", "size"),
            unique_labels=("outcome_label", "nunique"),
            success_records=(
                "outcome_label",
                lambda x: (x == 0).sum(),
            ),
            failure_records=(
                "outcome_label",
                lambda x: (x == 1).sum(),
            ),
        )
        .reset_index()
    )

    repeated = grouped[grouped["records"] > 1]
    conflicting = grouped[grouped["unique_labels"] > 1]

    return [
        f"\n{description}",
        f"Total groups: {len(grouped):,}",
        f"Repeated groups: {len(repeated):,}",
        f"Groups with conflicting labels: {len(conflicting):,}",
        f"Records in conflicting groups: "
        f"{conflicting['records'].sum():,}",
    ]


def main():
    print("Loading Stage 3 ML candidate dataset...")

    df = pd.read_csv(INPUT_FILE)

    required_columns = [
        "repository_url",
        "group_id",
        "artifact_id",
        "current_version_raw",
        "target_version_raw",
        "outcome_label",
    ]

    missing = [
        column
        for column in required_columns
        if column not in df.columns
    ]

    if missing:
        raise ValueError(
            f"Missing required columns: {missing}"
        )

    lines = [
        "DEPGUARD LABEL CONSISTENCY ANALYSIS",
        "=" * 60,
        f"Total records: {len(df):,}",
        "",
        "Outcome distribution:",
        f"Success (0): {(df['outcome_label'] == 0).sum():,}",
        f"Failure (1): {(df['outcome_label'] == 1).sum():,}",
    ]

    # Same repository, dependency and version transition.
    lines.extend(
        analyse_group(
            df,
            [
                "repository_url",
                "group_id",
                "artifact_id",
                "current_version_raw",
                "target_version_raw",
            ],
            "1. CONSISTENCY WITHIN THE SAME REPOSITORY",
        )
    )

    # Same dependency transition across all repositories.
    lines.extend(
        analyse_group(
            df,
            [
                "group_id",
                "artifact_id",
                "current_version_raw",
                "target_version_raw",
            ],
            "2. CONSISTENCY ACROSS ALL REPOSITORIES",
        )
    )

    report = "\n".join(lines)

    print("\n" + report)

    REPORT_FILE.write_text(
        report,
        encoding="utf-8",
    )

    print(f"\nReport saved: {REPORT_FILE}")


if __name__ == "__main__":
    main()