
import re
import pandas as pd

df = pd.read_csv(
    "depguard_candidate_dataset.tsv",
    sep="\t",
    low_memory=False
)


def classify_version(version):
    if pd.isna(version):
        return "Missing"

    version = str(version).strip()

    if re.fullmatch(r"\d+(?:\.\d+)*", version):
        return "Numeric dotted"

    if re.fullmatch(r"\d+(?:\.\d+)*-[A-Za-z0-9.-]+", version):
        return "Numeric with hyphen qualifier"

    if re.fullmatch(r"\d+(?:\.\d+)*\.[A-Za-z][A-Za-z0-9.-]*", version):
        return "Numeric with dot qualifier"

    if re.search(r"\d{8}", version):
        return "Possible timestamp version"

    return "Other format"


print("=" * 65)
print("       MAVEN VERSION FORMAT INVESTIGATION")
print("=" * 65)

for column in ["current_version", "latest_versions"]:

    print(f"\n[{column}]")

    categories = df[column].apply(classify_version)

    print("\nFormat distribution:")
    print(categories.value_counts().to_string())

    print("\nExamples of each format:")

    sample = pd.DataFrame({
        "version": df[column],
        "format": categories
    }).drop_duplicates("version")

    for category in sample["format"].unique():
        print(f"\n{category}:")

        examples = sample.loc[
            sample["format"] == category,
            "version"
        ].head(5)

        for value in examples:
            print(" ", value)


print("\n" + "=" * 65)
print("INVESTIGATION COMPLETED")
print("=" * 65)
