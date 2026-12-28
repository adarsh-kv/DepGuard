
import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    average_precision_score,
    confusion_matrix,
)

# --------------------------------------------------
# 1. Load out-of-fold predictions
# --------------------------------------------------

file_path = (
    "dataset/processed/"
    "model_experiment_predictions.csv"
)

df = pd.read_csv(file_path)

# --------------------------------------------------
# 2. Validate prediction data
# --------------------------------------------------

required_columns = [
    "repository_url",
    "fold",
    "actual_outcome",
    "predicted_outcome",
    "failure_probability",
]

missing = [
    column for column in required_columns
    if column not in df.columns
]

if missing:
    raise ValueError(f"Missing columns: {missing}")

if df["fold"].isnull().any():
    raise ValueError("Missing fold assignments found.")

if df["fold"].nunique() != 5:
    raise ValueError("Expected exactly five folds.")

# --------------------------------------------------
# 3. Calculate metrics for each fold
# --------------------------------------------------

THRESHOLD = 0.80

print("\nDEPGUARD - FOLD-WISE MODEL EVALUATION")
print("=" * 105)

print(f"Classification threshold: {THRESHOLD:.2f}\n")

header = (
    f"{'Fold':<7}"
    f"{'Records':<10}"
    f"{'Repos':<9}"
    f"{'Failures':<11}"
    f"{'Precision':<12}"
    f"{'Recall':<11}"
    f"{'F1':<10}"
    f"{'FP':<9}"
    f"{'FN':<9}"
)

print(header)
print("-" * 105)

for fold_number, fold_df in df.groupby("fold", sort=True):

    actual = fold_df["actual_outcome"].astype(int)

    probabilities = fold_df["failure_probability"]

    predictions = (
        probabilities >= THRESHOLD
    ).astype(int)

    tn, fp, fn, tp = confusion_matrix(
        actual,
        predictions,
        labels=[0, 1],
    ).ravel()

    precision = precision_score(
        actual,
        predictions,
        zero_division=0,
    )

    recall = recall_score(
        actual,
        predictions,
        zero_division=0,
    )

    f1 = f1_score(
        actual,
        predictions,
        zero_division=0,
    )

    print(
        f"{int(fold_number):<7}"
        f"{len(fold_df):<10}"
        f"{fold_df['repository_url'].nunique():<9}"
        f"{int(actual.sum()):<11}"
        f"{precision:<12.4f}"
        f"{recall:<11.4f}"
        f"{f1:<10.4f}"
        f"{fp:<9}"
        f"{fn:<9}"
    )

print("-" * 105)

# --------------------------------------------------
# 4. Overall verification
# --------------------------------------------------

actual = df["actual_outcome"].astype(int)

predictions = (
    df["failure_probability"] >= THRESHOLD
).astype(int)

print(
    f"\nOVERALL METRICS AT THRESHOLD {THRESHOLD:.2f}"
)

print(
    f"Accuracy:  "
    f"{accuracy_score(actual, predictions):.4f}"
)

print(
    f"Precision: "
    f"{precision_score(actual, predictions, zero_division=0):.4f}"
)

print(
    f"Recall:    "
    f"{recall_score(actual, predictions, zero_division=0):.4f}"
)

print(
    f"F1-score:  "
    f"{f1_score(actual, predictions, zero_division=0):.4f}"
)

print(
    f"Average Precision: "
    f"{average_precision_score(actual, df['failure_probability']):.4f}"
)

print("\nFold-wise evaluation completed.")
