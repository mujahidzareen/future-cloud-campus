"""Check published resource routing, completeness and protected hero."""
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import sys
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from resource_delivery import CHUNK_BYTES, public_index

manifest = json.loads((ROOT / 'resource_manifest.json').read_text())
index = json.loads((ROOT / 'docs/assets/resource-index.json').read_text())
assert index == public_index(manifest['resources'])
assert len(index) == len({r['sha256'] for r in manifest['resources']}) == 643

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
    def handle_starttag(self, tag, attributes):
        if tag == 'a':
            self.links.append(dict(attributes))

resource_links = 0
for path in (ROOT / 'docs').rglob('*.html'):
    source = path.read_text()
    assert 'drive.google.com' not in source, f'Drive link remains: {path}'
    assert 'docs.google.com' not in source, f'Drive link remains: {path}'
    parser = Links()
    parser.feed(source)
    for a in parser.links:
        href = a.get('href', '')
        if '/resource-viewer/?' in href:
            file = parse_qs(urlsplit(href).query)['file'][0]
            assert file in index, f'Unknown resource in {path}'
            assert a.get('target') == '_blank', f'Resource does not open new tab: {path}'
            assert 'noopener' in a.get('rel', ''), f'New tab missing protection: {path}'
            resource_links += 1
        if href and not urlsplit(href).scheme and not href.startswith(('#', '//')):
            target = (path.parent / urlsplit(href).path).resolve()
            if target.is_dir():
                target /= 'index.html'
            assert target.is_file(), f'Broken website link: {path}: {href}'

assert resource_links >= len(manifest['resources']) * 2
for r in index.values():
    assert sum(p['bytes'] for p in r['parts']) == r['bytes']
    assert all(0 < p['bytes'] <= CHUNK_BYTES for p in r['parts'])
    assert all(p['url'].startswith(('https://raw.githubusercontent.com/mujahidzareen/future-cloud-campus/fcc-resource-assets/files/','https://raw.githubusercontent.com/mujahidzareen/future-cloud-campus/fcc-resource-assets/delivery/')) for p in r['parts'])

# Retain the exact approved home hero body, independent of cache-busting URLs.
home = (ROOT / 'docs/index.html').read_text()
start = home.index('<section', home.index('<main'))
end = home.index('</section>', start) + len('</section>')
hero = home[start:end]
assert hashlib.sha256(hero.encode()).hexdigest() == '92150cd32f063b04ec896800f7b22142921bf3242a7671bfaef45648f125e58c', 'Approved home hero changed'
print(f'PASS: {len(index)} original files, {resource_links} new-tab resource links, no Drive links, no broken site links, approved hero preserved.')
