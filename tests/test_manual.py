"""Tests for the latex-manuals skill, with a real TeX Live and the real archive.

    uvx --with pytest-xdist pytest -n 4

They expect siunitx, pgf, and appendix to be installed. Each test has a cache and a project of its own.
"""

import importlib.util
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

SKILL = Path(__file__).resolve().parents[1] / "skills" / "latex-manuals"
SCRIPT = SKILL / "scripts" / "manual.py"
sys.dont_write_bytecode = True  # no __pycache__ in the skill folder


@pytest.fixture
def manual(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path / "cache"))
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "cache"))  # Windows
    project = tmp_path / "paper"
    project.mkdir()

    def run(*args, folder=project):
        folder.mkdir(exist_ok=True)
        done = subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            cwd=folder,
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            env={**os.environ, "PYTHONIOENCODING": "utf-8"},
        )
        assert "Traceback" not in done.stderr, done.stderr
        return done.returncode, done.stdout + done.stderr

    run.project = project
    return run


def first_file(output):
    return Path(re.search(r"^ +\d+ lines  (.+)$", output, re.MULTILINE)[1])


def pin(project, day):
    (project / ".texlive-snapshot").write_text(f"# comment\n{day}\n", encoding="utf-8")


def test_manual_is_searchable(manual):
    code, out = manual("siunitx")
    assert code == 0, out
    assert "as installed" in out
    assert "table-format" in first_file(out).read_text(encoding="utf-8")


def test_second_time_uses_the_cache(manual):
    _, first = manual("appendix")
    file = first_file(first)
    before = file.stat().st_mtime_ns
    _, second = manual("appendix")
    assert first == second
    assert file.stat().st_mtime_ns == before


def test_name_in_another_package(manual):
    code, out = manual("tikz")
    assert code == 0, out
    assert "part of pgf" in out


def test_unknown_package(manual):
    code, out = manual("no-such-package")
    assert code == 1
    assert "ctan.org/pkg/no-such-package" in out


@pytest.mark.parametrize(("day", "revision"), [("2026-12-05", 79461), ("2026-12-22", 81607)])
def test_pin_decides_the_version(manual, day, revision):
    """The package `appendix` changed between these two days."""
    pin(manual.project, day)
    code, out = manual("appendix", folder=manual.project / "sections")  # the pin is one folder up
    assert code == 0, out
    assert f"r{revision}, pinned to {day}" in out
    assert first_file(out).is_file()


def test_warns_when_another_version_is_installed(manual):
    outputs = []
    for day in ("2026-12-05", "2026-12-22"):
        pin(manual.project, day)
        outputs.append(manual("appendix")[1])
    assert any("! Installed is" in out for out in outputs)


def test_writes_a_pin(manual):
    code, out = manual("--pin", "2026-12-22")
    assert code == 0, out
    assert "installed packages match" in out
    assert "2026-12-22" in (manual.project / ".texlive-snapshot").read_text(encoding="utf-8")


@pytest.mark.parametrize("day", ["2026-13-40", "2035-01-01", "2025-06-01", "yesterday"])
def test_refuses_a_wrong_pin(manual, day):
    code, _ = manual("--pin", day)
    assert code == 1
    assert not (manual.project / ".texlive-snapshot").exists()


def test_check_needs_a_pin(manual):
    code, out = manual("--check")
    assert code == 1
    assert "No .texlive-snapshot" in out


def test_goes_back_in_time(manual, tmp_path):
    """Without a pin, an older installed version is found in the archive, not on the live server."""
    spec = importlib.util.spec_from_file_location("manual", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    tree = tmp_path / "tree"
    assert module.download("appendix", 79461, tree, None)
    assert list(tree.rglob("appendix.pdf"))


def test_skill_file():
    text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    front = text.split("---")[1]
    assert re.search(r"^name: latex-manuals$", front, re.MULTILINE)
    assert len(re.search(r"^description: (.+)$", front, re.MULTILINE)[1]) <= 1024
    assert {f.name for f in SKILL.rglob("*") if f.is_file()} == {"SKILL.md", "manual.py"}
