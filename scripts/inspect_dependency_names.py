
import pandas as pd

df = pd.read_csv(
    "depguard_candidate_dataset.tsv",
    sep="\t",
    low_memory=False
)

names = df["dependency_name"].dropna().astype(str)

print("=" * 65)
print("       DEPENDENCY NAME INVESTIGATION")
print("=" * 65)

print("\nTotal records:", len(df))
print("Missing dependency names:", df["dependency_name"].isna().sum())
print("Unique dependency names:", names.nunique())

print("\nMost common dependency names:")
print(names.value_counts().head(25).to_string())

print("\nSample dependency names:")
for name in names.drop_duplicates().head(30):
    print(repr(name))

print("\n[Dependency name format]")

print("Contains colon:", names.str.contains(":").sum())
print("Contains more than one colon:",
      names.str.count(":").gt(1).sum())
print("Contains dot:", names.str.contains(r"\.").sum())

print("\n" + "=" * 65)
print("INVESTIGATION COMPLETED")
print("=" * 65)
