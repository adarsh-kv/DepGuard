
from pathlib import Path

import pandas as pd


# --------------------------------------------------
# PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = (
    BASE_DIR
    / "dataset"
    / "processed"
    / "depguard_stage1_cleaned.csv"
)

OUTPUT_DIR = BASE_DIR / "dataset" / "processed"

OUTPUT_FILE = OUTPUT_DIR / "depguard_features_stage1.csv"

REPORT_FILE = OUTPUT_DIR / "feature_engineering_report.txt"


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

print("=" * 65)
print("       DEPGUARD FEATURE ENGINEERING")
print("=" * 65)

if not INPUT_FILE.exists():
    raise FileNotFoundError(f"Dataset not found: {INPUT_FILE}")

df = pd.read_csv(INPUT_FILE, low_memory=False)

original_count = len(df)

print(f"\nRecords loaded: {original_count:,}")


# --------------------------------------------------
# EXTRACT MAVEN DEPENDENCY COORDINATES
# --------------------------------------------------

coordinates = (
    df["dependency_name"]
    .astype(str)
    .str.split(":", n=1, expand=True)
)

if coordinates.shape[1] != 2:
    raise ValueError("Unexpected Maven dependency coordinate format.")

df["group_id"] = coordinates[0].str.strip()
df["artifact_id"] = coordinates[1].str.strip()

if (
    df["group_id"].eq("").any()
    or df["artifact_id"].eq("").any()
):
    raise ValueError("Empty group ID or artifact ID detected.")


# --------------------------------------------------
# PREPARE CATEGORICAL FEATURES
# --------------------------------------------------

df["scope_feature"] = df["scope_base"].astype("string")

df["java_version_feature"] = (
    df["java_version_category"].astype("string")
)


# --------------------------------------------------
# PREPARE BOOLEAN FEATURES
# --------------------------------------------------

boolean_columns = [
    "has_module_metadata",
    "is_optional",
    "is_auto",
]

for column in boolean_columns:
    df[column] = df[column].astype(bool)


# --------------------------------------------------
# CLASSIFIER INFORMATION
# --------------------------------------------------

classifier = df["classifier"].astype("string").str.strip()

df["has_classifier"] = (
    classifier.notna() & classifier.ne("")
).astype(bool)


# --------------------------------------------------
# PRESERVE RAW VERSION INFORMATION
# --------------------------------------------------

df["current_version_raw"] = (
    df["current_version"].astype("string")
)

df["target_version_raw"] = (
    df["latest_versions"].astype("string")
)


# --------------------------------------------------
# DEFINE FEATURE AND METADATA COLUMNS
# --------------------------------------------------

# These are candidate predictive features.
# Version strings will receive further engineering later.
# update_level is deliberately excluded pending provenance checks.

FEATURE_COLUMNS = [
    "group_id",
    "artifact_id",
    "current_version_raw",
    "target_version_raw",
    "scope_feature",
    "has_module_metadata",
    "is_optional",
    "is_auto",
    "java_version_feature",
    "has_classifier",
]

# Identifiers are retained for tracing and grouped evaluation.
# They must never be supplied to the model as predictive features.

METADATA_COLUMNS = [
    "current_dep_notransitive_id",
    "mvn_project_detail_notransitive_id",
    "repository_url",
    "dependency_name",
    "classifier",
    "update_level_clean",
]

OUTPUT_COLUMNS = (
    METADATA_COLUMNS
    + FEATURE_COLUMNS
    + ["outcome_label"]
)

result = df[OUTPUT_COLUMNS].copy()


# --------------------------------------------------
# VALIDATION
# --------------------------------------------------

if len(result) != original_count:
    raise ValueError("Record count changed during feature extraction.")

if result["outcome_label"].isna().any():
    raise ValueError("Missing target labels detected.")

if not result["outcome_label"].isin([0, 1]).all():
    raise ValueError("Unexpected target label detected.")

if result[["group_id", "artifact_id"]].isna().any().any():
    raise ValueError("Missing dependency coordinates detected.")

if result.duplicated(
    subset=["current_dep_notransitive_id"]
).any():
    raise ValueError("Duplicate update IDs detected.")


# --------------------------------------------------
# SAVE FEATURE DATASET
# --------------------------------------------------

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

result.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8"
)


# --------------------------------------------------
# GENERATE REPORT
# --------------------------------------------------

report = []

report.append("DEPGUARD - FEATURE ENGINEERING REPORT")
report.append("=" * 55)

report.append(f"Input records: {original_count:,}")
report.append(f"Output records: {len(result):,}")
report.append(f"Output columns: {len(result.columns)}")

report.append("\nCandidate predictive features:")
report.extend(FEATURE_COLUMNS)

report.append("\nMetadata columns (not model features):")
report.extend(METADATA_COLUMNS)

report.append("\nOutcome distribution:")
report.append(
    result["outcome_label"]
    .value_counts()
    .sort_index()
    .to_string()
)

report.append("\nMissing values in candidate features:")
report.append(
    result[FEATURE_COLUMNS]
    .isna()
    .sum()
    .to_string()
)

report.append("\nUpdate level:")
report.append(
    "Preserved as metadata; excluded from candidate features "
    "pending provenance verification."
)

report.append("\nValidation:")
report.append("Record count preserved: PASS")
report.append("Dependency coordinates extracted: PASS")
report.append("Target labels validated: PASS")
report.append("Update IDs unique: PASS")
report.append("Metadata separated from candidate features: PASS")

report_text = "\n".join(report)

REPORT_FILE.write_text(report_text, encoding="utf-8")

print("\n" + report_text)

print("\n" + "=" * 65)
print("FEATURE ENGINEERING COMPLETED")
print(f"Dataset: {OUTPUT_FILE}")
print(f"Report: {REPORT_FILE}")
print("=" * 65)
