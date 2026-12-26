
import re
from pathlib import Path

import pandas as pd


# --------------------------------------------------
# PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "depguard_candidate_dataset.tsv"

OUTPUT_DIR = BASE_DIR / "dataset" / "processed"

OUTPUT_FILE = OUTPUT_DIR / "depguard_stage1_cleaned.csv"

REPORT_FILE = OUTPUT_DIR / "preparation_report.txt"


# --------------------------------------------------
# LOAD ORIGINAL DATASET
# --------------------------------------------------

print("=" * 65)
print("             DEPGUARD DATASET PREPARATION")
print("=" * 65)

if not INPUT_FILE.exists():
    raise FileNotFoundError(
        f"Input dataset not found: {INPUT_FILE}"
    )

df = pd.read_csv(
    INPUT_FILE,
    sep="\t",
    low_memory=False
)

original_rows = len(df)

print(f"\nOriginal records loaded: {original_rows:,}")


# --------------------------------------------------
# NORMALIZE DEPENDENCY SCOPE
# --------------------------------------------------

scope = df["dependency_scope"].fillna("").astype(str).str.strip()

valid_scopes = [
    "compile",
    "provided",
    "runtime",
    "test",
    "system",
    "import"
]

df["scope_base"] = scope.str.extract(
    r"^(compile|provided|runtime|test|system|import)\b",
    expand=False
)

if df["scope_base"].isna().any():
    raise ValueError(
        "Unexpected dependency scope found. "
        "Review the original data before continuing."
    )

df["has_module_metadata"] = scope.str.contains(
    r"--\s*module",
    case=False,
    regex=True
)

df["is_optional"] = scope.str.contains(
    r"\(optional\)",
    case=False,
    regex=True
)

df["is_auto"] = scope.str.contains(
    r"\[auto\]|\(auto\)",
    case=False,
    regex=True
)


# --------------------------------------------------
# NORMALIZE UPDATE LEVEL
# --------------------------------------------------

df["update_level_clean"] = (
    df["update_level"]
    .fillna("Missing")
    .astype(str)
    .str.strip()
)


# --------------------------------------------------
# NORMALIZE JAVA VERSION
# --------------------------------------------------

def normalize_java_version(value):

    if pd.isna(value):
        return "Missing"

    value = str(value).strip()

    if value in ("1.8", "1.8.0", "8"):
        return "Java 8"

    if value in ("11", "11.0"):
        return "Java 11"

    return f"Other: {value}"


df["java_version_category"] = (
    df["java_version"].apply(normalize_java_version)
)


# --------------------------------------------------
# CONVERT TARGET LABEL
# --------------------------------------------------

outcome_text = df["outcome"].astype(str).str.strip()

df["outcome_label"] = outcome_text.map({
    "False": 0,
    "True": 1
})

if df["outcome_label"].isna().any():
    raise ValueError(
        "Unexpected outcome value found. "
        "Expected only True or False."
    )

df["outcome_label"] = df["outcome_label"].astype("int64")


# --------------------------------------------------
# VALIDATION
# --------------------------------------------------

if len(df) != original_rows:
    raise ValueError("Record count changed during preparation.")

if df["scope_base"].isna().any():
    raise ValueError("Some dependency scopes were not normalized.")

if not df["outcome_label"].isin([0, 1]).all():
    raise ValueError("Invalid target labels found.")


# --------------------------------------------------
# SAVE PREPARED DATASET
# --------------------------------------------------

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

df.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8"
)


# --------------------------------------------------
# GENERATE PREPARATION REPORT
# --------------------------------------------------

report = []

report.append("DEPGUARD - DATASET PREPARATION REPORT")
report.append("=" * 55)

report.append(f"Original records: {original_rows}")
report.append(f"Prepared records: {len(df)}")
report.append(f"Records removed: {original_rows - len(df)}")

report.append("\nOutcome distribution:")
report.append(
    df["outcome_label"].value_counts().sort_index().to_string()
)

report.append("\nNormalized dependency scopes:")
report.append(
    df["scope_base"].value_counts().to_string()
)

report.append("\nUpdate levels:")
report.append(
    df["update_level_clean"].value_counts().to_string()
)

report.append("\nJava version categories:")
report.append(
    df["java_version_category"].value_counts().to_string()
)

report.append("\nMetadata indicators:")
report.append(
    f"Module metadata: {int(df['has_module_metadata'].sum())}"
)
report.append(
    f"Optional dependencies: {int(df['is_optional'].sum())}"
)
report.append(
    f"Automatic markers: {int(df['is_auto'].sum())}"
)

report.append("\nMissing values in original columns:")
report.append(
    df[
        [
            "latest_versions",
            "classifier",
            "update_level"
        ]
    ].isna().sum().to_string()
)

report.append("\nValidation:")
report.append("Record count preserved: PASS")
report.append("Scope normalization: PASS")
report.append("Target label conversion: PASS")
report.append("No records removed: PASS")

report_text = "\n".join(report)

REPORT_FILE.write_text(
    report_text,
    encoding="utf-8"
)

print("\n" + report_text)

print("\n" + "=" * 65)
print("PREPARATION COMPLETED")
print(f"Dataset: {OUTPUT_FILE}")
print(f"Report:  {REPORT_FILE}")
print("=" * 65)
