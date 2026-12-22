#!/usr/bin/env python3
"""Summarize common/combined Apache or Nginx access logs."""
import argparse
from collections import Counter
from pathlib import Path
import re
import sys

PATTERN = re.compile(r'^(\S+) \S+ \S+ \[[^]]+\] "\S+ (\S+)(?: [^" ]+)?" (\d{3})(?:\s|$)')


def analyze(lines):
    ips, pages = Counter(), Counter()
    total = errors = malformed = 0
    for line in lines:
        match = PATTERN.match(line)
        if not match:
            malformed += 1
            continue
        ip, page, status = match.groups()
        total += 1
        errors += status == '404'
        ips[ip] += 1
        pages[page] += 1
    return total, errors, malformed, pages, ips


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('log', type=Path)
    parser.add_argument('--top', type=int, default=5)
    args = parser.parse_args()
    if args.top < 1:
        parser.error('--top must be positive')
    try:
        with args.log.open(encoding='utf-8', errors='replace') as stream:
            total, errors, malformed, pages, ips = analyze(stream)
    except OSError as exc:
        print(f'ERROR: {exc}', file=sys.stderr)
        return 2
    print(f'Valid requests: {total}\n404 responses: {errors}\nUnparsed lines: {malformed}')
    for title, counts in [('Most requested pages', pages), ('Top client IPs', ips)]:
        print(f'\n{title}:')
        for value, count in counts.most_common(args.top):
            print(f'  {count:>6}  {value}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
