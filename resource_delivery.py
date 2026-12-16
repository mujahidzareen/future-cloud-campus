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
    <div class="resource-viewer-status" data-resource-status role="status" aria-live="polite"><span class="resource-viewer-spinner" aria-hidden="true"></span><p data-resource-message>Loading the resource library…</p><progress data-resource-progress max="100" value="0" aria-label="Resource download progress"></progress><button class="btn primary" type="button" data-resource-retry hidden>Try again</button></div>
    <div class="resource-viewer-content" data-resource-content hidden></div>
    <noscript><p class="resource-viewer-nojs">Enable JavaScript to use this reader. The complete downloadable website package also includes the original resource files for offline reading.</p></noscript></section>'''
