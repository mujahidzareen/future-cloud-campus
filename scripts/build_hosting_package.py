"""Export one complete, editable ZIP with all resources hosted locally.

The published GitHub website and its resource branch remain unchanged.
The ZIP can be extracted directly into a static hosting document root.
"""
import argparse
import hashlib
from html.parser import HTMLParser
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import sys
from urllib.parse import urlsplit
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
HERO_SHA = '92150cd32f063b04ec896800f7b22142921bf3242a7671bfaef45648f125e58c'
CHUNK_BYTES = 40_000_000

REBUILD = '''"""Rebuild the standalone hosting website using Python 3.10+."""
from pathlib import Path
from urllib.parse import urlsplit
import json, os, runpy, sys
ROOT = Path(__file__).resolve().parent
settings = json.loads((ROOT / 'site-settings.json').read_text(encoding='utf-8'))
url = settings.get('site_url', '').strip().rstrip('/')
if url:
    parsed = urlsplit(url)
    if parsed.scheme not in ('http', 'https') or not parsed.netloc or parsed.query or parsed.fragment or parsed.username:
        raise SystemExit('site_url must be an http(s) URL without credentials, query or fragment.')
os.environ['FCC_ORIGIN'] = url
os.environ['FCC_INDEXABLE'] = '1' if settings.get('allow_indexing', True) else '0'
os.environ['FCC_OUTPUT'] = str(ROOT.parent)
os.environ['FCC_HOSTING_INTAKE'] = '1'
sys.path.insert(0, str(ROOT))
runpy.run_path(str(ROOT / 'build.py'), run_name='__main__')
print('Ready to upload. Keep index.html at the hosting document root.')
'''

SERVE = '''"""Preview this complete website locally with Python 3."""
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
import threading, webbrowser
root = Path(__file__).resolve().parent
server = None
for port in range(8000, 8011):
    try:
        server = ThreadingHTTPServer(('127.0.0.1', port), partial(SimpleHTTPRequestHandler, directory=str(root)))
        break
    except OSError:
        pass
if server is None:
    raise SystemExit('Ports 8000 to 8010 are busy. Close another preview and try again.')
url = f'http://127.0.0.1:{port}/'
print('Website: ' + url + '  (Ctrl+C to stop)')
threading.Timer(1, lambda: webbrowser.open(url)).start()
try:
    server.serve_forever()
except KeyboardInterrupt:
    pass
finally:
    server.server_close()
'''

README = '''FUTURE CLOUD CAMPUS - COMPLETE HOSTING PROJECT

This single ZIP contains the finished website, editable source, and every
resource file. You do not need any separate resource packs or Google Drive.

UPLOAD TO HOSTINGER OR OTHER STATIC HOSTING
1. Extract the ZIP inside your website's document root (usually public_html).
2. index.html, assets, about, quran-resources, etc. must be directly inside
   public_html. Do not put another project folder around them.
3. Open your domain. No Node.js, database, build or Python runtime is required
   for website viewing. Live enquiries need the optional PHP setup below.
   If a hosting file manager rejects a large ZIP,
   extract it on your computer and upload the extracted files using FTP/SFTP.

OPEN IN VS CODE / PREVIEW LOCALLY
Open the extracted folder in VS Code. With Python 3 installed, run:
    python serve.py
On Windows you can also double-click START-WINDOWS.bat.
Use the local web server for interactive readers; opening HTML with file://
does not enable browser fetch features.

EDIT THE WEBSITE
- Styles, browser code, pictures and fonts: assets/
- Page text and generator: project-source/*.py
- Public admissions settings: project-source/site_content.json
- Optional final domain: project-source/site-settings.json
After editing page text or configuration, run:
    python project-source/rebuild.py
Upload the rebuilt files. The original home hero is preserved in this export.
No Python packages are needed for a normal page rebuild.

RESOURCE LIBRARY
All 647 entries are included as 643 unique resource files: PDF books,
practice pictures and videos. Files are under assets/fcc-library/files/.
Read links open the local learning copy in a new tab. The optional on-site
reader also uses these local files, with no Drive or GitHub resource request.
The optional Urdu Madani Qaida uses the publisher's validated 55-page edition.
Publisher/author/copyright notices are preserved. PDF learning copies include
FCC/Al-Huda support contacts; original imports remain in the GitHub asset branch.
The optional reader uses page previews where included and the native PDF viewer\nfor books without duplicate previews. Videos use direct playback.

CURRENT CONTENT SETTINGS
The PHP enquiry endpoint starts disabled. Follow SERVER-SETUP.md to configure
private storage, approved privacy settings and notifications on PHP hosting.
The static website works without PHP; live enquiries require PHP 8.2+ and the
listed extensions. Unverified staff, reviews and sample fees are not published.
See AUDIT-IMPLEMENTATION.md for changes, evidence and remaining dependencies.

Domain metadata is neutral until you set site_url and rebuild. File integrity
and package contents are recorded in BUILD-INFO.json and VERIFICATION.txt.
'''


class LocalLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.refs = []
        self.anchors = []

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        for name in ('href', 'src'):
            if attrs.get(name):
                self.refs.append(attrs[name])
        if tag == 'a':
            self.anchors.append(attrs)


def stream_resource(resource, store, destination):
    relative = PurePosixPath(resource['asset'])
    if relative.is_absolute() or '..' in relative.parts or relative.parts[:3] != ('assets', 'fcc-library', 'files'):
        raise ValueError('Unexpected resource path')
    destination.parent.mkdir(parents=True, exist_ok=True)
    count = (resource['bytes'] + CHUNK_BYTES - 1) // CHUNK_BYTES
    digest = hashlib.sha256()
    written = 0
    with destination.open('wb') as output:
        for i in range(count):
            name = relative.name + (f'.part-{i+1:02}' if count > 1 else '')
            original = store / 'files' / name
            with original.open('rb') as source:
                for block in iter(lambda: source.read(1024 * 1024), b''):
                    digest.update(block)
                    output.write(block)
                    written += len(block)
    if written != resource['bytes'] or digest.hexdigest() != resource['sha256']:
        raise ValueError(f'Incomplete or modified resource: {resource["title"]}')
    # Original import is verified first; replace only the PDF learning copy.
    meta=store/'delivery/fast-index.json'
    if resource['mime'].startswith('video/') and meta.exists():
        item=json.loads(meta.read_text()).get(resource['sha256'][:24])
        if item and item['kind']=='video':
            src=ROOT/'docs/assets/fcc-library/fast'/resource['sha256'][:24]/'video.mp4'
            if src.stat().st_size!=item['bytes']:raise ValueError('Video delivery size mismatch')
            shutil.copy2(src,destination)
    if resource['mime']=='application/pdf' and meta.exists():
        item=json.loads(meta.read_text()).get(resource['sha256'][:24])
        if not item or item.get('kind')!='pdf':raise ValueError('Missing PDF delivery copy')
        count=(item['bytes']+CHUNK_BYTES-1)//CHUNK_BYTES
        with destination.open('wb') as output:
            for i in range(count):
                name=resource['sha256'][:24]+'.pdf'+(f'.part-{i+1:02}' if count>1 else '')
                with (store/'delivery'/name).open('rb') as source:shutil.copyfileobj(source,output,1024*1024)
        if destination.stat().st_size!=item['bytes']:raise ValueError('PDF delivery size mismatch')
        with destination.open('rb') as source:
            if hashlib.file_digest(source,'sha256').hexdigest()!=item['sha256']:raise ValueError('PDF delivery hash mismatch')



def prepare_source(output):
    source = output / 'project-source'
    source.mkdir(parents=True, exist_ok=True)
    for item in ROOT.glob('*.py'):
        shutil.copy2(item, source / item.name)
    shutil.copytree(ROOT/'scripts', source/'tools', ignore=shutil.ignore_patterns('__pycache__'))
    shutil.copy2(ROOT/'pdf_contact_redactions.json',source/'pdf_contact_redactions.json')
    for name in ('site_content.json', 'resource_manifest.json'):
        shutil.copy2(ROOT / name, source / name)
    shutil.copy2(ROOT / 'scripts/hosting/offline_library.py', source / 'offline_library.py')

    builder = source / 'build.py'
    code = builder.read_text(encoding='utf-8')
    code, count = re.subn(
        r'ASSETS = ROOT / "dist" / "assets"\nif not ASSETS.is_dir\(\):\n    ASSETS = ROOT / "docs" / "assets"',
        'ASSETS = ROOT.parent / "assets"', code, count=1)
    if count != 1:
        raise ValueError('Source asset layout changed; export needs review')
    code = re.sub(r'ORIGIN = os.environ.get\("FCC_ORIGIN", "[^"]*"\).rstrip\("/"\)',
                  'ORIGIN = os.environ.get("FCC_ORIGIN", "").rstrip("/")', code, count=1)
    code = code.replace('    structured_markup = "".join(f\'<script type="application/ld+json">{json.dumps(item)}</script>\' for item in structured)',
                        '    structured_markup = "".join(f\'<script type="application/ld+json">{json.dumps(item)}</script>\' for item in structured) if ORIGIN else ""')
    marker = '    relative_root = '
    if marker not in code:
        raise ValueError('HTML builder layout changed')
    code = code.replace(marker, '''    if not ORIGIN:
        doc = re.sub(r'<link rel="canonical"[^>]*>', '', doc)
        doc = re.sub(r'<meta property="og:(?:url|image|image:alt)"[^>]*>', '', doc)
    relative_root = ''', 1)
    code += '''
if not ORIGIN:
    (DIST / 'sitemap.xml').unlink(missing_ok=True)
    (DIST / 'robots.txt').write_text('User-agent: *\\nAllow: /\\n' if INDEXABLE else 'User-agent: *\\nDisallow: /\\n', encoding='utf-8')
'''
    builder.write_text(code, encoding='utf-8')

    delivery = source / 'resource_delivery.py'
    code = delivery.read_text(encoding='utf-8')
    local_index = '''def public_index(resources):
    index={r['sha256'][:24]: {
        'title': r['title'], 'mime': r['mime'], 'bytes': r['bytes'],
        'sha256': r['sha256'], 'filename': r['asset'].rsplit('/', 1)[-1],
        'parts': [{'url': '../' + r['asset'], 'bytes': r['bytes']}],
        'localFile': r['asset'].removeprefix('assets/')
    } for r in reversed(resources)}
    meta=Path(__file__).parent.parent/'assets/fcc-library/fast/fast-index.json'
    if meta.exists():
        for key,item in json.loads(meta.read_text()).items():
            if key not in index:continue
            index[key]['fast']={**item,'base':'fcc-library/fast/'+key+'/'}
            if item.get('nativePDF'):
                del index[key]['fast']
            if item['kind']=='video':
                index[key]['fast']['video']=index[key]['localFile']
            if item['kind'] in ('pdf','video'):
                index[key].update(bytes=item['bytes'],sha256=item['sha256'])
                index[key]['parts'][0]['bytes']=item['bytes']
    return index

'''
    code, count = re.subn(r'def public_index\(resources\):[\s\S]*?(?=def viewer_body\(\):)', local_index, code, count=1)
    if count != 1:
        raise ValueError('Resource reader layout changed')
    code = re.sub(r"RAW_ROOT = [^\n]+", "RAW_ROOT = ''  # The hosting package uses local files only.", code, count=1)
    delivery.write_text(code, encoding='utf-8')
    (source / 'rebuild.py').write_text(REBUILD, encoding='utf-8')
    (source / 'site-settings.json').write_text(json.dumps({'site_url': '', 'allow_indexing': True}, indent=2) + '\n')


def validate(output, manifest):
    pages = list(output.rglob('index.html'))
    resources = {r['asset']: r for r in manifest['resources']}
    read_links = 0
    for path in pages:
        html = path.read_text(encoding='utf-8')
        if 'drive.google.com' in html or 'raw.githubusercontent.com' in html:
            raise ValueError(f'External resource link remains in {path}')
        links = LocalLinks()
        links.feed(html)
        for ref in links.refs:
            parsed = urlsplit(ref)
            if parsed.scheme or ref.startswith(('#', '//')):
                continue
            if parsed.path.startswith('/'):
                raise ValueError(f'Non-portable URL: {path}: {ref}')
            target = (path.parent / parsed.path).resolve()
            if target.is_dir():
                target /= 'index.html'
            if not target.is_file():
                raise ValueError(f'Missing local file: {path}: {ref}')
        for anchor in links.anchors:
            href = anchor.get('href', '')
            if '/fcc-library/files/' in href and 'download' not in anchor:
                if anchor.get('target') != '_blank':
                    raise ValueError(f'Resource does not open a new tab: {path}')
                read_links += 1
    if len(pages) != len(list((ROOT / 'docs').rglob('index.html'))) or read_links < len(manifest['resources']):
        raise ValueError('Page or resource count does not match the complete website')
    index = json.loads((output / 'assets/resource-index.json').read_text())
    for resource in index.values():
        if len(resource['parts']) != 1 or not resource['parts'][0]['url'].startswith('../assets/fcc-library/files/'):
            raise ValueError('Reader still depends on externally hosted resources')
    home = (output / 'index.html').read_text()
    start = home.index('<section', home.index('<main'))
    end = home.index('</section>', start) + len('</section>')
    if hashlib.sha256(home[start:end].encode()).hexdigest() != HERO_SHA:
        raise ValueError('The approved home hero changed')
    for retired in ('portal', 'careers'):
        if (output / retired).exists():
            raise ValueError('Retired page reintroduced')
    return {'pages': len(pages), 'resource_entries': len(manifest['resources']),
            'unique_resource_files': len(resources), 'new_tab_read_links': read_links,
            'resource_bytes': sum((output/path).stat().st_size for path in resources),
            'original_resource_bytes': sum(r['bytes'] for r in resources.values()),
            'home_hero_preserved': True, 'external_resource_dependencies': 0, 'branded_pdf_delivery': True}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--resource-store', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--zip', type=Path)
    parser.add_argument('--prepare-only', action='store_true')
    args = parser.parse_args()
    output = args.output.resolve()
    if output.exists():
        raise SystemExit('Use a new, empty export output path.')
    output.mkdir(parents=True)
    shutil.copytree(ROOT / 'docs', output, dirs_exist_ok=True)
    # Optimised videos are placed at the original local resource path below.
    # Avoid storing an identical second video in the hosting archive.
    for video in (output/'assets/fcc-library/fast').glob('*/video.mp4'):
        video.unlink()
    prepare_source(output)
    shutil.copytree(ROOT / 'hosting/api', output / 'api')
    shutil.copytree(ROOT / 'hosting', output / 'server-setup', ignore=shutil.ignore_patterns('.htaccess'))
    shutil.copy2(ROOT / 'hosting/.htaccess', output / '.htaccess')
    (output / 'server-setup/.htaccess').write_text('Require all denied\n')
    (output / 'project-source/.htaccess').write_text('Require all denied\n')
    for name in ('AUDIT-IMPLEMENTATION.md', 'RESOURCE-DELIVERY-NOTES.md', 'hosting/SERVER-SETUP.md'):
        shutil.copy2(ROOT / name, output / Path(name).name)
    manifest = json.loads((ROOT / 'resource_manifest.json').read_text(encoding='utf-8'))
    unique = {r['asset']: r for r in manifest['resources']}
    if not args.prepare_only:
        if not args.resource_store or not args.zip:
            raise SystemExit('--resource-store and --zip are required for a complete export')
        for n, resource in enumerate(unique.values(), 1):
            stream_resource(resource, args.resource_store, output / resource['asset'])
            if n % 50 == 0:
                print(f'Included and verified {n}/{len(unique)} original resources', flush=True)
    (output / 'serve.py').write_text(SERVE, encoding='utf-8')
    (output / 'START-WINDOWS.bat').write_text('@echo off\r\ncd /d "%~dp0"\r\npy -3 serve.py\r\npause\r\n')
    (output / 'README-HOSTING.txt').write_text(README, encoding='utf-8')
    env = dict(os.environ)
    for key in ('FCC_ORIGIN', 'FCC_OUTPUT', 'FCC_INDEXABLE'):
        env.pop(key, None)
    subprocess.run([sys.executable, str(output / 'project-source/rebuild.py')], check=True, env=env)
    if args.prepare_only:
        print('Prepared standalone renderer. Resource verification and ZIP are intentionally deferred.')
        return
    # Keep all full books and media. When the release cap would be exceeded,
    # only omit redundant WebP renditions for the largest books. The hosting
    # catalogue opens linearized same-site PDFs natively in every case.
    fast = output/'assets/fcc-library/fast'
    metadata = fast/'fast-index.json'
    native = 0
    if metadata.exists():
        variants=json.loads(metadata.read_text())
        # Measure ZIP storage accurately. Avoid a full-size second archive.
        import zlib
        weights={}
        for file in output.rglob('*'):
            if not file.is_file():continue
            name=file.relative_to(output).as_posix()
            compressor=zlib.compressobj(6,zlib.DEFLATED,-15)
            with file.open('rb') as stream:
                size=sum(len(compressor.compress(chunk)) for chunk in iter(lambda:stream.read(1024*1024),b''))
            weights[name]=size+len(compressor.flush())+len(name.encode())*2+100
        estimate=sum(weights.values())
        print('Full archive estimated bytes',estimate,flush=True)
        sizes={}
        for name,size in weights.items():
            if name.startswith('assets/fcc-library/fast/'):
                key=name.split('/')[3]
                if variants.get(key,{}).get('kind')=='pdf':sizes[key]=sizes.get(key,0)+size
        for key in sorted(sizes,key=sizes.get,reverse=True):
            if estimate<2_136_000_000:break
            shutil.rmtree(fast/key)
            variants[key]['nativePDF']=True
            estimate-=sizes[key]
            native+=1
        if native:
            metadata.write_text(json.dumps(variants,sort_keys=True))
            subprocess.run([sys.executable, str(output / 'project-source/rebuild.py')],check=True,env=env)
            print('Portable native PDF books without duplicate previews',native,flush=True)
    report = validate(output, manifest)
    report['native_pdf_without_duplicate_previews']=native
    report['source_commit'] = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    (output / 'BUILD-INFO.json').write_text(json.dumps(report, indent=2) + '\n')
    (output / 'VERIFICATION.txt').write_text(
        'PASS: complete standalone hosting export\n' +
        '\n'.join(f'{key}: {value}' for key, value in report.items()) + '\n' +
        'Original import SHA-256 hashes verified before delivery processing. Branded PDF delivery hashes verified against assets/fcc-library/fast/fast-index.json.\n'
        'All local page and asset links passed. No Drive or GitHub resource links are needed.\n')
    for cache in output.rglob('__pycache__'):
        shutil.rmtree(cache)
    archive = args.zip.resolve()
    archive.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(archive, 'x', compression=ZIP_DEFLATED, compresslevel=6, allowZip64=True) as z:
        for path in sorted(output.rglob('*')):
            if path.is_file():
                z.write(path, path.relative_to(output).as_posix())
    if archive.stat().st_size >= 2_147_483_648:
        raise ValueError('Archive exceeds the single release-file size limit')
    with ZipFile(archive) as z:
        bad = z.testzip()
        if bad:
            raise ValueError(f'ZIP integrity check failed: {bad}')
        if 'index.html' not in z.namelist():
            raise ValueError('ZIP is not ready for direct hosting extraction')
    with archive.open('rb') as f:
        sha = hashlib.file_digest(f, 'sha256').hexdigest()
    print(json.dumps({'archive': archive.name, 'bytes': archive.stat().st_size, 'sha256': sha, **report}), flush=True)
    notes = archive.parent / 'fcc-hosting-notes.md'
    notes.write_text(
        'Download **Future-Cloud-Campus-Full-Hosting.zip** below. It contains the complete, editable website and all 647 resource entries.\n\n'
        'Extract the ZIP directly into your hosting document root, usually public_html. index.html must be at that root. No build is needed on the hosting server.\n\n'
        f'{report["pages"]} pages; 643 local resource files with linearized PDFs and seekable videos; no Drive or GitHub runtime resource dependency. Size: {archive.stat().st_size:,} bytes.\n\n'
        'Optional Urdu Madani Qaida is the validated official publisher edition. Optional PHP enquiry service is included and disabled until configured and approved; see SERVER-SETUP.md.\n\n'
        f'SHA-256: `{sha}`\n', encoding='utf-8')


if __name__ == '__main__':
    main()

