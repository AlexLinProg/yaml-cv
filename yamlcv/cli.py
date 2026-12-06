import argparse
import sys
from pathlib import Path

from . import __version__
from .loader import ResumeError, load_resume
from .render import render_html


def cmd_build(args):
    data = load_resume(args.file)
    out = Path(args.output) if args.output else Path(args.file).with_suffix(".html")
    out.write_text(render_html(data), encoding="utf-8")
    print(f"saved {out}")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(prog="yamlcv", description="Build a resume from a YAML file")
    parser.add_argument("--version", action="version", version=f"yamlcv {__version__}")
    sub = parser.add_subparsers(dest="command")

    build = sub.add_parser("build", help="build HTML from a YAML file")
    build.add_argument("file", help="path to resume.yaml")
    build.add_argument("-o", "--output", help="where to save HTML (default: next to the YAML)")
    build.set_defaults(func=cmd_build)

    args = parser.parse_args(argv)
    if not args.command:
        parser.print_help()
        return 0
    try:
        return args.func(args)
    except ResumeError as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
