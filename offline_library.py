"""Local resource catalogue. Every file stays within this website."""
import json,re
from pathlib import Path
from html import escape as e
DATA=json.loads((Path(__file__).parent/'resource_manifest.json').read_text(encoding='utf-8'))
COLLECTIONS=DATA['collections']
RESOURCES=DATA['resources']
BY_ID={r['id']:r for r in RESOURCES}

def size(n):
 return f'{n/1_000_000:.1f} MB' if n>=1_000_000 else f'{max(1,round(n/1000))} KB'

def asset_link(id):
 return '/resource-viewer/?file='+BY_ID[id]['sha256'][:24]

def card(resource):
 r=resource
 kind='PDF' if r['mime']=='application/pdf' else 'VIDEO' if r['mime'].startswith('video/') else 'IMAGE'
 action='Read PDF' if kind=='PDF' else 'Watch video' if kind=='VIDEO' else 'View image'
 filename=re.sub(r'[^a-z0-9]+','-',r['title'].lower()).strip('-')[:110]+'.'+r['asset'].rsplit('.',1)[-1]
 return f'''<article class="offline-file" data-offline-file data-kind="{kind.lower()}" data-search="{e((r['title']+' '+r['original_name']).lower(),quote=True)}"><div class="offline-file-type" aria-hidden="true">{kind}</div><div class="offline-file-copy"><span class="resource-type">{kind} · {size(r['bytes'])}</span><h3>{e(r['title'])}</h3><details class="offline-file-name"><summary>Original file name</summary><p dir="auto">{e(r['original_name'])}</p></details></div><div class="offline-file-actions"><a class="btn secondary" href="{asset_link(r['id'])}" target="_blank" rel="noopener noreferrer">{action}<span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span></a><a class="offline-download" href="{asset_link(r['id'])}&amp;download=1" target="_blank" rel="noopener noreferrer">Download<span class="sr-only"> {e(r['title'])}</span></a></div></article>'''

def collection_cards(group=None):
 entries=[c for c in COLLECTIONS if not group or c['group']==group]
 cards=[]
 for c in entries:
  resources=[r for r in RESOURCES if r['collection']==c['slug']]
  counts=[]
  for label,prefix in [('PDFs','application/pdf'),('images','image/'),('videos','video/')]:
   n=sum(r['mime'].startswith(prefix) for r in resources)
   if n:counts.append(f'{n} {label if n!=1 else {"PDFs":"PDF","images":"image","videos":"video"}[label]}')
  cards.append(f'<a class="offline-collection-card" href="/quran-resources/{c["slug"]}/"><span class="offline-collection-number" aria-hidden="true">{c["number"]:02}</span><span class="resource-type">{len(resources)} RESOURCES</span><h3>{e(c["title"])}</h3><p>{e(c["description"])}</p><small>{" · ".join(counts)}</small><span class="offline-collection-open">Open collection <span aria-hidden="true">↗</span></span></a>')
 return '<div class="offline-collection-grid">'+''.join(cards)+'</div>'

def index_body():
 return f'''<section class="shell section quran-library offline-library"><div class="section-head"><span class="eyebrow">ALL RESOURCES · ON THIS WEBSITE</span><h2>A library that stays with your campus.</h2><p>Choose a collection, then read a PDF, view an image or watch a video in a new tab. All {len(RESOURCES)} supplied resources are hosted with the campus library. English learning resources sit alongside the original Arabic and optional Urdu editions.</p></div><div class="offline-library-stats"><span><strong>{len(RESOURCES)}</strong> resources</span><span><strong>{len(COLLECTIONS)}</strong> collections</span><span><strong>PDF · Image · Video</strong> choose your format</span></div>{collection_cards()}<aside class="learning-source"><strong>Read online. Keep a copy.</strong><p>Each resource opens directly from this website. Use Download to save individual files. The full offline package includes the complete library, so these resources do not need Google Drive. Original publisher files and their Arabic text are preserved.</p></aside></section>'''

def collection_body(collection):
 resources=[r for r in RESOURCES if r['collection']==collection['slug']]
 resources.sort(key=lambda r:(r['order'],r['title'].lower()))
 cards=''.join(card(r) for r in resources)
 return f'''<section class="shell section quran-library offline-library" data-offline-library id="collection-files"><div class="section-head"><span class="eyebrow">{len(resources)} HOSTED RESOURCES</span><h2>Choose your next resource.</h2><p>English titles keep the library easy to browse. Each original file opens in a new tab; its language and contents are preserved. You can also download a copy.</p></div><form class="offline-filters" data-offline-filters hidden><label>Search this collection<input type="search" data-offline-search placeholder="Search by title or original file name" autocomplete="off"></label><label>File type<select data-offline-type><option value="all">All formats</option><option value="pdf">PDF books</option><option value="image">Images & charts</option><option value="video">Videos</option></select></label><button type="reset" class="btn secondary">Clear filters</button></form><p class="offline-result-count" data-offline-count role="status" aria-live="polite">{len(resources)} resources in this collection.</p><div class="offline-file-grid">{cards}</div><p class="offline-empty" data-offline-empty hidden>No matching resources. Try another title or choose All formats.</p><div class="offline-pagination" data-offline-pagination hidden><button type="button" class="btn secondary" data-offline-prev>Previous</button><span data-offline-page></span><button type="button" class="btn primary" data-offline-next>Next</button></div><p class="resource-backlink"><a href="/quran-resources/">← All resource collections</a></p></section>'''

def build_pages(page,hero_small,breadcrumb):
 base='/quran-resources/'
 crumbs=[('Home','/'),('Quran Education','/quran-education/'),('Resource library',base)]
 page(base,'Quran resource library','Read, view and download the complete local Quran and Islamic Studies resource library.',hero_small('YOUR RESOURCE LIBRARY','Read. Watch. Keep learning.','Books, practice sheets, charts and video lessons — organised in one place.',crumbs)+index_body(),crumbs)
 for c in COLLECTIONS:
  path=base+c['slug']+'/'
  crumbs=[('Home','/'),('Resource library',base),(c['title'],path)]
  page(path,c['title'],c['description'],hero_small('QURAN & ISLAMIC LEARNING',c['title'],c['description'],crumbs)+collection_body(c),crumbs)
