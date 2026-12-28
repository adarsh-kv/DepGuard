
from pathlib import Path

import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    average_precision_score,
    confusion_matrix,
)
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder


ROOT = Path(__file__).resolve().parents[1]

DATA_FILE = ROOT / "dataset/processed/depguard_ml_candidate_stage3.csv"
REPORT_FILE = ROOT / "ml/unseen_dependency_experiment_report.txt"

RANDOM_STATE = 42
N_SPLITS = 5
THRESHOLD = 0.50

CURRENT_VERSION = "current_version_raw"
TARGET_VERSION = "target_version_raw"

IDENTITY = ["group_id", "artifact_id"]

CATEGORICAL = ["scope_feature", "java_version_feature"]

BOOLEAN = [
    "has_module_metadata",
    "is_optional",
    "is_auto",
    "has_classifier",
]

TARGET = "outcome_label"


def make_preprocessor(include_identity):

    transformers = [
        (
            "current_version",
            TfidfVectorizer(
                analyzer="char_wb",
                ngram_range=(2, 5),
                min_df=2,
                sublinear_tf=True,
            ),
            CURRENT_VERSION,
        ),
        (
            "target_version",
            TfidfVectorizer(
                analyzer="char_wb",
                ngram_range=(2, 5),
                min_df=2,
                sublinear_tf=True,
            ),
            TARGET_VERSION,
        ),
        (
            "categorical",
            OneHotEncoder(handle_unknown="ignore"),
            CATEGORICAL,
        ),
        ("boolean", "passthrough", BOOLEAN),
    ]

    if include_identity:
        transformers.append(
            (
                "identity",
                OneHotEncoder(handle_unknown="ignore"),
                IDENTITY,
            )
        )

    return ColumnTransformer(
        transformers=transformers,
        remainder="drop",
    )


def make_model(include_identity):

    return Pipeline(
        steps=[
            (
                "preprocessor",
                make_preprocessor(include_identity),
            ),
            (
                "classifier",
                LogisticRegression(
                    class_weight="balanced",
                    max_iter=2000,
                    solver="liblinear",
                    random_state=RANDOM_STATE,
                ),
            ),
        ]
    )


def main():

    print("Loading dataset...")

    df = pd.read_csv(DATA_FILE)

    required = [
        CURRENT_VERSION,
        TARGET_VERSION,
        *IDENTITY,
        *CATEGORICAL,
        *BOOLEAN,
        TARGET,
    ]

    if df[required].isnull().any().any():
        raise ValueError("Missing values found in required columns.")

    y = df[TARGET].astype(int)

    # Combine group ID and artifact ID to identify a dependency.
    dependency_groups = (
        df["group_id"].astype(str)
        + ":"
        + df["artifact_id"].astype(str)
    )

    # Repository is retained for reporting, not as a feature.
    print(f"Records: {len(df)}")
    print(f"Unique dependencies: {dependency_groups.nunique()}")
    print(f"Success records: {(y == 0).sum()}")
    print(f"Failure records: {(y == 1).sum()}")

    splitter = StratifiedGroupKFold(
        n_splits=N_SPLITS,
        shuffle=True,
        random_state=RANDOM_STATE,
    )

    splits = list(
        splitter.split(df, y, dependency_groups)
    )

    configurations = [
        ("Without Identity", False),
        ("Full + Identity", True),
    ]

    results = {}

    for name, include_identity in configurations:

        print(f"\nEvaluating: {name}")

        predictions = [None] * len(df)
        probabilities = [None] * len(df)
        fold_numbers = [None] * len(df)

        for fold, (train_idx, test_idx) in enumerate(
            splits, start=1
        ):

            train_groups = set(
                dependency_groups.iloc[train_idx]
            )
            test_groups = set(
                dependency_groups.iloc[test_idx]
            )

            overlap = train_groups.intersection(test_groups)

            if overlap:
                raise ValueError(
                    f"Dependency leakage in fold {fold}"
                )

            features = [
                CURRENT_VERSION,
                TARGET_VERSION,
                *CATEGORICAL,
                *BOOLEAN,
            ]

            if include_identity:
                features += IDENTITY

            X_train = df.iloc[train_idx][features]
            X_test = df.iloc[test_idx][features]

            model = make_model(include_identity)

            model.fit(X_train, y.iloc[train_idx])

            fold_predictions = model.predict(X_test)
            fold_probabilities = model.predict_proba(X_test)[:, 1]

            for position, prediction, probability in zip(
                test_idx,
                fold_predictions,
                fold_probabilities,
            ):
                predictions[position] = int(prediction)
                probabilities[position] = float(probability)
                fold_numbers[position] = fold

            print(f"  Fold {fold}/{N_SPLITS} completed.")

        predicted = pd.Series(predictions, dtype=int).to_numpy()
        probability = pd.Series(probabilities, dtype=float).to_numpy()
        actual = y.to_numpy()

        tn, fp, fn, tp = confusion_matrix(
            actual,
            predicted,
            labels=[0, 1],
        ).ravel()

        prediction_file = (
            ROOT
            / "dataset"
            / "processed"
            / f"unseen_dependency_predictions_{name.lower().replace(' ', '_').replace('+', 'plus')}.csv"
        )

        prediction_df = pd.DataFrame({
            "current_dep_notransitive_id": df[
                "current_dep_notransitive_id"
            ].to_numpy(),

            "mvn_project_detail_notransitive_id": df[
                "mvn_project_detail_notransitive_id"
            ].to_numpy(),

            "actual": actual,
            "predicted": predicted,
            "failure_probability": probability,
            "dependency": dependency_groups.to_numpy(),
            "fold": fold_numbers,
        })

        prediction_df.to_csv(
            prediction_file,
            index=False,
        )

        print(f"Predictions saved: {prediction_file}")

        results[name] = {
            "Accuracy": accuracy_score(actual, predicted),
            "Failure Precision": precision_score(
                actual, predicted, zero_division=0
            ),
            "Failure Recall": recall_score(
                actual, predicted, zero_division=0
            ),
            "Failure F1": f1_score(
                actual, predicted, zero_division=0
            ),
            "Average Precision": average_precision_score(
                actual, probability
            ),
            "True Negatives": int(tn),
            "False Positives": int(fp),
            "False Negatives": int(fn),
            "True Positives": int(tp),
        }

    comparison = pd.DataFrame(results).T

    print("\nUNSEEN DEPENDENCY RESULTS")
    print("=" * 80)

    print(
        comparison[
            [
                "Accuracy",
                "Failure Precision",
                "Failure Recall",
                "Failure F1",
                "Average Precision",
            ]
        ].to_string(
            float_format=lambda value: f"{value:.4f}"
        )
    )

    report = [
        "DEPGUARD - UNSEEN DEPENDENCY EXPERIMENT",
        "=" * 60,
        f"Records: {len(df)}",
        f"Unique dependencies: {dependency_groups.nunique()}",
        f"Folds: {N_SPLITS}",
        "Split method: StratifiedGroupKFold by dependency identity",
        f"Threshold: {THRESHOLD}",
        "",
        comparison.to_string(),
    ]

    REPORT_FILE.write_text(
        "\n".join(report),
        encoding="utf-8",
    )

    print(f"\nReport saved: {REPORT_FILE}")
    print("Experiment completed.")


if __name__ == "__main__":
    main()
