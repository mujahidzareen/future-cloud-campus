"""Recover the optional Urdu Qaida from its official publisher.

The original Drive download no longer matches the retained source snapshot.
Keep all other supplied files unchanged. Validate the publisher PDF before
recording its current edition and hash in the live website manifest.
"""
import hashlib
import io
import json
import os
from pathlib import Path
import time
import urllib.request
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
path = ROOT / 'resource_manifest.json'
manifest = json.loads(path.read_text(encoding='utf-8'))
resource = next(r for r in manifest['resources'] if r['id'] == '1fUNIrrCtw_5h7MuesADhxY35NaHOQF7J')
original_sha = 'a15e9e0467d84f2a45ae282cfb236019f6a9fef99ea6ceee63d3a0b7e5b095bf'
if resource['sha256'] != original_sha:
    print('Publisher edition is already recorded; retained checksum will be verified.')
    raise SystemExit(0)
url = 'https://data2.dawateislami.net/Data/Books/Download/ur/pdf/2010/526-1.pdf?fn=madani-qaida'
for attempt in range(4):
    try:
        with urllib.request.urlopen(url, timeout=60) as response:
            data = response.read(60_000_001)
        if not data.startswith(b'%PDF-') or len(data) > 60_000_000:
            raise ValueError('Publisher did not return a complete PDF')
        reader = PdfReader(io.BytesIO(data))
        pages = len(reader.pages)
        if pages not in (54, 55):
            raise ValueError(f'Expected 54 pages plus optional cover; got {pages}')
        break
    except Exception:
        if attempt == 3:
            raise
        time.sleep(5 * (attempt + 1))
sha = hashlib.sha256(data).hexdigest()
if sha == original_sha:
    print('Official publisher copy matches the exact retained original.')
else:
    resource['previous_sha256'] = original_sha
    resource['title'] = 'Madani Qaida — Urdu (publisher edition)'
    resource['publisher_page'] = 'https://www.dawateislami.net/bookslibrary/ur/madani-qaida'
    resource['source_note'] = 'Official publisher edition; original Drive download no longer matched the retained snapshot.'
resource.update(sha256=sha, bytes=len(data), asset='assets/fcc-library/files/' + sha[:24] + '.pdf', download_url=url, pages=pages)
directory = Path(os.environ['RUNNER_TEMP']) / 'fcc-resource-downloads'
directory.mkdir(exist_ok=True)
(directory / Path(resource['asset']).name).write_bytes(data)
path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
print(f'Validated optional Urdu Qaida: {pages} pages, {len(data)} bytes, SHA-256 {sha}')
