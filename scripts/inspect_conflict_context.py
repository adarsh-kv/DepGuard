
import pandas as pd

df = pd.read_csv(
    "depguard_candidate_dataset.tsv",
    sep="\t",
    low_memory=False
)

# Identify the same repository, dependency, versions
# and project-detail ID.
group_columns = [
    "repository_url",
    "dependency_name",
    "current_version",
    "latest_versions",
    "mvn_project_detail_notransitive_id",
]

analysis = (
    df.groupby(group_columns, dropna=False)
    .agg(
        record_count=("current_dep_notransitive_id", "count"),
        outcome_count=("outcome", "nunique"),
        outcomes=("outcome", lambda x: ", ".join(
            sorted(x.astype(str).unique())
        )),
        scopes=("dependency_scope", lambda x: ", ".join(
            sorted(x.dropna().astype(str).unique())
        )),
        update_levels=("update_level", lambda x: ", ".join(
            sorted(x.dropna().astype(str).unique())
        )),
    )
    .reset_index()
)

# Groups with conflicting outcomes inside the same project
internal_conflicts = analysis[analysis["outcome_count"] > 1]

# Groups with repeated records but consistent outcomes
repeated_same_project = analysis[analysis["record_count"] > 1]

print("=" * 65)
print("    DEPGUARD CONFLICT CONTEXT INVESTIGATION")
print("=" * 65)

print("\n[1] Project-level grouping")
print("Total project-level groups:", len(analysis))

print("\n[2] Conflicting outcomes within the same project")
print("Conflicting project-level groups:", len(internal_conflicts))

print("\n[3] Repeated records within the same project")
print("Repeated project-level groups:", len(repeated_same_project))

print("\n[4] Scope and update-level information")
print("Unique dependency scopes:", df["dependency_scope"].nunique())
print("Unique update levels:", df["update_level"].nunique())

print("\n[5] Sample internal conflicts")

if internal_conflicts.empty:
    print("No conflicting outcomes found within the same project-level group.")
else:
    print(
        internal_conflicts.head(20).to_string(index=False)
    )

print("\n" + "=" * 65)
print("INVESTIGATION COMPLETED")
print("=" * 65)
