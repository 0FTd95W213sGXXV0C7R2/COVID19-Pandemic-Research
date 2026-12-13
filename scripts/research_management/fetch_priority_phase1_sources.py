"""Restore only the official workbook inputs listed by the phase 1 manifest."""
import argparse
import json
from pathlib import Path
import shutil
from urllib.request import urlopen

from validate_priority_phase1 import sha, source_path


def fetch(manifest, cache):
    cache.mkdir(parents=True, exist_ok=True)
    for url, expected in sorted(manifest['sources'].items()):
        path = source_path(cache, url)
        if path.exists():
            if sha(path) != expected:
                raise ValueError(f'Existing source changed: {path.name}')
            continue
        interim = path.with_suffix(path.suffix + '.part')
        with urlopen(url, timeout=60) as response, interim.open('wb') as handle:
            shutil.copyfileobj(response, handle)
        if sha(interim) != expected:
            raise ValueError(f'Download differs from original SHA-256: {path.name}')
        interim.rename(path)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest', type=Path)
    parser.add_argument('cache', type=Path)
    arguments = parser.parse_args()
    fetch(json.loads(arguments.manifest.read_text(encoding='utf-8')), arguments.cache)
