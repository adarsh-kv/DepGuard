from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    ROOT / "dataset" / "processed"
    / "depguard_ml_candidate_stage3.csv"
)

REPORT_FILE = (
    ROOT / "ml" / "conflict_examples_report.txt"
)


def main():
    print("Loading dataset...")

    df = pd.read_csv(INPUT_FILE)

    keys = [
        "repository_url",
        "group_id",
        "artifact_id",
        "current_version_raw",
        "target_version_raw",
    ]

    grouped = df.groupby(keys, dropna=False)

    conflict_keys = (
        grouped["outcome_label"]
        .nunique()
        .loc[lambda x: x > 1]
        .reset_index()[keys]
    )

    conflicts = df.merge(
        conflict_keys,
        on=keys,
        how="inner",
    )

    summary = (
        conflicts.groupby(keys, dropna=False)
        .agg(
            records=("outcome_label", "size"),
            project_count=(
                "mvn_project_detail_notransitive_id",
                "nunique",
            ),
            successes=(
                "outcome_label",
                lambda x: (x == 0).sum(),
            ),
            failures=(
                "outcome_label",
                lambda x: (x == 1).sum(),
            ),
        )
        .reset_index()
        .sort_values(
            ["project_count", "records"],
            ascending=False,
        )
        .head(5)
    )

    lines = [
        "TOP 5 WITHIN-REPOSITORY LABEL CONFLICTS",
        "=" * 70,
    ]

    for index, item in summary.iterrows():
        mask = pd.Series(True, index=conflicts.index)

        for column in keys:
            value = item[column]

            if pd.isna(value):
                mask &= conflicts[column].isna()
            else:
                mask &= conflicts[column].eq(value)

        records = conflicts[mask]

        lines.extend([
            "",
            f"CONFLICT {len(lines)}",
            "-" * 70,
            f"Repository: {item['repository_url']}",
            f"Dependency: {item['group_id']}:{item['artifact_id']}",
            f"Version transition: "
            f"{item['current_version_raw']} -> "
            f"{item['target_version_raw']}",
            f"Records: {item['records']}",
            f"Project-detail IDs: {item['project_count']}",
            f"Success records: {item['successes']}",
            f"Failure records: {item['failures']}",
            "",
            "PROJECT-DETAIL BREAKDOWN:",
        ])

        detail = (
            records.groupby(
                "mvn_project_detail_notransitive_id"
            )
            .agg(
                records=("outcome_label", "size"),
                successes=(
                    "outcome_label",
                    lambda x: (x == 0).sum(),
                ),
                failures=(
                    "outcome_label",
                    lambda x: (x == 1).sum(),
                ),
                java_versions=(
                    "java_version_feature",
                    lambda x: ", ".join(
                        sorted(x.dropna().astype(str).unique())
                    ),
                ),
                scopes=(
                    "scope_feature",
                    lambda x: ", ".join(
                        sorted(x.dropna().astype(str).unique())
                    ),
                ),
            )
            .reset_index()
        )

        lines.append(detail.to_string(index=False))

    report = "\n".join(lines)

    REPORT_FILE.write_text(
        report,
        encoding="utf-8",
    )

    print("\n" + report)
    print(f"\nReport saved: {REPORT_FILE}")


if __name__ == "__main__":
    main()