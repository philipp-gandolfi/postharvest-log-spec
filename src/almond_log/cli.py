"""Command line: almond-log demo | check FILE.csv | payloads FILE.csv."""

from __future__ import annotations

import argparse
import json
from importlib import resources
from pathlib import Path

from almond_log import __version__
from almond_log.records import check, log_payload, read


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="almond-log")
    parser.add_argument("--version", action="version", version=f"almond-log {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("demo", help="check the bundled MODEL lots")
    c = sub.add_parser("check", help="check a CSV of lot events")
    c.add_argument("path", type=Path)
    c.add_argument("--kernel-limit", type=float, help="your kernel moisture limit, percent")
    p = sub.add_parser("payloads", help="print farmOS JSON:API log payloads for each event")
    p.add_argument("path", type=Path)
    args = parser.parse_args(argv)
    if args.command == "payloads":
        for e in read(args.path):
            print(json.dumps(log_payload(e, [], None)))
        return 0
    if args.command == "check":
        found = check(read(args.path), args.kernel_limit)
    else:
        with resources.as_file(
            resources.files("almond_log").joinpath("examples/model_lots.csv")
        ) as f:
            events = read(f)
        print("MODEL data: three invented lots; kernel limit 6.0 percent set for the demo only.")
        found = check(events, 6.0)
    for line in found:
        print(f"- {line}")
    print(f"{len(found)} findings")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
