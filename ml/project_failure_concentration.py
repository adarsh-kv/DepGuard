from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    ROOT / "dataset" / "processed"
    / "depguard_ml_candidate_stage3.csv"
)

REPORT_FILE = (
    ROOT / "ml" / "project_failure_concentration_report.txt"
)


def main():
    print("Loading dataset...")

    df = pd.read_csv(INPUT_FILE)

    conflict_columns = [
        "repository_url",
        "group_id",
        "artifact_id",
        "current_version_raw",
        "target_version_raw",
    ]

    conflict_groups = (
        df.groupby(conflict_columns)["outcome_label"]
        .nunique()
    )

    conflict_keys = (
        conflict_groups[conflict_groups > 1]
        .reset_index()[conflict_columns]
    )

    conflicts = df.merge(
        conflict_keys,
        on=conflict_columns,
        how="inner",
    )

    failures = conflicts[
        conflicts["outcome_label"] == 1
    ].copy()

    # Identify project-detail IDs with the most failed records.
    top_projects = (
        failures.groupby(
            "mvn_project_detail_notransitive_id"
        )
        .agg(
            failed_updates=("outcome_label", "size"),
            affected_dependencies=("artifact_id", "nunique"),
            repository=("repository_url", "first"),
        )
        .sort_values(
            "failed_updates",
            ascending=False,
        )
        .head(20)
        .reset_index()
    )

    # Examine all records from those project-detail IDs,
    # not only records belonging to conflicting groups.
    selected_ids = top_projects[
        "mvn_project_detail_notransitive_id"
    ]

    project_records = df[
        df["mvn_project_detail_notransitive_id"].isin(
            selected_ids
        )
    ].copy()

    summary = (
        project_records.groupby(
            "mvn_project_detail_notransitive_id"
        )
        .agg(
            total_updates=("outcome_label", "size"),
            successes=(
                "outcome_label",
                lambda x: (x == 0).sum(),
            ),
            failures=(
                "outcome_label",
                lambda x: (x == 1).sum(),
            ),
            repository=("repository_url", "first"),
            dependencies=("artifact_id", "nunique"),
        )
        .reset_index()
    )

    lines = [
        "DEPGUARD PROJECT FAILURE CONCENTRATION",
        "=" * 70,
        "TOP PROJECT-DETAIL IDs IN CONFLICTING FAILURES",
        "-" * 70,
        top_projects.to_string(index=False),
        "",
        "ALL UPDATE OUTCOMES FOR THESE PROJECT-DETAIL IDs",
        "-" * 70,
        summary.to_string(index=False),
        "",
        "FAILURE DISTRIBUTION",
        "-" * 70,
        f"Total records in selected projects: {len(project_records):,}",
        f"Total failures: "
        f"{(project_records['outcome_label'] == 1).sum():,}",
        f"Total successes: "
        f"{(project_records['outcome_label'] == 0).sum():,}",
    ]

    report = "\n".join(lines)

    print("\n" + report)

    REPORT_FILE.write_text(
        report,
        encoding="utf-8",
    )

    print(f"\nReport saved: {REPORT_FILE}")


if __name__ == "__main__":
    main()