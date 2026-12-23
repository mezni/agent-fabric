"""Architecture dependency boundary tests.

These tests verify that core and application packages do not
import infrastructure or API dependencies they shouldn't.
"""

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
CORE_ROOT = PROJECT_ROOT / "src" / "agent_fabric" / "core"
APP_ROOT = PROJECT_ROOT / "src" / "agent_fabric" / "application"
ADAPTERS_ROOT = PROJECT_ROOT / "src" / "agent_fabric" / "adapters"


FORBIDDEN_CORE_IMPORTS = (
    "fastapi",
    "sqlalchemy",
    "agent_fabric.api",
    "agent_fabric.adapters",
)


def test_core_does_not_import_infrastructure_or_api() -> None:
    """Core must not import infrastructure or API packages."""
    violations: list[str] = []

    for python_file in CORE_ROOT.rglob("*.py"):
        content = python_file.read_text(encoding="utf-8")

        for forbidden in FORBIDDEN_CORE_IMPORTS:
            # Check for "import X" or "from X" patterns
            import_pattern = f"import {forbidden}"
            from_pattern = f"from {forbidden}"

            if import_pattern in content or from_pattern in content:
                # Avoid false positives on comments or strings
                lines = content.split("\n")
                for line in lines:
                    stripped = line.strip()
                    if stripped and not stripped.startswith("#"):
                        if import_pattern in stripped or from_pattern in stripped:
                            violations.append(
                                f"{python_file.relative_to(PROJECT_ROOT)}: {forbidden}"
                            )
                            break

    assert not violations, "\n".join(violations)


FORBIDDEN_APP_IMPORTS = (
    "fastapi",
    "sqlalchemy",
    "agent_fabric.api",
    "agent_fabric.adapters",
)


def test_application_does_not_import_infrastructure_or_adapters() -> None:
    """Application must not import concrete adapters or FastAPI."""
    violations: list[str] = []

    for python_file in APP_ROOT.rglob("*.py"):
        content = python_file.read_text(encoding="utf-8")

        for forbidden in FORBIDDEN_APP_IMPORTS:
            import_pattern = f"import {forbidden}"
            from_pattern = f"from {forbidden}"

            if import_pattern in content or from_pattern in content:
                lines = content.split("\n")
                for line in lines:
                    stripped = line.strip()
                    if stripped and not stripped.startswith("#"):
                        if import_pattern in stripped or from_pattern in stripped:
                            violations.append(
                                f"{python_file.relative_to(PROJECT_ROOT)}: {forbidden}"
                            )
                            break

    assert not violations, "\n".join(violations)


def test_adapters_can_import_their_own_dependencies() -> None:
    """Adapters may import their own dependencies (this test just ensures they exist)."""
    # This is a placeholder - adapters should be able to import what they need
    # but shouldn't be imported by core or application
    adapter_files = list(ADAPTERS_ROOT.rglob("*.py"))
    assert len(adapter_files) > 0, "Expected to find adapter files"

