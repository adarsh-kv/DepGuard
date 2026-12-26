
import pandas as pd

df = pd.read_csv(
    "depguard_candidate_dataset.tsv",
    sep="\t",
    low_memory=False
)

print("=" * 65)
print("       UPDATE LEVEL AND OUTCOME VALIDATION")
print("=" * 65)

print("\n[1] Update level distribution by outcome")

table = pd.crosstab(
    df["update_level"].fillna("Missing"),
    df["outcome"],
    margins=True
)

print(table.to_string())

print("\n[2] Failure percentage within each update level")

failure_rates = (
    df.assign(
        update_level=df["update_level"].fillna("Missing")
    )
    .groupby("update_level")["outcome"]
    .agg(["count", "sum", "mean"])
)

failure_rates["failure_percentage"] = (
    failure_rates["mean"] * 100
)

print(
    failure_rates[
        ["count", "sum", "failure_percentage"]
    ].round(2).to_string()
)

print("\n[3] Outcome distribution")

print(df["outcome"].value_counts().to_string())

print("\n[4] Records per repository")

repo_counts = df.groupby("repository_url").agg(
    records=("outcome", "size"),
    failures=("outcome", "sum")
)

print("Unique repositories:", len(repo_counts))
print("Largest repository record count:", repo_counts["records"].max())
print("Repositories with only one record:",
      (repo_counts["records"] == 1).sum())

print("\n" + "=" * 65)
print("VALIDATION COMPLETED")
print("=" * 65)
