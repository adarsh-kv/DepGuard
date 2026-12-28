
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


# --------------------------------------------------
# 1. Configuration
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATASET_FILE = (
    PROJECT_ROOT
    / "dataset"
    / "processed"
    / "depguard_ml_candidate_stage3.csv"
)

REPORT_FILE = (
    PROJECT_ROOT
    / "ml"
    / "identity_experiment_report.txt"
)

RANDOM_STATE = 42
N_SPLITS = 5
THRESHOLD = 0.50

CURRENT_VERSION = "current_version_raw"
TARGET_VERSION = "target_version_raw"

IDENTITY_FEATURES = [
    "group_id",
    "artifact_id",
]

CATEGORICAL_FEATURES = [
    "scope_feature",
    "java_version_feature",
]

BOOLEAN_FEATURES = [
    "has_module_metadata",
    "is_optional",
    "is_auto",
    "has_classifier",
]

TARGET_COLUMN = "outcome_label"
GROUP_COLUMN = "repository_url"


# --------------------------------------------------
# 2. Preprocessing
# --------------------------------------------------

def build_full_preprocessor():

    return ColumnTransformer(
        transformers=[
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
                "identity",
                OneHotEncoder(handle_unknown="ignore"),
                IDENTITY_FEATURES,
            ),
            (
                "categorical",
                OneHotEncoder(handle_unknown="ignore"),
                CATEGORICAL_FEATURES,
            ),
            (
                "boolean",
                "passthrough",
                BOOLEAN_FEATURES,
            ),
        ],
        remainder="drop",
    )


def build_identity_preprocessor():

    return ColumnTransformer(
        transformers=[
            (
                "identity",
                OneHotEncoder(handle_unknown="ignore"),
                IDENTITY_FEATURES,
            ),
        ],
        remainder="drop",
    )


def build_version_metadata_preprocessor():

    return ColumnTransformer(
        transformers=[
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
                CATEGORICAL_FEATURES,
            ),
            (
                "boolean",
                "passthrough",
                BOOLEAN_FEATURES,
            ),
        ],
        remainder="drop",
    )


# --------------------------------------------------
# 3. Classification model
# --------------------------------------------------

def build_model(preprocessor):

    return Pipeline(
        steps=[
            ("preprocessor", preprocessor),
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


# --------------------------------------------------
# 4. Evaluation
# --------------------------------------------------

def evaluate_model(
    model_name,
    X,
    y,
    groups,
    fold_splits,
    preprocessor,
):

    print(f"\nEvaluating: {model_name}")

    predictions_ordered = [None] * len(X)
    probabilities_ordered = [None] * len(X)

    for fold_number, (train_indices, test_indices) in enumerate(
        fold_splits,
        start=1,
    ):

        train_groups = set(groups.iloc[train_indices])
        test_groups = set(groups.iloc[test_indices])

        if train_groups.intersection(test_groups):
            raise ValueError(
                f"Repository leakage in fold {fold_number}"
            )

        X_train = X.iloc[train_indices]
        X_test = X.iloc[test_indices]

        y_train = y.iloc[train_indices]

        model = build_model(preprocessor)

        model.fit(X_train, y_train)

        predictions = model.predict(X_test)

        probabilities = model.predict_proba(X_test)[:, 1]

        for position, prediction, probability in zip(
            test_indices,
            predictions,
            probabilities,
        ):
            predictions_ordered[position] = int(prediction)
            probabilities_ordered[position] = float(probability)

        print(f"  Fold {fold_number}/{N_SPLITS} completed.")

    actual = y.to_numpy()

    predicted = pd.Series(
        predictions_ordered,
        dtype=int,
    ).to_numpy()

    probabilities = pd.Series(
        probabilities_ordered,
        dtype=float,
    ).to_numpy()

    tn, fp, fn, tp = confusion_matrix(
        actual,
        predicted,
        labels=[0, 1],
    ).ravel()

    return {
        "Accuracy": accuracy_score(actual, predicted),
        "Failure Precision": precision_score(
            actual,
            predicted,
            zero_division=0,
        ),
        "Failure Recall": recall_score(
            actual,
            predicted,
            zero_division=0,
        ),
        "Failure F1": f1_score(
            actual,
            predicted,
            zero_division=0,
        ),
        "Average Precision": average_precision_score(
            actual,
            probabilities,
        ),
        "True Negatives": int(tn),
        "False Positives": int(fp),
        "False Negatives": int(fn),
        "True Positives": int(tp),
    }


# --------------------------------------------------
# 5. Main experiment
# --------------------------------------------------

def main():

    print("Loading ML candidate dataset...")

    if not DATASET_FILE.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATASET_FILE}"
        )

    df = pd.read_csv(DATASET_FILE)

    required_columns = [
        *IDENTITY_FEATURES,
        CURRENT_VERSION,
        TARGET_VERSION,
        *CATEGORICAL_FEATURES,
        *BOOLEAN_FEATURES,
        TARGET_COLUMN,
        GROUP_COLUMN,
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

    if df[required_columns].isnull().any().any():
        raise ValueError(
            "Missing values found in required columns."
        )

    y = df[TARGET_COLUMN].astype(int)
    groups = df[GROUP_COLUMN]

    print(f"Total records: {len(df)}")
    print(f"Unique repositories: {groups.nunique()}")
    print(f"Unique group IDs: {df['group_id'].nunique()}")
    print(f"Unique artifact IDs: {df['artifact_id'].nunique()}")

    # --------------------------------------------------
    # 6. Define three feature configurations
    # --------------------------------------------------

    X_full = df[
        [
            CURRENT_VERSION,
            TARGET_VERSION,
            *IDENTITY_FEATURES,
            *CATEGORICAL_FEATURES,
            *BOOLEAN_FEATURES,
        ]
    ].copy()

    X_identity = df[
        IDENTITY_FEATURES
    ].copy()

    X_without_identity = df[
        [
            CURRENT_VERSION,
            TARGET_VERSION,
            *CATEGORICAL_FEATURES,
            *BOOLEAN_FEATURES,
        ]
    ].copy()

    # Generate identical repository-grouped folds
    splitter = StratifiedGroupKFold(
        n_splits=N_SPLITS,
        shuffle=True,
        random_state=RANDOM_STATE,
    )

    fold_splits = list(
        splitter.split(X_full, y, groups)
    )

    configurations = [
        (
            "Full + Identity Model",
            X_full,
            build_full_preprocessor(),
        ),
        (
            "Identity-Only Model",
            X_identity,
            build_identity_preprocessor(),
        ),
        (
            "Without Identity Model",
            X_without_identity,
            build_version_metadata_preprocessor(),
        ),
    ]

    results = {}

    for name, X, preprocessor in configurations:

        results[name] = evaluate_model(
            name,
            X,
            y,
            groups,
            fold_splits,
            preprocessor,
        )

    # --------------------------------------------------
    # 7. Display results
    # --------------------------------------------------

    comparison = pd.DataFrame(results).T

    print("\nDEPENDENCY IDENTITY EXPERIMENT RESULTS")
    print("=" * 105)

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

    # --------------------------------------------------
    # 8. Save report
    # --------------------------------------------------

    report_lines = [
        "DEPGUARD - DEPENDENCY IDENTITY EXPERIMENT",
        "=" * 65,
        f"Dataset records: {len(df)}",
        f"Repositories: {groups.nunique()}",
        f"Unique group IDs: {df['group_id'].nunique()}",
        f"Unique artifact IDs: {df['artifact_id'].nunique()}",
        f"Evaluation folds: {N_SPLITS}",
        "Evaluation: StratifiedGroupKFold by repository",
        f"Classification threshold: {THRESHOLD}",
        "",
        "MODEL COMPARISON",
        "-" * 65,
        comparison.to_string(),
        "",
    ]

    for name, metrics in results.items():

        report_lines.append(name)
        report_lines.append("-" * 65)

        for metric_name, value in metrics.items():

            if isinstance(value, float):
                report_lines.append(
                    f"{metric_name}: {value:.4f}"
                )
            else:
                report_lines.append(
                    f"{metric_name}: {value}"
                )

        report_lines.append("")

    REPORT_FILE.write_text(
        "\n".join(report_lines),
        encoding="utf-8",
    )

    print(f"\nReport saved: {REPORT_FILE}")
    print("\nDependency identity experiment completed.")


if __name__ == "__main__":
    main()
