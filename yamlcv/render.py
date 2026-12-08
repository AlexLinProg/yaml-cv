from pathlib import Path

from jinja2 import Environment, PackageLoader, select_autoescape

from .loader import ResumeError

THEMES_DIR = Path(__file__).parent / "themes"
DEFAULT_THEME = "classic"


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
    template = env.get_template("resume.html")
    return template.render(**data, css=load_css(theme), theme=theme)
