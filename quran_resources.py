"""Local books and resource collections, bundled with this website."""
from html import escape as e
from offline_library import asset_link,collection_cards,COLLECTIONS,RESOURCES
ROOT_FOLDER='/quran-resources/'
TRANSLATION=asset_link('1w7PVgNNh-8MQ0fbzCESE3TlTQ2e_CVWC')
QAIDA=asset_link('1CkT6vs_HDwsmtimH1r4Nw5xLj6s2Gme_')
MANNERS=asset_link('1gClJe0w68pyeNAYr1H4G9DwdlUz6bMi5')
TAJWEED=asset_link('1ASbZ4uMEizyv6087dTSXs1qbWoPSS35p')
JUZ='/quran-resources/quran-and-mushaf/'

def card(title,description,url,kind='RESOURCE',action='Open resource'):
 new_tab=url.startswith(('/assets/', '/resource-viewer/'))
 target=' target="_blank" rel="noopener noreferrer"' if new_tab else ''
 notice='<span class="sr-only"> (opens in a new tab)</span>' if new_tab else ''
 return f'<article class="quran-resource-card"><span class="resource-type">{e(kind)}</span><h3>{e(title)}</h3><p>{e(description)}</p><a class="btn secondary" href="{e(url,quote=True)}"{target}>{e(action)}{notice}<span aria-hidden="true">↗</span></a></article>'

def course_resources(slug):
 items={
 'noorani-qaida':[('Noorani Qaida — English edition','Read the complete supplied English edition with its original Arabic exercises.',QAIDA,'ENGLISH · PDF','Read English Qaida'),('English video lessons','Eight local Qaida and Tajweed videos, including vowels, sukoon, madd and shaddah.','/quran-resources/english-qaida-videos/','ENGLISH · 8 VIDEOS','Choose a video')],
 'quran-reading':[('Quran Nazra — Juz 1–30','Thirty individual colour-coded, 16-line Quran PDFs, plus the complete Mushaf.',JUZ,'ARABIC · LOCAL PDFS','Choose a Juz'),('English translation','Keep the complete English translation close to your Arabic reading.',TRANSLATION,'ENGLISH · PDF','Read English translation')],
 'islamic-studies':[('Islamic manners','The supplied Islamic Manners PDF opens to Islamic Etiquette, covering everyday manners and character.',MANNERS,'ENGLISH · PDF','Read Islamic manners'),('Your Islamic Studies library','Explore local duas, Hadith, Seerah, beliefs and prayer resources.','/quran-resources/','BOOKS · CHARTS · PRACTICE','Browse collections')],
 'tajweed':[('Simplified Rules of Tajweed','Read the supplied English Tajweed book with its original examples.',TAJWEED,'ENGLISH · PDF','Read English Tajweed'),('Tajweed charts & practice','Open the complete local book, chart and activity collection.','/quran-resources/tajweed-books/','PDFS · CHARTS','Browse Tajweed resources')]
 }[slug]
 return '<section class="shell section quran-library quran-resources" id="course-resources"><div class="section-head"><span class="eyebrow">YOUR COURSE RESOURCES</span><h2>Keep the right resource close.</h2><p>Read a book, open a practice image or watch a lesson directly from this website. Individual resources open in a new tab and can be saved for later.</p></div><div class="quran-resource-grid">'+''.join(card(*x) for x in items)+'</div><p class="resource-backlink"><a href="/quran-resources/">Browse the complete local library →</a></p></section>'

def collections():
 groups=[]
 for key,title in [('nazra','Quran Nazra & Translation'),('qaida','Noorani Qaida & reading foundations'),('studies','Islamic Studies'),('tajweed','Tajweed & Makharij')]:
  entries=[c for c in COLLECTIONS if c['group']==key]
  links=''.join(f'<a class="collection-link" href="/quran-resources/{c["slug"]}/"><span><strong>{e(c["title"])}</strong><small>{sum(r["collection"]==c["slug"] for r in RESOURCES)} local resources · {e(c["description"])}</small></span><span aria-hidden="true">↗</span></a>' for c in entries)
  groups.append(f'<details class="resource-collection"><summary><span>{title}</span><small>{len(entries)} {"collection" if len(entries)==1 else "collections"}</small></summary><div class="collection-links">{links}</div></details>')
 return '<section class="shell section quran-library quran-resources" id="resource-collections"><div class="section-head"><span class="eyebrow">YOUR COMPLETE LOCAL LIBRARY</span><h2>One campus. Every resource close.</h2><p>All '+str(len(RESOURCES))+' supplied files are organised into 14 collections. Books, images and videos open directly from this website. English learning resources are highlighted; original Arabic and optional Urdu editions are preserved.</p></div><div class="resource-collections">'+''.join(groups)+'</div><p class="resource-backlink"><a href="/quran-resources/">Explore the full resource library →</a></p></section>'

def translation_page():
 return '<section class="shell section quran-library" id="english-translation"><div class="section-head"><span class="eyebrow">ENGLISH TRANSLATION</span><h2>Read with meaning.</h2><p>Explore the meanings of the Quran through the supplied English translation by Mufti Taqi Usmani. Open the complete original PDF in a new tab, directly from this website.</p></div><div class="quran-resource-grid">'+card('The complete English translation','Quran e Karim — English Translation by Mufti Taqi Usmani. The supplied edition contains 1,035 PDF pages.',TRANSLATION,'ENGLISH · LOCAL PDF','Read English translation')+card('Continue Arabic reading','Choose a surah and ayah in Quran Nazra, or open an individual Juz PDF.','/quran-reading/#quran-reader','QURAN NAZRA','Open Quran Nazra')+'</div><aside class="learning-source"><strong>A simple reading routine</strong><p>Read a short Arabic passage, open the corresponding surah in the English PDF and note questions for your teacher. A translation conveys meanings and is distinct from the Arabic Quran.</p><p>Prefer Urdu? The <a href="/quran-reading/#quran-reader">Quran Nazra reader</a> has an optional Urdu switch, off by default.</p></aside></section>'
