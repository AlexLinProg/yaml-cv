import argparse
import sys

from . import __version__
from .loader import ResumeError, load_resume


def cmd_build(args):
    data = load_resume(args.file)
    print(f"loaded resume of {data.get('name')}")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(prog="yamlcv", description="Build a resume from a YAML file")
    parser.add_argument("--version", action="version", version=f"yamlcv {__version__}")
    sub = parser.add_subparsers(dest="command")

    build = sub.add_parser("build", help="build HTML from a YAML file")
    build.add_argument("file", help="path to resume.yaml")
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
