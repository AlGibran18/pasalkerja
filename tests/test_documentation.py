"""Keep the documentation in step with the repository."""

import re
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]
SKIPPED = ("git clone", "cd ", "uv run --env-file .env ")
READMES = ("README.md", "README.id.md")
DOCUMENTS = (
    *READMES,
    "CHANGELOG.md",
    "docs/PLAN.md",
    "docs/PROGRESS.md",
    "data/README.md",
    "docs/DATA_QUALITY.md",
    "docs/SEARCH.md",
    "docs/ANSWERS.md",
    "docs/SERVICE.md",
    "eval/README.md",
)


def read(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def commands(path: str) -> list[str]:
    blocks = re.findall(r"```bash\n(.*?)```", read(path), flags=re.DOTALL)
    return [line for block in blocks for line in block.splitlines() if line]


@pytest.mark.parametrize("path", DOCUMENTS)
def test_relative_links_exist(path: str) -> None:
    targets = re.findall(r"(?:\]\(|src=\"|href=\")([^)#\s\"]+)", read(path))
    local = [target for target in targets if "://" not in target]
    missing = [target for target in local if not (ROOT / path).parent.joinpath(target).exists()]
    assert not missing


def test_both_readmes_give_the_same_commands() -> None:
    assert commands("README.md") == commands("README.id.md")


def test_ci_runs_every_readme_command() -> None:
    """CI checks out the code itself, and it has no key for the commands that need .env."""
    workflow = [
        line.strip().removeprefix("- run: ")
        for line in read(".github/workflows/ci.yml").splitlines()
    ]
    steps = [line for line in commands("README.md") if not line.startswith(SKIPPED)]
    assert steps
    assert [step for step in steps if step not in workflow] == []


@pytest.mark.parametrize(
    ("path", "notice"),
    [("README.md", "not legal advice"), ("README.id.md", "bukan nasihat hukum")],
)
def test_readmes_carry_the_disclaimer(path: str, notice: str) -> None:
    assert notice in read(path)


def test_changelog_covers_the_current_version() -> None:
    version = tomllib.loads(read("pyproject.toml"))["project"]["version"]
    assert f"## {version}" in read("CHANGELOG.md")
