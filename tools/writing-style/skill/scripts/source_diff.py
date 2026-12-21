#!/usr/bin/env python3
"""Compare source and revised text for changed numbers, units, negations, hedges, and citations."""

import argparse
import collections
import re
import sys
from pathlib import Path

UNITS = r"(?:%|pp|°C|C|cm|mm|m|km|ms|s|min|h|GB|MB|GiB|MiB)"
NUM_RE = re.compile(
    rf"(?<![\w.])[-−+]?(?:\d+(?:[.,]\d+)?|\.\d+)(?:\s?{UNITS}(?!\w))?"
)
CITE_RE = re.compile(r"@[A-Za-z0-9_][A-Za-z0-9_.:-]*")
NEG_RE = re.compile(r"\b(?:not|never|no|none|without|cannot|neither|nor)\b", re.I)
HEDGE_RE = re.compile(
    r"\b(?:might|could|suggests?|appears?|likely|planned|proposed|preliminary)\b"
    r"|\bmay\b"
    r"|(?<!\d\s)\bMay\b(?!\s+\d{1,4}\b)"
)


def normalize_num(token):
    cleaned = re.sub(r"\s+", "", token.replace("\u2212", "-").strip())
    return re.sub(r"^([-+]?)\.", r"\g<1>0.", cleaned)


def extract_counts(text):
    nums = [normalize_num(m.group(0)) for m in NUM_RE.finditer(text)]
    cites = [m.group(0).rstrip(".,;:") for m in CITE_RE.finditer(text)]
    return {
        "numbers": collections.Counter(nums),
        "citations": collections.Counter(cites),
        "negations": collections.Counter(w.lower() for w in NEG_RE.findall(text)),
        "hedges": collections.Counter(w.lower() for w in HEDGE_RE.findall(text)),
    }


def diff_counters(src, rev):
    removed = src - rev
    added = rev - src
    return dict(removed), dict(added)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Original source file")
    parser.add_argument("revised", type=Path, help="Revised file")
    parser.add_argument("--fail-on-drift", action="store_true", help="Exit 1 if numbers or citations changed")
    args = parser.parse_args()

    src = extract_counts(args.source.read_text(encoding="utf-8"))
    rev = extract_counts(args.revised.read_text(encoding="utf-8"))

    drift = False
    for key in ("numbers", "citations", "negations", "hedges"):
        rem, add = diff_counters(src[key], rev[key])
        if rem or add:
            print(f"[{key}]")
            if rem:
                print("  removed:", ", ".join(f"{k} (x{v})" for k, v in sorted(rem.items())[:25]))
            if add:
                print("  added:  ", ", ".join(f"{k} (x{v})" for k, v in sorted(add.items())[:25]))
            if key in ("numbers", "citations"):
                drift = True
    if not drift:
        print("Numbers and citations match source.")
    return 1 if (args.fail_on_drift and drift) else 0


if __name__ == "__main__":
    sys.exit(main())
