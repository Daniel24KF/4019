#!/usr/bin/env python3
"""Bound extraction based on 7z's technical listing; do not extract here."""
import subprocess
import sys

MAX_BYTES = 15 * 1024**3
MAX_FILES = 100000


def main():
    if len(sys.argv) != 2:
        raise SystemExit('Usage: check_archive_size.py ARCHIVE')
    result = subprocess.run(['7z', 'l', '-slt', '--', sys.argv[1]], stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, text=True, errors='replace')
    if result.returncode:
        raise SystemExit('Archive listing failed: ' + result.stderr[-1000:])
    # Only entries after the separator are file records, not archive metadata.
    parts = result.stdout.split('----------', 1)
    if len(parts) != 2:
        raise SystemExit('Could not parse archive listing; refusing to extract.')
    total = count = 0
    for line in parts[1].splitlines():
        if line.startswith('Size = '):
            try:
                total += int(line[7:])
            except ValueError:
                raise SystemExit('Invalid archive size; refusing to extract.')
            count += 1
            if total > MAX_BYTES or count > MAX_FILES:
                raise SystemExit('Archive exceeds extraction limits (15 GiB / 100000 entries).')
    if not count:
        raise SystemExit('No archive entries with sizes found; refusing to extract.')
    print('Archive listing: {} entries, {} uncompressed bytes.'.format(count, total))


if __name__ == '__main__':
    main()
