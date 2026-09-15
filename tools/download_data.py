"""Download, checksum, and reassemble the byte-preserving public data assets."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import time
import urllib.request

ROOT = Path(__file__).resolve().parents[1]

def digest(path):
    value = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(8*1024*1024), b''):
            value.update(chunk)
    return value.hexdigest()

def valid(path, info):
    return path.is_file() and path.stat().st_size == info['bytes'] and digest(path) == info['sha256']

def safe_path(root, relative):
    path = (root / relative).resolve()
    if not path.is_relative_to(root.resolve()):
        raise ValueError('Manifest path escapes destination: ' + relative)
    return path

def download(part, folder):
    target = safe_path(folder, part['name'])
    if valid(target, part):
        return target
    if target.exists():
        raise ValueError('Existing asset does not match checksum: ' + str(target))
    temporary = target.with_name(target.name + '.download')
    for attempt in range(1, 4):
        try:
            request = urllib.request.Request(part['url'], headers={'User-Agent':'acdc-paper-data-download'})
            with urllib.request.urlopen(request, timeout=120) as response, temporary.open('wb') as out:
                shutil.copyfileobj(response, out, 8*1024*1024)
            if not valid(temporary, part):
                raise ValueError('Asset checksum mismatch: ' + part['name'])
            temporary.replace(target)
            return target
        except Exception:
            if attempt == 3:
                raise
            time.sleep(3 * attempt)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--only', choices=['ieee39','ieee300'])
    parser.add_argument('--list', action='store_true')
    parser.add_argument('--assemble-only', action='store_true')
    parser.add_argument('--assets-dir', type=Path, default=ROOT/'.download-cache')
    args = parser.parse_args()
    manifest = json.loads((ROOT/'manifests/release_assets.json').read_text(encoding='utf-8'))
    selected = [f for f in manifest['files'] if not args.only or '/'+args.only+'/' in f['path']]
    if args.list:
        for item in selected:
            print(f"{item['bytes']/2**30:.3f} GiB  {item['path']}  ({len(item['parts'])} parts)")
        return
    args.assets_dir.mkdir(parents=True, exist_ok=True)
    for item in selected:
        output = safe_path(ROOT, item['path'])
        if valid(output, item):
            print('Already verified:', item['path'], flush=True)
            continue
        if output.exists():
            raise ValueError('Existing destination does not match checksum: ' + str(output))
        paths = []
        for part in item['parts']:
            print('Verifying/downloading:', part['name'], flush=True)
            if args.assemble_only:
                path = safe_path(args.assets_dir, part['name'])
                if not valid(path, part):
                    raise ValueError('Missing or corrupt asset: ' + str(path))
            else:
                path = download(part, args.assets_dir)
            paths.append(path)
        output.parent.mkdir(parents=True, exist_ok=True)
        temporary = output.with_name(output.name+'.download')
        hasher = hashlib.sha256()
        size = 0
        with temporary.open('wb') as out:
            for path in paths:
                with path.open('rb') as stream:
                    for chunk in iter(lambda: stream.read(8*1024*1024), b''):
                        out.write(chunk)
                        hasher.update(chunk)
                        size += len(chunk)
        if size != item['bytes'] or hasher.hexdigest() != item['sha256']:
            raise ValueError('Reassembled archive failed checksum: ' + item['path'])
        temporary.replace(output)
        print('Verified:', item['path'], flush=True)

if __name__ == '__main__':
    main()
