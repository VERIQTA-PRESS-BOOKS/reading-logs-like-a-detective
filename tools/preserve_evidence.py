#!/usr/bin/env python3
"""Create a fresh working copy and a non-overwriting SHA-256 baseline.

Run from the directory in which later sha256sum -c will be invoked.
This local baseline detects changes after acquisition; keep it independently.
"""
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import sys


def preserve(source, working, manifest):
    source, working, manifest = map(Path, (source, working, manifest))
    if source.is_symlink() or not source.exists():
        raise ValueError('source must be an existing regular file or directory, not a symlink')
    if not (source.is_file() or source.is_dir()):
        raise ValueError('source must be a regular file or directory')
    src_abs = source.resolve()
    work_abs = working.resolve()
    man_abs = manifest.resolve()
    if src_abs == work_abs or (source.is_dir() and src_abs in work_abs.parents):
        raise ValueError('working directory must be outside the source')
    if man_abs == src_abs or (source.is_dir() and src_abs in man_abs.parents):
        raise ValueError('manifest must be outside the source')
    if not working.parent.is_dir() or not manifest.parent.is_dir():
        raise ValueError('working and manifest parent directories must already exist')
    files = [source] if source.is_file() else sorted(source.rglob('*'))
    if any(f.is_symlink() for f in files):
        raise ValueError('symbolic links are not supported; examine the source first')
    files = [f for f in files if f.is_file()]
    if not files:
        raise ValueError('source contains no regular files')
    for f in files:
        if '\n' in str(f) or '\r' in str(f) or '\\' in str(f):
            raise ValueError('source names containing newline or backslash are unsupported')
    working.mkdir(mode=0o700)  # atomic collision check; never reuse an existing workspace
    try:
        descriptor = os.open(manifest, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except BaseException:
        working.rmdir()  # created by this run and still empty
        raise
    try:
        with os.fdopen(descriptor, 'w', encoding='utf-8', newline='\n') as output:
            for src in files:
                rel = Path(src.name) if source.is_file() else src.relative_to(source)
                dest = working / rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                digest = hashlib.sha256()
                with src.open('rb') as inp, dest.open('xb') as out:
                    while True:
                        chunk = inp.read(1024 * 1024)
                        if not chunk:
                            break
                        digest.update(chunk)
                        out.write(chunk)
                output.write(f'{digest.hexdigest()}  {src}\n')
        print(f'Preserved {len(files)} file(s); working copy: {working}; baseline: {manifest}')
        print('Retain the baseline independently under controlled custody; local hashes alone do not prove origin.')
    except BaseException:
        # Do not remove or reuse a partially created case: preserve it for inspection.
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source')
    parser.add_argument('working')
    parser.add_argument('manifest')
    args = parser.parse_args()
    try:
        preserve(args.source, args.working, args.manifest)
    except (OSError, ValueError) as exc:
        print(f'Preservation stopped: {exc}', file=sys.stderr)
        return 1
    return 0

if __name__ == '__main__':
    sys.exit(main())
