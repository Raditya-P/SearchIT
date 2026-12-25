#!/usr/bin/env python3
"""Passive footprint of a company domain: published DNS and certificate logs.

Contacts a public DNS resolver and crt.sh only, never the domain's own hosts.

Usage:
    python3 footprint.py example.com           # Markdown block
    python3 footprint.py example.com --json    # Structured output

Exit codes: 0 report printed (parts that failed are named in it),
2 invalid domain or arguments.
"""

import argparse
import json
import sys
from pathlib import Path

if sys.version_info < (3, 12):
    raise SystemExit("footprint.py requires Python 3.12+")

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent.resolve()))

from lib import footprint


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="Passive footprint of a company domain (public records only).")
    parser.add_argument("domain", help="the company's domain, such as example.com")
    parser.add_argument("--json", action="store_true", help="print structured JSON instead of Markdown")
    args = parser.parse_args(argv)
    try:
        domain = footprint.normalize_domain(args.domain)
    except footprint.InvalidDomain as exc:
        print(f"footprint: invalid domain {ascii(args.domain[:100])}: {exc}", file=sys.stderr)
        return 2
    result = footprint.collect(domain)
    if args.json:
        print(json.dumps(footprint.to_dict(result), indent=2))
    else:
        print(footprint.render_markdown(result), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
