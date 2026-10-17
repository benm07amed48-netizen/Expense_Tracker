"""CLI entrypoint for the Expense Tracker app."""

import argparse
import pyfiglet

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        usage=pyfiglet.figlet_format("\nExpenses tracker"),
        description="Control your expenses the best way ppossible ")
    return parser


def main() -> int:
    build_parser().parse_args()
    return 0

