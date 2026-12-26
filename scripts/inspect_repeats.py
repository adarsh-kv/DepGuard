
import pandas as pd

DATASET_PATH = "depguard_candidate_dataset.tsv"

df = pd.read_csv(DATASET_PATH, sep="\t", low_memory=False)

columns = [
    "repository_url",
    "dependency_name",
    "current_version",
    "latest_versions",
]

# Identify repeated combinations
grouped = (
    df.groupby(columns, dropna=False)
    .agg(
        record_count=("current_dep_notransitive_id", "count"),
        project_count=("mvn_project_detail_notransitive_id", "nunique"),
        outcome_count=("outcome", "nunique"),
        outcomes=("outcome", lambda x: ", ".join(
            sorted(x.astype(str).unique())
        )),
    )
    .reset_index()
)

repeated = grouped[grouped["record_count"] > 1]

print("=" * 65)
print("       DEPGUARD REPEATED RECORD INVESTIGATION")
print("=" * 65)

print("\n[1] Combination summary")
print("Total unique combinations:", len(grouped))
print("Repeated combinations:", len(repeated))
print("Rows in repeated combinations:",
      repeated["record_count"].sum())

print("\n[2] Outcome consistency")
print("Repeated combinations with one outcome:",
      (repeated["outcome_count"] == 1).sum())
print("Repeated combinations with conflicting outcomes:",
      (repeated["outcome_count"] > 1).sum())

print("\n[3] Project count")
print("Repeated combinations associated with one project:",
      (repeated["project_count"] == 1).sum())
print("Repeated combinations associated with multiple projects:",
      (repeated["project_count"] > 1).sum())

print("\n[4] Top 15 repeated combinations")

print(
    repeated.sort_values("record_count", ascending=False)
    .head(15)
    .to_string(index=False)
)

print("\n" + "=" * 65)
print("INVESTIGATION COMPLETED")
print("=" * 65)
