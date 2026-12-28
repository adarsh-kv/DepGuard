
import pandas as pd

from sklearn.metrics import (
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
)

# Load verified out-of-fold predictions
file_path = (
    "dataset/processed/"
    "model_experiment_predictions.csv"
)

df = pd.read_csv(file_path)

y_actual = df["actual_outcome"]
probabilities = df["failure_probability"]

thresholds = [
    0.70, 0.75, 0.80, 0.85,
    0.90, 0.95
]

print("\nDEPGUARD - THRESHOLD ANALYSIS")
print("=" * 90)

print(
    f"{'Threshold':<12}"
    f"{'Precision':<12}"
    f"{'Recall':<12}"
    f"{'F1':<12}"
    f"{'False Positives':<19}"
    f"{'False Negatives':<18}"
)

print("-" * 90)

for threshold in thresholds:

    predictions = (
        probabilities >= threshold
    ).astype(int)

    tn, fp, fn, tp = confusion_matrix(
        y_actual,
        predictions,
        labels=[0, 1],
    ).ravel()

    precision = precision_score(
        y_actual,
        predictions,
        zero_division=0,
    )

    recall = recall_score(
        y_actual,
        predictions,
        zero_division=0,
    )

    f1 = f1_score(
        y_actual,
        predictions,
        zero_division=0,
    )

    print(
        f"{threshold:<12.2f}"
        f"{precision:<12.4f}"
        f"{recall:<12.4f}"
        f"{f1:<12.4f}"
        f"{fp:<19}"
        f"{fn:<18}"
    )

print("\nAnalysis completed.")
