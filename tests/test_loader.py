import datetime

import pytest

from yamlcv.loader import ResumeError, load_resume, validate


def test_example_loads():
    data = load_resume("examples/resume.yaml")
    assert data["name"] == "Jane Doe"
    assert data["experience"][0]["company"] == "Acme Corp"


def test_name_required():
    with pytest.raises(ResumeError, match="name"):
        validate({"title": "dev"})


def test_not_a_mapping():
    with pytest.raises(ResumeError):
        validate(["a", "b"])


def test_missing_sections_become_empty():
    data = validate({"name": "A"})
    assert data["experience"] == []
    assert data["skills"] == []


def test_section_must_be_list():
    with pytest.raises(ResumeError, match="'skills' must be a list"):
        validate({"name": "A", "skills": "python"})


def test_item_field_required():
    with pytest.raises(ResumeError, match="experience #2: field 'company'"):
        validate({"name": "A", "experience": [{"role": "a", "company": "b"}, {"role": "c"}]})


def test_dates_become_text():
    data = validate({
        "name": "A",
        "education": [{"school": "S", "start": 2017, "end": datetime.date(2021, 6, 1)}],
    })
    assert data["education"][0]["start"] == "2017"
    assert data["education"][0]["end"] == "2021-06"


def test_missing_file(tmp_path):
    with pytest.raises(ResumeError, match="not found"):
        load_resume(tmp_path / "nope.yaml")


def test_bad_yaml(tmp_path):
    f = tmp_path / "bad.yaml"
    f.write_text("name: [oops", encoding="utf-8")
    with pytest.raises(ResumeError, match="bad YAML"):
        load_resume(f)
