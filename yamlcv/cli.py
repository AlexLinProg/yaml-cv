import argparse
import sys
from pathlib import Path

from . import __version__
from .loader import ResumeError, load_resume
from .pdf import html_to_pdf
from .render import DEFAULT_THEME, list_themes, render_html


def cmd_build(args):
    data = load_resume(args.file)
    out = Path(args.output) if args.output else Path(args.file).with_suffix(".html")
    theme = args.theme or data.get("theme") or DEFAULT_THEME
    html = render_html(data, theme=theme, base_dir=Path(args.file).parent)
    out.write_text(html, encoding="utf-8")
    print(f"saved {out}")
    if args.pdf:
        pdf = html_to_pdf(out, out.with_suffix(".pdf"))
        print(f"saved {pdf}")
    return 0


def cmd_init(args):
    out = Path(args.file)
    if out.exists() and not args.force:
        raise ResumeError(f"{out} already exists, use --force to overwrite")
    starter = Path(__file__).parent / "starter.yaml"
    out.write_text(starter.read_text(encoding="utf-8"), encoding="utf-8")
    print(f"created {out}, now edit it and run: yamlcv build {out}")
    return 0


def cmd_themes(args):
    for name in list_themes():
        print(name)
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(prog="yamlcv", description="Build a resume from a YAML file")
    parser.add_argument("--version", action="version", version=f"yamlcv {__version__}")
    sub = parser.add_subparsers(dest="command")

    init = sub.add_parser("init", help="create a starter resume.yaml")
    init.add_argument("file", nargs="?", default="resume.yaml")
    init.add_argument("-f", "--force", action="store_true", help="overwrite if the file exists")
    init.set_defaults(func=cmd_init)

    build = sub.add_parser("build", help="build HTML from a YAML file")
    build.add_argument("file", help="path to resume.yaml")
    build.add_argument("-o", "--output", help="where to save HTML (default: next to the YAML)")
    build.add_argument("-t", "--theme", help="theme name (see 'yamlcv themes')")
    build.add_argument("--pdf", action="store_true", help="also save PDF (needs Chrome or Chromium)")
    build.set_defaults(func=cmd_build)

    themes = sub.add_parser("themes", help="list built-in themes")
    themes.set_defaults(func=cmd_themes)

    args = parser.parse_args(argv)
    if not args.command:
        parser.print_help()
        return 0
    try:
        return args.func(args)
    except ResumeError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
