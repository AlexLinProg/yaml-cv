from pathlib import Path

from jinja2 import Environment, PackageLoader, select_autoescape

THEMES_DIR = Path(__file__).parent / "themes"


def load_css(theme="classic"):
    return (THEMES_DIR / theme / "style.css").read_text(encoding="utf-8")


def render_html(data, theme="classic"):
    env = Environment(
        loader=PackageLoader("yamlcv", "templates"),
        autoescape=select_autoescape(["html"]),
        trim_blocks=True,
        lstrip_blocks=True,
    )
    template = env.get_template("resume.html")
    return template.render(**data, css=load_css(theme))
