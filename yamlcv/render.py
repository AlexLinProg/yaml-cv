import re
from pathlib import Path

from jinja2 import Environment, PackageLoader, select_autoescape

from .loader import ResumeError

THEMES_DIR = Path(__file__).parent / "themes"
DEFAULT_THEME = "classic"


MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def format_date(value):
    """2023-03 -> Mar 2023, present -> Present, anything else stays as is"""
    if not value:
        return ""
    text = str(value).strip()
    if text.lower() in ("present", "now", "current"):
        return "Present"
    m = re.fullmatch(r"(\d{4})-(\d{1,2})(-\d{1,2})?", text)
    if m and 1 <= int(m.group(2)) <= 12:
        return f"{MONTHS[int(m.group(2)) - 1]} {m.group(1)}"
    return text


def list_themes():
    return sorted(p.name for p in THEMES_DIR.iterdir() if (p / "style.css").exists())


def load_css(theme=DEFAULT_THEME):
    css = THEMES_DIR / theme / "style.css"
    if not css.exists():
        raise ResumeError(f"unknown theme '{theme}', try one of: {', '.join(list_themes())}")
    return css.read_text(encoding="utf-8")


def render_html(data, theme=DEFAULT_THEME):
    env = Environment(
        loader=PackageLoader("yamlcv", "templates"),
        autoescape=select_autoescape(["html"]),
        trim_blocks=True,
        lstrip_blocks=True,
    )
    env.filters["date"] = format_date
    template = env.get_template("resume.html")
    return template.render(**data, css=load_css(theme), theme=theme)
