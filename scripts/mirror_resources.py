"""Mirror the approved public resource collection to a GitHub asset branch.

Only exact originals matching the retained SHA-256 manifest are published.
Large files are split into lossless chunks below GitHub's per-file limit.
The website joins those bytes in its own reader; visitors never use Drive.
"""
import concurrent.futures
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import gdown
from resource_delivery import RESOURCE_BRANCH, parts

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = json.loads((ROOT / 'resource_manifest.json').read_text())
UNIQUE = {r['sha256']: r for r in MANIFEST['resources']}
TEMP = Path(os.environ['RUNNER_TEMP']) / 'fcc-resource-downloads'
STORE = Path(os.environ['RUNNER_TEMP']) / 'fcc-resource-store'
TEMP.mkdir(exist_ok=True)

def git(*args, cwd=ROOT, capture=False):
    return subprocess.run(['git', *args], cwd=cwd, check=True,
                          text=True, stdout=subprocess.PIPE if capture else None).stdout

def existing(r):
    digest = hashlib.sha256()
    for part in parts(r):
        path = STORE / part['path']
        if not path.is_file() or path.stat().st_size != part['bytes']:
            return False
        with path.open('rb') as f:
            for block in iter(lambda: f.read(1024 * 1024), b''):
                digest.update(block)
    return digest.hexdigest() == r['sha256']

def download(r):
    if existing(r):
        return r, None
    output = TEMP / Path(r['asset']).name
    if output.is_file() and output.stat().st_size == r['bytes']:
        with output.open('rb') as f:
            if hashlib.file_digest(f, 'sha256').hexdigest() == r['sha256']:
                return r, output
    for attempt in range(4):
        try:
            output.unlink(missing_ok=True)
            source = {'url': r['download_url']} if r.get('download_url') else {'id': r['id']}
            result = gdown.download(**source, output=str(output), quiet=True,
                                    use_cookies=False, timeout=(15, 60))
            if not result or output.stat().st_size != r['bytes']:
                raise ValueError('Resource size differs from the approved manifest')
            digest = hashlib.file_digest(output.open('rb'), 'sha256').hexdigest()
            if digest != r['sha256']:
                raise ValueError('Resource checksum differs from the approved manifest')
            return r, output
        except Exception as exc:
            print(f"Retry {attempt + 1}/4: {r['title']} ({type(exc).__name__})", flush=True)
            if attempt == 3:
                raise RuntimeError(f"Could not verify resource: {r['title']}") from None
            time.sleep(3 * (attempt + 1))

def publish_batch():
    if not git('status', '--porcelain', cwd=STORE, capture=True).strip():
        return
    git('-c', 'user.name=github-actions[bot]', '-c',
        'user.email=41898282+github-actions[bot]@users.noreply.github.com',
        'commit', '-m', 'Host verified FCC learning resources', cwd=STORE)
    # Bounded batches keep every push comfortably below GitHub's push-size limit.
    git('-c', 'core.compression=1', 'push', 'origin',
        f'HEAD:refs/heads/{RESOURCE_BRANCH}', cwd=STORE)

def main():
    remote = git('ls-remote', '--heads', 'origin', RESOURCE_BRANCH, capture=True).strip()
    if remote:
        git('fetch', '--depth=1', 'origin', RESOURCE_BRANCH)
        git('worktree', 'add', '--detach', str(STORE), 'FETCH_HEAD')
    else:
        git('worktree', 'add', '--detach', str(STORE), 'HEAD')
        git('checkout', '--orphan', RESOURCE_BRANCH, cwd=STORE)
        git('rm', '-rf', '.', cwd=STORE)
    (STORE / 'files').mkdir(exist_ok=True)
    pending_bytes = 0
    failures = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        futures = [pool.submit(download, r) for r in UNIQUE.values()]
        for n, future in enumerate(concurrent.futures.as_completed(futures), 1):
            try:
                r, local = future.result()
            except Exception as exc:
                failures.append(str(exc))
                print(f'Resource import error: {exc}', flush=True)
                continue
            if local:
                with local.open('rb') as source:
                    for part in parts(r):
                        dest = STORE / part['path']
                        with dest.open('wb') as out:
                            remaining = part['bytes']
                            while remaining:
                                block = source.read(min(1024 * 1024, remaining))
                                if not block:
                                    raise ValueError('Unexpected end of verified resource')
                                out.write(block)
                                remaining -= len(block)
                        git('add', '--', part['path'], cwd=STORE)
                local.unlink()
                pending_bytes += r['bytes']
            if pending_bytes >= 180_000_000:
                publish_batch()
                pending_bytes = 0
            print(f'Verified {n}/{len(UNIQUE)}: {r["title"]}', flush=True)
    publish_batch()
    if failures:
        raise RuntimeError('Some resources could not be verified: ' + '; '.join(failures))
    for r in UNIQUE.values():
        if not existing(r):
            raise RuntimeError(f'Missing or incomplete hosted resource: {r["title"]}')
    (STORE / 'README.md').write_text(
        '# FCC resource originals\n\n'
        'Original learning resources for the Future Cloud Campus website.\n'
        'Large originals are stored as lossless chunks and reassembled by the website reader.\n'
        'Source hashes, attribution and provenance are retained in main/resource_manifest.json.\n')
    (STORE / 'verified-library.json').write_text(json.dumps({
        'logical_resources': len(MANIFEST['resources']),
        'unique_files': len(UNIQUE),
        'bytes': sum(r['bytes'] for r in UNIQUE.values()),
        'files': {r['sha256']: parts(r) for r in UNIQUE.values()},
    }, indent=2))
    git('add', '--', 'README.md', 'verified-library.json', cwd=STORE)
    publish_batch()
    print(f'All {len(UNIQUE)} originals hosted and verified.', flush=True)

if __name__ == '__main__':
    main()
