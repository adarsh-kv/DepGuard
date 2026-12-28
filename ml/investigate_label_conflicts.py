from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    ROOT / "dataset" / "processed"
    / "depguard_ml_candidate_stage3.csv"
)

REPORT_FILE = (
    ROOT / "ml" / "label_conflict_investigation.txt"
)

SAMPLE_FILE = (
    ROOT / "dataset" / "processed"
    / "within_repository_conflict_samples.csv"
)


def main():
    print("Loading dataset...")

    df = pd.read_csv(INPUT_FILE)

    group_columns = [
        "repository_url",
        "group_id",
        "artifact_id",
        "current_version_raw",
        "target_version_raw",
    ]

    # Identify combinations having both success and failure labels.
    grouped = df.groupby(
        group_columns,
        dropna=False,
    )

    conflict_keys = (
        grouped["outcome_label"]
        .nunique()
        .loc[lambda values: values > 1]
        .reset_index()[group_columns]
    )

    conflicts = df.merge(
        conflict_keys,
        on=group_columns,
        how="inner",
    )

    # Count project-detail IDs for each conflicting combination.
    project_counts = (
        conflicts.groupby(
            group_columns,
            dropna=False,
        )["mvn_project_detail_notransitive_id"]
        .nunique()
        .reset_index(name="project_detail_count")
    )

    # Check whether a single project-detail ID has conflicting labels.
    project_group_columns = [
        "repository_url",
        "mvn_project_detail_notransitive_id",
        "group_id",
        "artifact_id",
        "current_version_raw",
        "target_version_raw",
    ]

    internal_conflicts = (
        df.groupby(
            project_group_columns,
            dropna=False,
        )["outcome_label"]
        .nunique()
    )

    internal_conflict_count = int(
        (internal_conflicts > 1).sum()
    )

    lines = [
        "DEPGUARD WITHIN-REPOSITORY CONFLICT INVESTIGATION",
        "=" * 65,
        f"Conflicting combinations: {len(conflict_keys):,}",
        f"Records in conflicting combinations: {len(conflicts):,}",
        "",
        "PROJECT-DETAIL ANALYSIS",
        "-" * 65,
        f"Combinations spanning multiple project-detail IDs: "
        f"{(project_counts['project_detail_count'] > 1).sum():,}",
        f"Combinations within one project-detail ID: "
        f"{(project_counts['project_detail_count'] == 1).sum():,}",
        f"Conflicting groups within a single project-detail ID: "
        f"{internal_conflict_count:,}",
        "",
        "PROJECT-DETAIL COUNT DISTRIBUTION",
        "-" * 65,
    ]

    distribution = (
        project_counts["project_detail_count"]
        .value_counts()
        .sort_index()
    )

    for count, frequency in distribution.items():
        lines.append(
            f"{count} project-detail IDs: {frequency:,} groups"
        )

    # Save a sample of conflicting records for manual inspection.
    sample = (
        conflicts.merge(
            project_counts,
            on=group_columns,
            how="left",
        )
        .sort_values(group_columns)
    )

    display_columns = [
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
        "project_detail_count",
    ]

    display_columns = [
        column
        for column in display_columns
        if column in sample.columns
    ]

    sample[display_columns].head(100).to_csv(
        SAMPLE_FILE,
        index=False,
    )

    report = "\n".join(lines)

    print("\n" + report)
    print(f"\nReport saved: {REPORT_FILE}")
    print(f"Sample records saved: {SAMPLE_FILE}")

    REPORT_FILE.write_text(
        report,
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()