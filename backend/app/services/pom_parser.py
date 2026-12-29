
import re
from pathlib import Path

from defusedxml import ElementTree


MAVEN_NAMESPACE = "http://maven.apache.org/POM/4.0.0"


def get_child_text(element, tag):
    """Get text from a direct child XML element."""
    child = element.find(f"{{{MAVEN_NAMESPACE}}}{tag}")

    if child is None:
        return None

    value = child.text.strip() if child.text else None
    return value or None


def extract_properties(root):
    """Extract properties declared in the POM."""
    properties = {}

    properties_element = root.find(
        f"{{{MAVEN_NAMESPACE}}}properties"
    )

    if properties_element is None:
        return properties

    for property_element in properties_element:
        property_name = property_element.tag.rsplit("}", 1)[-1]
        property_value = (
            property_element.text.strip()
            if property_element.text
            else ""
        )

        properties[property_name] = property_value

    return properties


def resolve_property(value, properties, max_depth=10):
    """Resolve simple Maven property placeholders."""
    if not value:
        return value

    resolved = value

    for _ in range(max_depth):
        matches = re.findall(r"\$\{([^}]+)\}", resolved)

        if not matches:
            break

        changed = False

        for property_name in matches:
            replacement = properties.get(property_name)

            if replacement is not None:
                resolved = resolved.replace(
                    f"${{{property_name}}}",
                    replacement
                )
                changed = True

        if not changed:
            break

    unresolved = bool(re.search(r"\$\{[^}]+\}", resolved))

    return resolved, unresolved


def extract_direct_dependencies(pom_path):
    """
    Extract dependencies declared directly inside
    the Maven project's dependencies section.
    """
    pom_path = Path(pom_path)

    if not pom_path.is_file():
        raise FileNotFoundError("The pom.xml file was not found.")

    root = ElementTree.parse(str(pom_path)).getroot()

    namespace = ""
    if root.tag.startswith("{"):
        namespace = root.tag[1:].split("}", 1)[0]

    local_name = root.tag.rsplit("}", 1)[-1]

    if local_name != "project" or namespace not in (
        "",
        MAVEN_NAMESPACE,
    ):
        raise ValueError("Unsupported Maven POM XML.")

    properties = extract_properties(root)

    dependencies_element = root.find(
        f"{{{MAVEN_NAMESPACE}}}dependencies"
    )

    if dependencies_element is None:
        return []

    dependencies = []

    for dependency in dependencies_element.findall(
        f"{{{MAVEN_NAMESPACE}}}dependency"
    ):
        group_id = get_child_text(dependency, "groupId")
        artifact_id = get_child_text(dependency, "artifactId")
        raw_version = get_child_text(dependency, "version")

        if not group_id or not artifact_id:
            continue

        resolved_group, group_unresolved = resolve_property(
            group_id, properties
        )

        resolved_artifact, artifact_unresolved = resolve_property(
            artifact_id, properties
        )

        if raw_version:
            resolved_version, version_unresolved = resolve_property(
                raw_version, properties
            )
        else:
            resolved_version = None
            version_unresolved = False

        dependencies.append({
            "group_id": resolved_group,
            "artifact_id": resolved_artifact,
            "version": resolved_version,
            "version_raw": raw_version,
            "scope": get_child_text(dependency, "scope") or "compile",
            "classifier": get_child_text(dependency, "classifier"),
            "type": get_child_text(dependency, "type") or "jar",
            "optional": (
                get_child_text(dependency, "optional") or "false"
            ).lower() == "true",
            "property_resolution_incomplete": (
                group_unresolved
                or artifact_unresolved
                or version_unresolved
            ),
        })

    return dependencies
