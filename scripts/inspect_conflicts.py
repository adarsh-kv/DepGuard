
import pandas as pd

df = pd.read_csv(
    "depguard_candidate_dataset.tsv",
    sep="\t",
    low_memory=False
)

keys = [
    "repository_url",
    "dependency_name",
    "current_version",
    "latest_versions",
]

# Identify combinations having both True and False outcomes
outcome_counts = (
    df.groupby(keys, dropna=False)["outcome"]
    .nunique()
)

conflict_keys = outcome_counts[outcome_counts > 1].index

conflicts = (
    df.set_index(keys)
    .loc[conflict_keys]
    .reset_index()
)

print("=" * 65)
print("       CONFLICTING OUTCOME INVESTIGATION")
print("=" * 65)

print("\nTotal conflicting records:", len(conflicts))

print(
    "\nOutcome distribution:"
)
print(conflicts["outcome"].value_counts().to_string())

print(
    "\nUnique repositories:",
    conflicts["repository_url"].nunique()
)

print(
    "\nUnique project-detail IDs:",
    conflicts["mvn_project_detail_notransitive_id"].nunique()
)

print(
    "\nUnique dependency update IDs:",
    conflicts["current_dep_notransitive_id"].nunique()
)

print("\nFirst 20 conflicting records:")

print(
    conflicts[
        keys + [
            "mvn_project_detail_notransitive_id",
            "current_dep_notransitive_id",
            "dependency_scope",
            "update_level",
            "outcome",
        ]
    ].head(20).to_string(index=False)
)

print("\n" + "=" * 65)
print("INVESTIGATION COMPLETED")
print("=" * 65)
