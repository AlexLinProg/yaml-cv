import shutil
import sys

import pytest

from yamlcv import pdf
from yamlcv.cli import main


def test_build_default_output(tmp_path, capsys):
    src = tmp_path / "cv.yaml"
    shutil.copy("examples/resume.yaml", src)
    assert main(["build", str(src)]) == 0
    assert "Jane Doe" in (tmp_path / "cv.html").read_text(encoding="utf-8")
    assert "saved" in capsys.readouterr().out


def test_build_with_theme_and_output(tmp_path):
    out = tmp_path / "out.html"
    assert main(["build", "examples/resume.yaml", "-t", "modern", "-o", str(out)]) == 0
    assert "theme-modern" in out.read_text(encoding="utf-8")


def test_theme_from_yaml(tmp_path):
    src = tmp_path / "cv.yaml"
    src.write_text("name: A\ntheme: minimal\n", encoding="utf-8")
    assert main(["build", str(src)]) == 0
    assert "theme-minimal" in (tmp_path / "cv.html").read_text(encoding="utf-8")


def test_error_goes_to_stderr(tmp_path, capsys):
    src = tmp_path / "cv.yaml"
    src.write_text("title: no name here\n", encoding="utf-8")
    assert main(["build", str(src)]) == 1
    assert "error: field 'name' is required" in capsys.readouterr().err


def test_themes_command(capsys):
    assert main(["themes"]) == 0
    assert "modern" in capsys.readouterr().out.split()


def test_init(tmp_path):
    target = tmp_path / "resume.yaml"
    assert main(["init", str(target)]) == 0
    assert main(["build", str(target)]) == 0
    # second time without --force must not overwrite
    target.write_text("name: Changed\n", encoding="utf-8")
    assert main(["init", str(target)]) == 1
    assert target.read_text(encoding="utf-8") == "name: Changed\n"
    assert main(["init", str(target), "--force"]) == 0
    assert "Your Name" in target.read_text(encoding="utf-8")


@pytest.fixture
def fake_browser(tmp_path, monkeypatch):
    script = tmp_path / "fake_chrome.py"
    script.write_text(
        "import sys\n"
        "for a in sys.argv[1:]:\n"
        "    if a.startswith('--print-to-pdf='):\n"
        "        open(a.split('=', 1)[1], 'w').write('%PDF-1.4 fake')\n",
        encoding="utf-8",
    )
    wrapper = tmp_path / "chrome"
    wrapper.write_text(f"#!/bin/sh\nexec {sys.executable} {script} \"$@\"\n", encoding="utf-8")
    wrapper.chmod(0o755)
    monkeypatch.setenv("YAMLCV_BROWSER", str(wrapper))
    return wrapper


@pytest.mark.skipif(sys.platform == "win32", reason="shell wrapper")
def test_build_pdf(tmp_path, fake_browser):
    out = tmp_path / "cv.html"
    assert main(["build", "examples/resume.yaml", "-o", str(out), "--pdf"]) == 0
    assert (tmp_path / "cv.pdf").read_text().startswith("%PDF")


def test_pdf_without_browser(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(pdf, "find_browser", lambda: None)
    out = tmp_path / "cv.html"
    assert main(["build", "examples/resume.yaml", "-o", str(out), "--pdf"]) == 1
    assert out.exists()
    assert "press Print" in capsys.readouterr().err
