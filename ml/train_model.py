
from pathlib import Path

import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder


# --------------------------------------------------
# 1. Project paths and configuration
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATASET_FILE = (
    PROJECT_ROOT
    / "dataset"
    / "processed"
    / "depguard_ml_candidate_stage3.csv"
)

PREDICTIONS_FILE = (
    PROJECT_ROOT
    / "dataset"
    / "processed"
    / "model_experiment_predictions.csv"
)

REPORT_FILE = (
    PROJECT_ROOT
    / "ml"
    / "model_experiment_report.txt"
)

RANDOM_STATE = 42
N_SPLITS = 5


# --------------------------------------------------
# 2. Feature definitions
# --------------------------------------------------

CURRENT_VERSION = "current_version_raw"
TARGET_VERSION = "target_version_raw"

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
ID_COLUMN = "current_dep_notransitive_id"


# --------------------------------------------------
# 3. Build preprocessing pipeline
# --------------------------------------------------

def build_preprocessor():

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
# 4. Build classification pipelines
# --------------------------------------------------

def build_models():

    dummy_pipeline = Pipeline(
        steps=[
            ("preprocessor", build_preprocessor()),
            (
                "classifier",
                DummyClassifier(strategy="most_frequent"),
            ),
        ]
    )

    logistic_pipeline = Pipeline(
        steps=[
            ("preprocessor", build_preprocessor()),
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

    return {
        "Dummy Classifier": dummy_pipeline,
        "Logistic Regression": logistic_pipeline,
    }


# --------------------------------------------------
# 5. Calculate evaluation metrics
# --------------------------------------------------

def calculate_metrics(y_true, y_pred, y_probability):

    return {
        "Accuracy": accuracy_score(y_true, y_pred),
        "Failure Precision": precision_score(
            y_true, y_pred, pos_label=1, zero_division=0
        ),
        "Failure Recall": recall_score(
            y_true, y_pred, pos_label=1, zero_division=0
        ),
        "Failure F1": f1_score(
            y_true, y_pred, pos_label=1, zero_division=0
        ),
        "Average Precision": average_precision_score(
            y_true, y_probability
        ),
    }


# --------------------------------------------------
# 6. Main experiment
# --------------------------------------------------

def main():

    print("Loading ML candidate dataset...")

    if not DATASET_FILE.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATASET_FILE}"
        )

    df = pd.read_csv(DATASET_FILE)

    required_columns = [
        ID_COLUMN,
        GROUP_COLUMN,
        TARGET_COLUMN,
        CURRENT_VERSION,
        TARGET_VERSION,
        *CATEGORICAL_FEATURES,
        *BOOLEAN_FEATURES,
    ]

    missing_columns = [
        column
        for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    if df[required_columns].isnull().any().any():
        raise ValueError(
            "Missing values found in required columns."
        )

    X = df[
        [
            CURRENT_VERSION,
            TARGET_VERSION,
            *CATEGORICAL_FEATURES,
            *BOOLEAN_FEATURES,
        ]
    ].copy()

    y = df[TARGET_COLUMN].astype(int)
    groups = df[GROUP_COLUMN]

    if set(y.unique()) != {0, 1}:
        raise ValueError(
            "Expected binary target labels 0 and 1."
        )

    print(f"Total records: {len(df)}")
    print(f"Unique repositories: {groups.nunique()}")
    print("\nTarget distribution:")
    print(y.value_counts().sort_index())

    # Five-fold repository-grouped evaluation
    splitter = StratifiedGroupKFold(
        n_splits=N_SPLITS,
        shuffle=True,
        random_state=RANDOM_STATE,
    )

    models = build_models()

    all_results = {}
    report_lines = []

    report_lines.append("DEPGUARD - FIRST ML EXPERIMENT")
    report_lines.append("=" * 55)
    report_lines.append(f"Dataset records: {len(df)}")
    report_lines.append(f"Repositories: {groups.nunique()}")
    report_lines.append(f"Evaluation folds: {N_SPLITS}")
    report_lines.append(
        "Evaluation: StratifiedGroupKFold by repository"
    )
    report_lines.append("")

    for model_name, model in models.items():

        print(f"\nEvaluating {model_name}...")

        y_actual_all = []
        y_predicted_all = []
        y_probability_all = []

        # Store predictions at their original dataset positions
        y_predicted_ordered = [None] * len(df)
        y_probability_ordered = [None] * len(df)
        y_fold_ordered = [None] * len(df)

        fold_number = 0

        for train_indices, test_indices in splitter.split(
            X, y, groups
        ):

            fold_number += 1

            X_train = X.iloc[train_indices]
            X_test = X.iloc[test_indices]

            y_train = y.iloc[train_indices]
            y_test = y.iloc[test_indices]

            train_groups = set(groups.iloc[train_indices])
            test_groups = set(groups.iloc[test_indices])

            if train_groups.intersection(test_groups):
                raise ValueError(
                    f"Repository leakage in fold {fold_number}"
                )

            model.fit(X_train, y_train)

            predictions = model.predict(X_test)
            probabilities = model.predict_proba(X_test)[:, 1]

            y_actual_all.extend(y_test.tolist())
            y_predicted_all.extend(predictions.tolist())
            y_probability_all.extend(probabilities.tolist())

            # Preserve original dataset row order
            for position, prediction, probability in zip(
                test_indices,
                predictions,
                probabilities,
            ):
                y_predicted_ordered[position] = int(prediction)
                y_probability_ordered[position] = float(probability)
                y_fold_ordered[position] = fold_number

            print(
                f"  Fold {fold_number}/{N_SPLITS} completed."
            )

        # Overall out-of-fold evaluation
        metrics = calculate_metrics(
            y_actual_all,
            y_predicted_all,
            y_probability_all,
        )

        all_results[model_name] = metrics

        report_lines.append(model_name)
        report_lines.append("-" * 55)

        for metric_name, value in metrics.items():

            report_lines.append(
                f"{metric_name}: {value:.4f}"
            )

        report_lines.append("")
        report_lines.append("Classification report:")
        report_lines.append(
            classification_report(
                y_actual_all,
                y_predicted_all,
                target_names=["Success", "Failure"],
                zero_division=0,
            )
        )

        report_lines.append("Confusion matrix:")
        report_lines.append(
            str(
                confusion_matrix(
                    y_actual_all,
                    y_predicted_all,
                    labels=[0, 1],
                )
            )
        )

        report_lines.append("")

        if model_name == "Logistic Regression":

            df_predictions = pd.DataFrame({
                ID_COLUMN: df[ID_COLUMN],
                GROUP_COLUMN: groups,
                "fold": y_fold_ordered,
                "actual_outcome": y,
                "predicted_outcome": y_predicted_ordered,
                "failure_probability": y_probability_ordered,
            })

            df_predictions.to_csv(
                PREDICTIONS_FILE,
                index=False,
            )

    # Model comparison
    comparison = pd.DataFrame(all_results).T

    report_lines.append("MODEL COMPARISON")
    report_lines.append("=" * 55)
    report_lines.append(comparison.to_string())
    report_lines.append("")

    REPORT_FILE.write_text(
        "\n".join(report_lines),
        encoding="utf-8",
    )

    print("\nMODEL COMPARISON")
    print("=" * 55)
    print(comparison.to_string())

    print("\nExperiment completed.")
    print(f"Report: {REPORT_FILE}")
    print(f"Predictions: {PREDICTIONS_FILE}")


if __name__ == "__main__":
    main()
