
import subprocess
from pathlib import Path

import pandas as pd


# Project directories
PROJECT_ROOT = Path(__file__).resolve().parents[1]

FEATURES_FILE = (
    PROJECT_ROOT
    / "dataset"
    / "processed"
    / "depguard_features_stage1.csv"
)

JAVA_PROJECT_DIR = (
    PROJECT_ROOT
    / "tools"
    / "maven-version-checker"
)

MAVEN_CMD = Path(
    r"C:\Tools\apache-maven-3.10.3\bin\mvn.cmd"
)

INPUT_FILE = JAVA_PROJECT_DIR / "python_version_input.tsv"
OUTPUT_FILE = JAVA_PROJECT_DIR / "python_version_output.tsv"

SAMPLE_OUTPUT = (
    PROJECT_ROOT
    / "dataset"
    / "processed"
    / "version_comparison_sample.csv"
)


def main():

    print("Loading DepGuard feature dataset...")

    if not FEATURES_FILE.exists():
        raise FileNotFoundError(
            f"Feature dataset not found: {FEATURES_FILE}"
        )

    required_columns = [
        "current_dep_notransitive_id",
        "current_version_raw",
        "target_version_raw",
    ]

    df = pd.read_csv(FEATURES_FILE)

    missing_columns = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    # Select only 10 records for the initial integration test
    sample = df[required_columns].copy()

    sample.columns = [
        "id",
        "current_version",
        "target_version",
    ]

    # Convert IDs to strings for TSV processing
    sample["id"] = sample["id"].astype(str)

    # Prepare input for Java
    sample.to_csv(
        INPUT_FILE,
        sep="\t",
        index=False,
        encoding="utf-8",
    )

    print(f"Prepared {len(sample)} records for Java.")

    # Execute Maven Java helper
    command = [
        "cmd.exe",
        "/c",
        str(MAVEN_CMD),
        "exec:java",
        "-Dexec.mainClass=VersionChecker",
        (
            f"-Dexec.args={INPUT_FILE.name} "
            f"{OUTPUT_FILE.name}"
        ),
    ]

    print("Running Maven version comparison helper...")

    result = subprocess.run(
        command,
        cwd=JAVA_PROJECT_DIR,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )

    if result.returncode != 0:
        raise RuntimeError(
            "Java version comparison failed:\n"
            + result.stdout
            + "\n"
            + result.stderr
        )

    print(result.stdout)

    # Read Java comparison results
    if not OUTPUT_FILE.exists():
        raise FileNotFoundError(
            "Java output file was not generated."
        )

    comparison_results = pd.read_csv(
        OUTPUT_FILE,
        sep="\t",
        dtype={"id": str},
    )

    # Save sample results
    comparison_results.to_csv(
        SAMPLE_OUTPUT,
        index=False,
    )

    print("\nPython-Java integration completed.")
    print(f"Records received: {len(comparison_results)}")
    print(f"Results saved to: {SAMPLE_OUTPUT}")

    print("\nComparison results:")
    print(comparison_results.to_string(index=False))


if __name__ == "__main__":
    main()
