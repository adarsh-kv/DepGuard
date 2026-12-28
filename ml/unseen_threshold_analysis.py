
from pathlib import Path

import pandas as pd

from sklearn.metrics import (
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
)

ROOT = Path(__file__).resolve().parents[1]

PREDICTION_FILES = {
    "Without Identity": (
        ROOT
        / "dataset/processed/"
        / "unseen_dependency_predictions_without_identity.csv"
    ),
    "Full + Identity": (
        ROOT
        / "dataset/processed/"
        / "unseen_dependency_predictions_full_plus_identity.csv"
    ),
}

THRESHOLDS = [
    0.30,
    0.40,
    0.50,
    0.60,
    0.70,
    0.75,
    0.80,
    0.85,
    0.90,
]

REPORT_FILE = ROOT / "ml/unseen_threshold_analysis_report.txt"


def analyse_model(name, file_path):

    if not file_path.exists():
        raise FileNotFoundError(file_path)

    df = pd.read_csv(file_path)

    actual = df["actual"].astype(int)
    probabilities = df["failure_probability"]

    results = []

    for threshold in THRESHOLDS:

        predicted = (
            probabilities >= threshold
        ).astype(int)

        tn, fp, fn, tp = confusion_matrix(
            actual,
            predicted,
            labels=[0, 1],
        ).ravel()

        results.append({
            "Model": name,
            "Threshold": threshold,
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
            "True Positives": int(tp),
            "True Negatives": int(tn),
        })

    return results


def main():

    print("Starting unseen-dependency threshold analysis...")

    all_results = []

    for name, file_path in PREDICTION_FILES.items():

        print(f"\nAnalysing: {name}")

        results = analyse_model(name, file_path)

        all_results.extend(results)

        for result in results:

            print(
                f"Threshold {result['Threshold']:.2f} | "
                f"Precision {result['Precision']:.4f} | "
                f"Recall {result['Recall']:.4f} | "
                f"F1 {result['F1']:.4f} | "
                f"FP {result['False Positives']} | "
                f"FN {result['False Negatives']}"
            )

    results_df = pd.DataFrame(all_results)

    print("\nBEST F1 THRESHOLD FOR EACH MODEL")
    print("=" * 75)

    best_indices = (
        results_df.groupby("Model")["F1"].idxmax()
    )

    best_results = results_df.loc[best_indices]

    print(
        best_results[
            [
                "Model",
                "Threshold",
                "Precision",
                "Recall",
                "F1",
                "False Positives",
                "False Negatives",
            ]
        ].to_string(
            index=False,
            float_format=lambda value: f"{value:.4f}",
        )
    )

    REPORT_FILE.write_text(
        "DEPGUARD - UNSEEN DEPENDENCY THRESHOLD ANALYSIS\n"
        + "=" * 65
        + "\n\n"
        + results_df.to_string(index=False)
        + "\n\nBEST F1 THRESHOLDS\n"
        + best_results.to_string(index=False),
        encoding="utf-8",
    )

    print(f"\nReport saved: {REPORT_FILE}")
    print("Threshold analysis completed.")


if __name__ == "__main__":
    main()
