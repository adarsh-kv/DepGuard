
from pathlib import Path

import pandas as pd

from sklearn.metrics import (
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
)

ROOT = Path(__file__).resolve().parents[1]

PREDICTION_FILE = (
    ROOT
    / "dataset"
    / "processed"
    / "unseen_dependency_predictions_full_plus_identity.csv"
)

REPORT_FILE = (
    ROOT
    / "ml"
    / "unseen_fold_analysis_report.txt"
)

THRESHOLD = 0.75


def main():

    print("Loading Full + Identity predictions...")

    df = pd.read_csv(PREDICTION_FILE)

    required = [
        "actual",
        "failure_probability",
        "fold",
    ]

    missing = [
        column for column in required
        if column not in df.columns
    ]

    if missing:
        raise ValueError(
            f"Missing columns: {missing}. "
            "Check unseen_dependency_experiment.py."
        )

    df["actual"] = df["actual"].astype(int)
    df["fold"] = df["fold"].astype(int)

    results = []

    for fold_number in sorted(df["fold"].unique()):

        fold_df = df[df["fold"] == fold_number]

        actual = fold_df["actual"]

        predicted = (
            fold_df["failure_probability"] >= THRESHOLD
        ).astype(int)

        tn, fp, fn, tp = confusion_matrix(
            actual,
            predicted,
            labels=[0, 1],
        ).ravel()

        results.append({
            "Fold": fold_number,
            "Records": len(fold_df),
            "Failures": int((actual == 1).sum()),
            "Precision": precision_score(
                actual,
                predicted,
                zero_division=0,
            ),
            "Recall": recall_score(
                actual,
                predicted,
                zero_division=0,
            ),
            "F1": f1_score(
                actual,
                predicted,
                zero_division=0,
            ),
            "False Positives": int(fp),
            "False Negatives": int(fn),
        })

    result_df = pd.DataFrame(results)

    print(f"\nFOLD-WISE RESULTS AT THRESHOLD {THRESHOLD:.2f}")
    print("=" * 100)

    print(
        result_df.to_string(
            index=False,
            float_format=lambda value: f"{value:.4f}",
        )
    )

    print("\nOVERALL RESULTS")

    actual = df["actual"]

    predicted = (
        df["failure_probability"] >= THRESHOLD
    ).astype(int)

    tn, fp, fn, tp = confusion_matrix(
        actual,
        predicted,
        labels=[0, 1],
    ).ravel()

    overall = {
        "Precision": precision_score(
            actual, predicted, zero_division=0
        ),
        "Recall": recall_score(
            actual, predicted, zero_division=0
        ),
        "F1": f1_score(
            actual, predicted, zero_division=0
        ),
        "False Positives": int(fp),
        "False Negatives": int(fn),
    }

    for name, value in overall.items():
        print(f"{name}: {value:.4f}" if isinstance(value, float)
              else f"{name}: {value}")

    report = [
        "DEPGUARD - UNSEEN DEPENDENCY FOLD ANALYSIS",
        "=" * 65,
        f"Threshold: {THRESHOLD}",
        "",
        "FOLD-WISE RESULTS",
        result_df.to_string(index=False),
        "",
        "OVERALL RESULTS",
        *[
            f"{name}: {value}"
            for name, value in overall.items()
        ],
    ]

    REPORT_FILE.write_text(
        "\n".join(report),
        encoding="utf-8",
    )

    print(f"\nReport saved: {REPORT_FILE}")
    print("Fold analysis completed.")


if __name__ == "__main__":
    main()
