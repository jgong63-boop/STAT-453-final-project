"""Download the public scIB pancreas file and verify it against Figshare metadata."""
import argparse
import hashlib
import json
from pathlib import Path
import urllib.request

ROOT = Path(__file__).resolve().parents[1]


def verify(path, manifest):
    if path.stat().st_size != manifest['size_bytes']:
        raise ValueError(f'File size mismatch: {path}')
    digest = hashlib.md5()
    with path.open('rb') as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b''):
            digest.update(block)
    if digest.hexdigest() != manifest['md5']:
        raise ValueError(f'MD5 mismatch: {path}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify-only', action='store_true')
    args = parser.parse_args()
    manifest = json.loads((ROOT / 'data/manifest.json').read_text())
    destination = ROOT / 'data' / manifest['filename']
    if destination.exists():
        verify(destination, manifest)
        print(f'Existing dataset verified: {destination}')
        return
    if args.verify_only:
        raise FileNotFoundError(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    partial = destination.with_suffix(destination.suffix + '.part')
    request = urllib.request.Request(manifest['download_url'], headers={'User-Agent': 'STAT453-project/1.0'})
    print(f'Downloading {manifest["size_bytes"] / 1e6:.1f} MB from Figshare...', flush=True)
    with urllib.request.urlopen(request, timeout=120) as response, partial.open('wb') as handle:
        downloaded = 0
        while True:
            block = response.read(4 * 1024 * 1024)
            if not block:
                break
            handle.write(block)
            downloaded += len(block)
            print(f'\r{downloaded / 1e6:.1f} MB', end='', flush=True)
    print()
    verify(partial, manifest)
    partial.replace(destination)
    print(f'Dataset downloaded and verified: {destination}')


if __name__ == '__main__':
    main()
