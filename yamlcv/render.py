import base64
import mimetypes
import re
from pathlib import Path

from jinja2 import ChoiceLoader, Environment, FileSystemLoader, PackageLoader, select_autoescape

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


def photo_data_uri(photo, base_dir):
    """read the photo file and return it as data: uri, so html stays one file"""
    if not photo:
        return None
    if str(photo).startswith(("http://", "https://", "data:")):
        return photo
    path = Path(base_dir) / photo
    if not path.exists():
        raise ResumeError(f"photo not found: {path}")
    mime = mimetypes.guess_type(path.name)[0] or "image/jpeg"
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{encoded}"


def list_themes():
    return sorted(p.name for p in THEMES_DIR.iterdir() if (p / "style.css").exists())


def find_theme(theme=DEFAULT_THEME):
    """theme is a built-in name or a path to a folder with style.css"""
    path = Path(theme)
    if (len(path.parts) > 1 or theme.startswith(".")) and (path / "style.css").exists():
        return path
    if (THEMES_DIR / theme / "style.css").exists():
        return THEMES_DIR / theme
    raise ResumeError(f"unknown theme '{theme}', try one of: {', '.join(list_themes())} or a folder with style.css")


def render_html(data, theme=DEFAULT_THEME, base_dir="."):
    theme_dir = find_theme(theme)
    # a theme can bring its own resume.html, otherwise the default one is used
    env = Environment(
        loader=ChoiceLoader([FileSystemLoader(theme_dir), PackageLoader("yamlcv", "templates")]),
        autoescape=select_autoescape(["html"]),
        trim_blocks=True,
        lstrip_blocks=True,
    )
    env.filters["date"] = format_date
    template = env.get_template("resume.html")
    context = dict(
        data,
        photo=photo_data_uri(data.get("photo"), base_dir),
        css=(theme_dir / "style.css").read_text(encoding="utf-8"),
        theme=theme_dir.name,
    )
    return template.render(**context)
