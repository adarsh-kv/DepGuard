
import sys
import tempfile
from pathlib import Path

# Add backend directory to Python import path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
BACKEND_DIR = PROJECT_ROOT / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from app.services.pom_parser import extract_direct_dependencies


MAVEN_NAMESPACE = "http://maven.apache.org/POM/4.0.0"


def create_test_pom(content):
    """Create a temporary POM file for testing."""
    temporary_file = tempfile.NamedTemporaryFile(
        mode="w",
        suffix=".xml",
        encoding="utf-8",
        delete=False,
    )

    temporary_file.write(content)
    temporary_file.close()

    return Path(temporary_file.name)


def run_test(test_name, pom_content, expected_count, validator=None):
    """Run one parser test."""
    pom_path = create_test_pom(pom_content)

    try:
        dependencies = extract_direct_dependencies(pom_path)

        passed = len(dependencies) == expected_count

        if passed and validator:
            passed = validator(dependencies)

        status = "PASS" if passed else "FAIL"
        print(f"[{status}] {test_name}")

        if not passed:
            print("  Expected dependency count:", expected_count)
            print("  Actual dependency count:", len(dependencies))
            print("  Extracted:", dependencies)

        return passed

    except Exception as error:
        print(f"[FAIL] {test_name}")
        print("  Error:", error)
        return False

    finally:
        pom_path.unlink(missing_ok=True)


def run_invalid_xml_test():
    """Verify malformed XML is rejected."""
    pom_path = create_test_pom("<project><dependencies>")

    try:
        extract_direct_dependencies(pom_path)
        print("[FAIL] Invalid XML rejection")
        return False

    except Exception:
        print("[PASS] Invalid XML rejection")
        return True

    finally:
        pom_path.unlink(missing_ok=True)


def main():
    print("=" * 55)
    print("DEPGUARD MAVEN POM PARSER TESTS")
    print("=" * 55)

    results = []

    # Test 1: Multiple direct dependencies
    multiple_dependencies = f"""
    <project xmlns="{MAVEN_NAMESPACE}">
        <modelVersion>4.0.0</modelVersion>
        <dependencies>
            <dependency>
                <groupId>org.apache.commons</groupId>
                <artifactId>commons-lang3</artifactId>
                <version>3.17.0</version>
            </dependency>
            <dependency>
                <groupId>junit</groupId>
                <artifactId>junit</artifactId>
                <version>4.13.2</version>
                <scope>test</scope>
            </dependency>
        </dependencies>
    </project>
    """

    results.append(
        run_test(
            "Multiple direct dependencies",
            multiple_dependencies,
            2,
            lambda deps: (
                deps[0]["artifact_id"] == "commons-lang3"
                and deps[1]["artifact_id"] == "junit"
                and deps[1]["scope"] == "test"
            ),
        )
    )

    # Test 2: Namespace-free POM
    namespace_free_pom = """
    <project>
        <modelVersion>4.0.0</modelVersion>
        <dependencies>
            <dependency>
                <groupId>org.apache.commons</groupId>
                <artifactId>commons-lang3</artifactId>
                <version>3.17.0</version>
            </dependency>
        </dependencies>
    </project>
    """

    results.append(
        run_test(
            "Namespace-free POM",
            namespace_free_pom,
            1,
            lambda deps: (
                deps[0]["group_id"] == "org.apache.commons"
                and deps[0]["artifact_id"] == "commons-lang3"
                and deps[0]["version"] == "3.17.0"
            ),
        )
    )

    # Test 3: Property-based version
    property_pom = f"""
    <project xmlns="{MAVEN_NAMESPACE}">
        <modelVersion>4.0.0</modelVersion>
        <properties>
            <commons.version>3.17.0</commons.version>
        </properties>
        <dependencies>
            <dependency>
                <groupId>org.apache.commons</groupId>
                <artifactId>commons-lang3</artifactId>
                <version>${{commons.version}}</version>
            </dependency>
        </dependencies>
    </project>
    """

    results.append(
        run_test(
            "Property-based version",
            property_pom,
            1,
            lambda deps: (
                deps[0]["version"] == "3.17.0"
                and deps[0]["property_resolution_incomplete"] is False
            ),
        )
    )

    # Test 4: Dependency without explicit version
    missing_version_pom = f"""
    <project xmlns="{MAVEN_NAMESPACE}">
        <modelVersion>4.0.0</modelVersion>
        <dependencies>
            <dependency>
                <groupId>org.slf4j</groupId>
                <artifactId>slf4j-api</artifactId>
            </dependency>
        </dependencies>
    </project>
    """

    results.append(
        run_test(
            "Dependency without explicit version",
            missing_version_pom,
            1,
            lambda deps: deps[0]["version"] is None,
        )
    )

    # Test 5: POM without dependencies
    empty_pom = f"""
    <project xmlns="{MAVEN_NAMESPACE}">
        <modelVersion>4.0.0</modelVersion>
        <groupId>com.depguard</groupId>
        <artifactId>empty-project</artifactId>
        <version>1.0.0</version>
    </project>
    """

    results.append(
        run_test(
            "POM without dependencies",
            empty_pom,
            0,
        )
    )

    # Test 6: Invalid XML
    results.append(run_invalid_xml_test())

    # Test 7: Unsupported XML root
    unsupported_pom = f"""
    <dependencies xmlns="{MAVEN_NAMESPACE}">
        <dependency>
            <groupId>org.slf4j</groupId>
            <artifactId>slf4j-api</artifactId>
            <version>2.0.0</version>
        </dependency>
    </dependencies>
    """

    unsupported_path = create_test_pom(unsupported_pom)

    try:
        extract_direct_dependencies(unsupported_path)
        print("[FAIL] Unsupported XML root rejection")
        results.append(False)

    except ValueError:
        print("[PASS] Unsupported XML root rejection")
        results.append(True)

    finally:
        unsupported_path.unlink(missing_ok=True)

    # Test summary
    passed = sum(results)
    total = len(results)

    print("=" * 55)
    print(f"RESULT: {passed}/{total} tests passed")
    print("=" * 55)

    if passed != total:
        sys.exit(1)


if __name__ == "__main__":
    main()
