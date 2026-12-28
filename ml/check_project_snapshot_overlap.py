from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]

DATASET_PATH = (
    ROOT
    / "dataset"
    / "processed"
    / "depguard_ml_candidate_stage3.csv"
)

PREDICTIONS_PATH = (
    ROOT
    / "dataset"
    / "processed"
    / "unseen_dependency_predictions_full_plus_identity.csv"
)


def main():
    print("Loading dataset and unseen-dependency predictions...")

    dataset = pd.read_csv(DATASET_PATH)
    predictions = pd.read_csv(PREDICTIONS_PATH)

    required_dataset_columns = {
        "current_dep_notransitive_id",
        "mvn_project_detail_notransitive_id",
    }

    required_prediction_columns = {
        "current_dep_notransitive_id",
        "fold",
    }

    if not required_dataset_columns.issubset(dataset.columns):
        raise ValueError("Required dataset columns are missing.")

    if not required_prediction_columns.issubset(predictions.columns):
        raise ValueError("Required prediction columns are missing.")

    merged = predictions[
        ["current_dep_notransitive_id", "fold"]
    ].merge(
        dataset[
            [
                "current_dep_notransitive_id",
                "mvn_project_detail_notransitive_id",
            ]
        ],
        on="current_dep_notransitive_id",
        how="left",
        validate="one_to_one",
    )

    if merged["mvn_project_detail_notransitive_id"].isna().any():
        raise ValueError("Some predictions could not be matched.")

    snapshot_folds = (
        merged.groupby("mvn_project_detail_notransitive_id")["fold"]
        .nunique()
    )

    overlapping_snapshots = snapshot_folds[snapshot_folds > 1]

    print("\nPROJECT-SNAPSHOT FOLD OVERLAP")
    print("=" * 65)

    print(f"Total project snapshots: {len(snapshot_folds)}")
    print(f"Snapshots appearing in multiple folds: {len(overlapping_snapshots)}")
    print(
        "Snapshots appearing in only one fold: "
        f"{(snapshot_folds == 1).sum()}"
    )

    if len(overlapping_snapshots) > 0:
        print("\nExamples of overlapping snapshots:")
        print(overlapping_snapshots.head(20).to_string())

        print(
            "\nWARNING: Updates from the same project snapshot "
            "appear in multiple folds."
        )
    else:
        print(
            "\nPASS: No project snapshot appears in multiple folds."
        )

    print("\nAnalysis completed.")


if __name__ == "__main__":
    main()