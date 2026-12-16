import pytest

from yamlcv.loader import ResumeError, load_resume, validate
from yamlcv.render import format_date, list_themes, render_html


@pytest.fixture
def example():
    return load_resume("examples/resume.yaml")


def test_builtin_themes():
    assert {"classic", "modern", "minimal"} <= set(list_themes())


@pytest.mark.parametrize("theme", ["classic", "modern", "minimal"])
def test_every_theme_renders(example, theme):
    html = render_html(example, theme=theme, base_dir="examples")
    assert "<h1 class=\"name\">Jane Doe</h1>" in html
    assert f"theme-{theme}" in html
    assert "@media print" in html
    assert "Acme Corp" in html and "tiny-queue" in html


def test_empty_sections_skipped():
    html = render_html(validate({"name": "Only Name"}))
    assert "Only Name" in html
    assert "Experience" not in html
    assert "Skills" not in html


def test_html_is_escaped():
    html = render_html(validate({"name": "<script>alert(1)</script>"}))
    assert "<script>" not in html
    assert "&lt;script&gt;" in html


def test_skills_as_text_or_list():
    data = validate({"name": "A", "skills": [{"group": "G", "items": ["a", "b"]}, {"group": "H", "items": "c and d"}]})
    html = render_html(data)
    assert "<dd>a, b</dd>" in html
    assert "<dd>c and d</dd>" in html


@pytest.mark.parametrize("value, expected", [
    ("2023-03", "Mar 2023"),
    ("2019-12-31", "Dec 2019"),
    ("2021", "2021"),
    ("present", "Present"),
    ("2020-13", "2020-13"),
    (None, ""),
])
def test_format_date(value, expected):
    assert format_date(value) == expected


def test_unknown_theme(example):
    with pytest.raises(ResumeError, match="unknown theme"):
        render_html(example, theme="no-such-theme")


def test_custom_theme_folder(tmp_path, example):
    theme = tmp_path / "mine"
    theme.mkdir()
    (theme / "style.css").write_text("body { color: hotpink; }", encoding="utf-8")
    html = render_html(example, theme=str(theme))
    assert "hotpink" in html


def test_custom_theme_template(tmp_path, example):
    theme = tmp_path / "mine"
    theme.mkdir()
    (theme / "style.css").write_text("", encoding="utf-8")
    (theme / "resume.html").write_text("<p>{{ name }} / {{ title }}</p>", encoding="utf-8")
    assert render_html(example, theme=str(theme)) == "<p>Jane Doe / Backend Developer</p>"


def test_photo_embedded(tmp_path):
    (tmp_path / "me.png").write_bytes(b"\x89PNG fake")
    html = render_html(validate({"name": "A", "photo": "me.png"}), base_dir=tmp_path)
    assert 'src="data:image/png;base64,' in html


def test_photo_url_kept():
    html = render_html(validate({"name": "A", "photo": "https://example.com/me.jpg"}))
    assert 'src="https://example.com/me.jpg"' in html


def test_photo_missing(tmp_path):
    with pytest.raises(ResumeError, match="photo not found"):
        render_html(validate({"name": "A", "photo": "nope.jpg"}), base_dir=tmp_path)
