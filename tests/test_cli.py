import subprocess
import sys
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


def test_the_search_library_sends_no_telemetry() -> None:
    """The setting must be there before ONNX Runtime loads, so a new process checks it."""
    code = (
        "import sys, os, pasalkerja; "
        "print(os.environ['ORT_DISABLE_TELEMETRY'], 'onnxruntime' in sys.modules)"
    )
    result = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
    assert result.stdout.split() == ["1", "False"]
