"""`neuro push <path>` / `neuro pull <path>`: sync data and runs with R2."""

import argparse
from pathlib import Path

from neuro import storage


def main() -> None:
    parser = argparse.ArgumentParser(prog="neuro", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name, help_ in (("push", "upload to R2"), ("pull", "download from R2")):
        cmd = sub.add_parser(name, help=help_)
        cmd.add_argument("path", type=Path, help="e.g. runs/hello-bids or data/derived/...")
    args = parser.parse_args()

    if args.command == "push":
        sent = storage.push(args.path)
        print(f"pushed {len(sent)} file(s)")
    else:
        written = storage.pull(args.path)
        print(f"pulled {len(written)} file(s)")
