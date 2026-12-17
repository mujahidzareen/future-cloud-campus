"""Deterministic resource layout shared by the publisher and website builder."""
from pathlib import PurePosixPath, Path
import json, os

RESOURCE_BRANCH = 'fcc-resource-assets'
RAW_ROOT = 'https://raw.githubusercontent.com/mujahidzareen/future-cloud-campus/' + RESOURCE_BRANCH
CHUNK_BYTES = 40_000_000

def parts(resource):
    name = PurePosixPath(resource['asset']).name
    count = (resource['bytes'] + CHUNK_BYTES - 1) // CHUNK_BYTES
    return [
        {'path': 'files/' + name + (f'.part-{i+1:02}' if count > 1 else ''),
         'bytes': min(CHUNK_BYTES, resource['bytes'] - i * CHUNK_BYTES)}
        for i in range(count)
    ]

def public_index(resources):
    index={r['sha256'][:24]: {
        'title': r['title'], 'mime': r['mime'], 'bytes': r['bytes'],
        'sha256': r['sha256'], 'filename': PurePosixPath(r['asset']).name,
        'parts': [{'url': RAW_ROOT + '/' + p['path'], 'bytes': p['bytes']} for p in parts(r)]
    } for r in reversed(resources)}
    assets=Path(os.environ.get('FCC_FAST_ASSETS', str(Path(__file__).parent/'docs/assets/fcc-library/fast')))
    meta=assets/'fast-index.json'
    if meta.exists():
        for key,item in json.loads(meta.read_text()).items():
            if key not in index:continue
            record=index[key];record['fast']={**item,'base':'fcc-library/fast/'+key+'/'}
            if item['kind']=='pdf':
                record.update(bytes=item['bytes'],sha256=item['sha256'])
                count=(item['bytes']+CHUNK_BYTES-1)//CHUNK_BYTES
                record['parts']=[{'url':RAW_ROOT+'/delivery/'+key+'.pdf'+(f'.part-{n+1:02}' if count>1 else ''),'bytes':min(CHUNK_BYTES,item['bytes']-n*CHUNK_BYTES)} for n in range(count)]
    return index

def viewer_body():
    return '''<section class="resource-viewer" data-resource-viewer>
    <header class="resource-viewer-toolbar"><div><span class="resource-type">FCC RESOURCE LIBRARY</span><h1 data-resource-title>Opening your resource</h1><p data-resource-info></p></div><div class="resource-viewer-actions"><a class="btn secondary" href="/quran-resources/">Library</a><a class="btn secondary" data-resource-open hidden target="_blank" rel="noopener">Open file</a><a class="btn primary" data-resource-download hidden>Download</a></div></header>
    <div class="resource-viewer-status" data-resource-status role="status" aria-live="polite"><span class="resource-viewer-spinner" aria-hidden="true"></span><p data-resource-message>Loading the resource library…</p><progress hidden data-resource-progress max="100" value="0" aria-label="Resource download progress"></progress><button class="btn primary" type="button" data-resource-retry hidden>Try again</button></div>
    <div class="resource-viewer-content" data-resource-content hidden></div>
    <address class="reader-support" data-reader-support hidden>
      <strong>Learning support</strong>
      <a href="tel:+923370186360">+92 337 0186360</a>
      <a href="mailto:info@futurecloudcampus.com">info@futurecloudcampus.com</a>
      <a href="mailto:info@alhudaquranacademy.uk">info@alhudaquranacademy.uk</a>
    </address>
    <noscript><p class="resource-viewer-nojs">Enable JavaScript to use this reader. The complete downloadable website package also includes the original resource files for offline reading.</p></noscript></section>'''

def viewer_start(index):
    """Start one requested preview while the rest of the reader is parsing."""
    items = {}
    for key, record in index.items():
        fast = record.get('fast', {})
        kind = fast.get('kind')
        if kind not in ('pdf', 'image', 'video') or fast.get('video'):
            continue
        if fast.get('base') != f'fcc-library/fast/{key}/':
            continue
        if kind == 'pdf' and not fast.get('pages'):
            continue
        items[key] = [record['title'], kind, record['bytes']]
        if kind == 'pdf':
            items[key].extend([fast['pages'], fast.get('startPage', 1)])
    compact = json.dumps(items, separators=(',', ':'), ensure_ascii=False).replace('<', r'\u003c')
    return '''<script>
    (() => {
      const params = new URLSearchParams(location.search);
      const key = params.get('file');
      if (!/^[a-f0-9]{24}$/.test(key || '')) return;
      const row = (''' + compact + ''')[key];
      if (!row) return;
      const [title, kind, bytes, pages, startPage] = row;
      const base = 'fcc-library/fast/' + key + '/';
      const path = '../assets/' + base;
      const page = Math.max(1, Math.min(pages || 1, Math.trunc(Number(params.get('page') || startPage)) || 1));
      const fast = {kind, base, pages, startPage};
      const mime = {pdf:'application/pdf', image:'image/webp', video:'video/mp4'}[kind];
      const preview = window.fccPreview = {key, record:{title, bytes, mime, fast}};
      if (kind === 'video') {
        const video = preview.video = document.createElement('video');
        video.playsInline = true;
        video.preload = 'metadata';
        video.poster = path + 'poster.webp';
        video.src = path + 'video.mp4';
      } else {
        const link = document.createElement('link');
        link.rel = 'preload';
        link.as = 'image';
        link.fetchPriority = 'high';
        link.href = path + (kind === 'pdf' ? 'p' + String(page).padStart(4,'0') + '.webp' : 'image.webp');
        document.head.append(link);
      }
    })();
    </script>'''
