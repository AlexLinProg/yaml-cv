import argparse

from . import __version__


def main(argv=None):
    parser = argparse.ArgumentParser(prog="yamlcv", description="Build a resume from a YAML file")
    parser.add_argument("--version", action="version", version=f"yamlcv {__version__}")
    parser.parse_args(argv)
    parser.print_help()
    return 0
