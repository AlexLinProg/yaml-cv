from pathlib import Path

import yaml


def load_resume(path):
    text = Path(path).read_text(encoding="utf-8")
    return yaml.safe_load(text)
