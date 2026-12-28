
from pathlib import Path

import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold


PROJECT_ROOT = Path(__file__).resolve().parents[1]

INPUT_FILE = (
    PROJECT_ROOT
    / "dataset"
    / "processed"
    / "depguard_ml_candidate_stage3.csv"
)


def main():

    print("Loading ML candidate dataset...")

    df = pd.read_csv(INPUT_FILE)

    X = df.drop(columns=[
        "outcome_label",
        "repository_url",
        "current_dep_notransitive_id",
        "mvn_project_detail_notransitive_id",
    ])

    y = df["outcome_label"]
    groups = df["repository_url"]

    splitter = StratifiedGroupKFold(
        n_splits=5,
        shuffle=True,
        random_state=42,
    )

    print("\nRepository-grouped five-fold validation")
    print("=" * 55)

    for fold, (train_index, test_index) in enumerate(
        splitter.split(X, y, groups),
        start=1,
    ):

        train_groups = set(groups.iloc[train_index])
        test_groups = set(groups.iloc[test_index])

        overlap = train_groups.intersection(test_groups)

        train_labels = y.iloc[train_index]
        test_labels = y.iloc[test_index]

        print(f"\nFold {fold}")
        print("-" * 35)

        print("Training records:", len(train_index))
        print("Testing records:", len(test_index))

        print("Training repositories:", len(train_groups))
        print("Testing repositories:", len(test_groups))

        print(
            "Training success/failure:",
            train_labels.value_counts().sort_index().to_dict(),
        )

        print(
            "Testing success/failure:",
            test_labels.value_counts().sort_index().to_dict(),
        )

        print("Repository overlap:", len(overlap))

        if overlap:
            raise ValueError(
                f"Repository leakage detected in fold {fold}."
            )

        if train_labels.nunique() < 2 or test_labels.nunique() < 2:
            raise ValueError(
                f"Only one target class found in fold {fold}."
            )

    print("\nAll five folds passed repository separation checks.")


if __name__ == "__main__":
    main()
