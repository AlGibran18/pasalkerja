import tomllib
from pathlib import Path

import pytest

from pasalkerja.cli import DISCLAIMER, main

ROOT = Path(__file__).parents[1]


def test_version_matches_the_project_file(capsys: pytest.CaptureFixture[str]) -> None:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    with pytest.raises(SystemExit) as stop:
        main(["--version"])
    assert stop.value.code == 0
    assert capsys.readouterr().out == f"pasalkerja {project['version']}\n"


def test_help_shows_the_disclaimer(capsys: pytest.CaptureFixture[str]) -> None:
    main([])
    assert DISCLAIMER in capsys.readouterr().out
