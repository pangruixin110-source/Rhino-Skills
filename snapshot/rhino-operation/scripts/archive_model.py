#!/usr/bin/env python3
"""Archive the uploaded Rhino model under Desktop/rhino建模文件/project."""
import argparse
import hashlib
import json
import shutil
from pathlib import Path


def sha256(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for data in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(data)
    return h.hexdigest()


def archive(source, project, base):
    source = source.expanduser().resolve(strict=True)
    if not source.is_file() or source.suffix.lower() != '.3dm':
        raise ValueError('Source must be an existing .3dm file')
    if not project.strip() or project in ('.', '..') or any(c in project for c in '/\\\0'):
        raise ValueError('Project must be a single non-empty folder name')
    directory = base.expanduser() / project
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / source.name
    expected = sha256(source)
    reused = target.exists()
    if reused:
        if not target.is_file() or sha256(target) != expected:
            raise FileExistsError('Different file exists; inspect revision before overwriting: ' + str(target))
    else:
        with source.open('rb') as inp, target.open('xb') as out:
            shutil.copyfileobj(inp, out, 1024 * 1024)
    if sha256(target) != expected:
        raise IOError('Archive checksum mismatch')
    return {'path': str(target), 'bytes': target.stat().st_size, 'sha256': expected, 'reused': reused}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source', type=Path, required=True)
    p.add_argument('--project', required=True)
    p.add_argument('--base', type=Path, default=Path.home() / 'Desktop' / 'rhino建模文件')
    args = p.parse_args()
    print(json.dumps(archive(args.source, args.project, args.base), ensure_ascii=False))


if __name__ == '__main__':
    main()
