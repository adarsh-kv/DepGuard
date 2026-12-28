from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    ROOT / "dataset" / "processed"
    / "depguard_ml_candidate_stage3.csv"
)

REPORT_FILE = (
    ROOT / "ml" / "conflict_failure_pattern_report.txt"
)


def main():
    print("Loading Stage 3 dataset...")

    df = pd.read_csv(INPUT_FILE)

    group_columns = [
        "repository_url",
        "group_id",
        "artifact_id",
        "current_version_raw",
        "target_version_raw",
    ]

    # Find dependency transitions with conflicting outcomes.
    label_counts = (
        df.groupby(group_columns)["outcome_label"]
        .nunique()
    )

    conflict_keys = (
        label_counts[label_counts > 1]
        .reset_index()[group_columns]
    )

    conflicts = df.merge(
        conflict_keys,
        on=group_columns,
        how="inner",
    )

    failures = conflicts[
        conflicts["outcome_label"] == 1
    ].copy()

    # Count failed records per project-detail ID.
    project_failure_counts = (
        failures.groupby(
            "mvn_project_detail_notransitive_id"
        )
        .agg(
            failure_records=("outcome_label", "size"),
            affected_dependencies=("artifact_id", "nunique"),
            repository_count=("repository_url", "nunique"),
        )
        .sort_values(
            ["failure_records", "affected_dependencies"],
            ascending=False,
        )
        .reset_index()
    )

    lines = [
        "DEPGUARD CONFLICT FAILURE PATTERN ANALYSIS",
        "=" * 65,
        f"Conflicting dependency transitions: {len(conflict_keys):,}",
        f"Records in conflicts: {len(conflicts):,}",
        f"Failed records in conflicts: {len(failures):,}",
        f"Successful records in conflicts: "
        f"{(conflicts['outcome_label'] == 0).sum():,}",
        "",
        "FAILED RECORDS BY PROJECT-DETAIL ID",
        "-" * 65,
        project_failure_counts.head(20).to_string(index=False),
        "",
        "FAILED RECORD DETAILS",
        "-" * 65,
    ]

    detail_columns = [
        "repository_url",
        "mvn_project_detail_notransitive_id",
        "current_dep_notransitive_id",
        "group_id",
        "artifact_id",
        "current_version_raw",
        "target_version_raw",
        "java_version_feature",
        "scope_feature",
        "outcome_label",
    ]

    detail_columns = [
        column for column in detail_columns
        if column in failures.columns
    ]

    lines.append(
        failures[detail_columns]
        .sort_values(
            [
                "mvn_project_detail_notransitive_id",
                "repository_url",
            ]
        )
        .head(50)
        .to_string(index=False)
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