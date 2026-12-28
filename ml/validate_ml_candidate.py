
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]

INPUT_FILE = (
    PROJECT_ROOT
    / "dataset"
    / "processed"
    / "depguard_ml_candidate_stage3.csv"
)


def main():

    print("Loading Stage 3 ML candidate dataset...")

    df = pd.read_csv(INPUT_FILE)

    print("\n1. Dataset information")
    print("Shape:", df.shape)

    print("\n2. Missing values")
    missing = df.isna().sum()
    print(missing[missing > 0].to_string()
          if missing.any() else "No missing values.")

    print("\n3. Duplicate dependency IDs")
    print(
        df["current_dep_notransitive_id"].duplicated().sum()
    )

    print("\n4. Repository statistics")

    repository_count = df["repository_url"].nunique()

    print("Unique repositories:", repository_count)

    repository_groups = df.groupby("repository_url")[
        "outcome_label"
    ].agg(
        records="count",
        successful_updates=lambda x: (x == 0).sum(),
        failed_updates=lambda x: (x == 1).sum(),
    )

    print(
        "Repositories with success and failure examples:",
        (
            (repository_groups["successful_updates"] > 0)
            & (repository_groups["failed_updates"] > 0)
        ).sum()
    )

    print(
        "Repositories with only success examples:",
        (repository_groups["failed_updates"] == 0).sum()
    )

    print(
        "Repositories with only failure examples:",
        (repository_groups["successful_updates"] == 0).sum()
    )

    print("\n5. Target distribution")

    print(
        df["outcome_label"].value_counts().sort_index()
    )

    print("\n6. Records per repository")

    print(repository_groups["records"].describe().to_string())

    print("\nValidation inspection completed.")


if __name__ == "__main__":
    main()
