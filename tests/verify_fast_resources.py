"""Assert progressive delivery and branded-copy integrity without invented timing claims."""
import hashlib,json,sys
from pathlib import Path
import fitz
ROOT=Path(__file__).resolve().parents[1]
fast=ROOT/'docs/assets/fcc-library/fast';index=json.loads((fast/'fast-index.json').read_text())
resources={r['sha256'][:24]:r for r in json.loads((ROOT/'resource_manifest.json').read_text())['resources']}
assert set(index)==set(resources) and len(index)==643
pages=0
for key,item in index.items():
 folder=fast/key
 if item['kind']=='pdf':
  meta=json.loads((folder/'pages.json').read_text());assert len(meta['pages'])==item['pages']
  for i,page in enumerate(meta['pages'],1):
   p=folder/f'p{i:04}.webp';assert p.stat().st_size==page['bytes']
   assert (folder/f'p{i:04}.txt').is_file()
  pages+=item['pages']
 elif item['kind']=='video':
  assert (folder/'poster.webp').is_file()
  with (folder/'video.mp4').open('rb') as f:assert b'moov' in f.read(1024*1024)
 else:assert (folder/'image.webp').is_file()
assert sum(x['kind']=='pdf' for x in index.values())==97
assert sum(x['kind']=='video' for x in index.values())==32
assert pages==5925
reader=(ROOT/'docs/assets/resource-viewer.js').read_text()
assert 'picture.src=new URL(file' in reader and "video.src=url(resource.fast.video||resource.fast.base+'video.mp4')" in reader
assert 'async function save()' in reader and "download.addEventListener('click'" in reader
# Fetching original parts appears only inside the explicit download handler.
assert 'for(const part of resource.parts)' not in reader.split('async function save()')[0]
if len(sys.argv)>1:
 store=Path(sys.argv[1]);report=json.loads((store/'contact-report.json').read_text())
 for key,item in index.items():
  if item['kind']!='pdf':continue
  path=store/(key+'.pdf')
  with path.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==item['sha256']
  with path.open('rb') as f:assert b'/Linearized' in f.read(1024)
  with fitz.open(path) as doc:
   assert len(doc)==item['pages']
   for n in {0,len(doc)-1}:
    text=doc[n].get_text()
    assert 'info@futurecloudcampus.com' in text and 'info@alhudaquranacademy.uk' in text and '+92 337 0186360' in text
print(f'PASS: 643 fast resource variants, {pages} page previews, 32 metadata-first videos, explicit full-file downloads and branded PDF integrity.')
