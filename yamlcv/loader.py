import datetime
from pathlib import Path

import yaml


class ResumeError(Exception):
    pass


LIST_SECTIONS = ["links", "experience", "education", "skills", "projects", "languages"]

# fields that every item of a section must have
REQUIRED_ITEM_FIELDS = {
    "links": ["url"],
    "experience": ["role", "company"],
    "education": ["school"],
    "skills": ["items"],
    "projects": ["name"],
    "languages": ["name"],
}


def load_resume(path):
    path = Path(path)
    if not path.exists():
        raise ResumeError(f"file not found: {path}")
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as e:
        raise ResumeError(f"bad YAML in {path}:\n{e}") from None
    return validate(data)


def validate(data):
    if not isinstance(data, dict):
        raise ResumeError("resume must be a YAML mapping (key: value)")
    if not data.get("name"):
        raise ResumeError("field 'name' is required")

    for section in LIST_SECTIONS:
        items = data.get(section)
        if items is None:
            data[section] = []
            continue
        if not isinstance(items, list):
            raise ResumeError(f"'{section}' must be a list")
        for i, item in enumerate(items, 1):
            if not isinstance(item, dict):
                raise ResumeError(f"{section} #{i}: must be a mapping")
            for field in REQUIRED_ITEM_FIELDS[section]:
                if not item.get(field):
                    raise ResumeError(f"{section} #{i}: field '{field}' is required")
            for key in ("start", "end"):
                if key in item and item[key] is not None:
                    item[key] = _date_to_str(item[key])
    return data


def _date_to_str(value):
    # yaml turns 2021 into int and 2021-09-01 into date, keep all as text
    if isinstance(value, (datetime.date, datetime.datetime)):
        return value.strftime("%Y-%m")
    return str(value)
