
from pathlib import Path
import pandas as pd

# DepGuard dataset location
DATASET_PATH = Path("depguard_candidate_dataset.tsv")

print("=" * 65)
print("             DEPGUARD DATASET INSPECTION")
print("=" * 65)

# 1. Load the TSV dataset
print("\n[1] Loading dataset...")

df = pd.read_csv(
    DATASET_PATH,
    sep="\t",
    low_memory=False
)

print("Dataset loaded successfully.")

# 2. Basic information
print("\n[2] Dataset dimensions")
print(f"Rows: {df.shape[0]:,}")
print(f"Columns: {df.shape[1]}")

print("\nColumn names:")
for column in df.columns:
    print(f"- {column}")

# 3. Data types
print("\n[3] Column data types")
print(df.dtypes.to_string())

# 4. Outcome distribution
print("\n[4] Outcome distribution")
print(df["outcome"].value_counts(dropna=False).to_string())

print("\nOutcome percentages:")
print(
    (df["outcome"].value_counts(normalize=True) * 100)
    .round(2)
    .to_string()
)

# 5. Missing values
print("\n[5] Missing values")
missing = df.isnull().sum()
missing = missing[missing > 0]

if missing.empty:
    print("No missing values found.")
else:
    print(missing.to_string())

# 6. Duplicate records
print("\n[6] Duplicate checks")

print(
    "Exact duplicate rows:",
    df.duplicated().sum()
)

print(
    "Duplicate update IDs:",
    df["current_dep_notransitive_id"].duplicated().sum()
)

print(
    "Duplicate project-detail IDs:",
    df["mvn_project_detail_notransitive_id"].duplicated().sum()
)

# 7. Repository coverage
print("\n[7] Repository coverage")

print(
    "Unique repositories:",
    df["repository_url"].nunique()
)

print("\nRepositories by outcome:")
print(
    df.groupby("outcome")["repository_url"]
    .nunique()
    .to_string()
)

# 8. Repeated dependency-update combinations
print("\n[8] Repeated dependency-update combinations")

combination_columns = [
    "repository_url",
    "dependency_name",
    "current_version",
    "latest_versions",
]

repeated = df.duplicated(
    subset=combination_columns,
    keep=False
)

print(
    "Rows belonging to repeated combinations:",
    repeated.sum()
)

# 9. Final summary
print("\n" + "=" * 65)
print("INSPECTION COMPLETED")
print("=" * 65)
