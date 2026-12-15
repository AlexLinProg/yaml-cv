import os
from pathlib import Path

import pytest


@pytest.fixture(autouse=True)
def repo_root(monkeypatch):
    # tests use paths like examples/resume.yaml
    monkeypatch.chdir(Path(__file__).parent.parent)
    monkeypatch.delenv("YAMLCV_BROWSER", raising=False)
    yield os.getcwd()
