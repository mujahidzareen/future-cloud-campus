"""Check the audit changes against real generated pages, links and approval gates."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
import json, sys
ROOT=Path(__file__).resolve().parents[1]
class Page(HTMLParser):
    def __init__(self):super().__init__();self.h1=0;self.refs=[];self.ids=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='h1':self.h1+=1
        if 'id' in a:self.ids.append(a['id'])
        for name in ('href','src','srcset'):
            value=a.get(name,'')
            if value:self.refs.extend([x.strip().split()[0] for x in value.split(',')] if name=='srcset' else [value])
errors=[];pages=list((ROOT/'docs').rglob('index.html'))
for file in pages:
    source=file.read_text();p=Page();p.feed(source)
    if p.h1!=1:errors.append(f'{file.relative_to(ROOT)}: {p.h1} H1 headings')
    if len(p.ids)!=len(set(p.ids)):errors.append(f'{file.relative_to(ROOT)}: duplicate ids')
    for ref in p.refs:
        u=urlsplit(ref)
        if u.scheme or ref.startswith(('#','//')):continue
        path=(file.parent/u.path).resolve()
        if path.is_dir():path/='index.html'
        if not path.is_file():errors.append(f'{file.relative_to(ROOT)}: missing {ref}')
    if any(x in source for x in ('Coming soon','Coming Soon','Illustrative review','Example tutor')):errors.append(f'{file}: stale preview claim')
for route in ('contact','book-a-demo'):
    source=(ROOT/'docs'/route/'index.html').read_text()
    assert 'data-enquiry-form' in source and 'data-enquiry-fields disabled' in source
    assert 'id="demo-form"' not in source
config=json.loads((ROOT/'docs/assets/admissions-config.json').read_text())
assert not config['endpoint'] and config['analytics_enabled'] is False,'Review site must not activate unprovided services'
assert not list((ROOT/'docs').rglob('*.php')),'Do not serve PHP source on GitHub Pages'
pricing=(ROOT/'docs/pricing/index.html').read_text()
assert 'academics-pricing' in pricing and 'quran-pricing' in pricing and 'currency-toggle' not in pricing
assert len(pages)==95
if errors:raise SystemExit('\n'.join(errors))
print(f'PASS: {len(pages)} pages; all links/media exist, one H1 per page, unique IDs, disabled unconfigured intake, approved-only pricing and no PHP in static output.')
