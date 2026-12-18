(()=>{
'use strict';
const header=document.getElementById('nav-links');
if (!header || !window.HTMLDialogElement || !HTMLDialogElement.prototype.showModal) return;
const mobile=matchMedia('(max-width:1099px)');
const root=new URL(header.querySelector('a').href);
const academy=document.body.classList.contains('alhuda');
const dock=document.createElement('nav');
dock.setAttribute('aria-label','Mobile navigation');
dock.className='campus-dock';
const items=[
 ['Home','','<path d="m3 10 9-7.5 9 7.5v10a1.5 1.5 0 0 1-1.5 1.5H15v-9H9v9H4.5A1.5 1.5 0 0 1 3 20Z"/>'],
 ['Pricing','pricing/','<path d="M3 4a1 1 0 0 1 1-1h7.4c.6 0 1.1.2 1.5.6l8 8a2 2 0 0 1 0 2.8l-6.5 6.5a2 2 0 0 1-2.8 0l-8-8c-.4-.4-.6-.9-.6-1.5Z"/><circle cx="8" cy="8" r="1.6"/>'],
 ['Courses',academy?'#courses':'subjects/','<path d="M12 6Q8 3 2 3v15c4 0 7.5 1 10 3 2.5-2 6-3 10-3V3q-6 0-10 3Zm0 0v15"/>'],
 ['More',null,'<path d="M3 6h17M3 14h11"/>']
];
const tabs=items.map(([title,url,art])=>{
 const element=document.createElement(url===null?'button':'a');
 if(url===null)element.type='button';
 else element.href=new URL(url,root).href;
 element.innerHTML='<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">'+art+'</svg><span>'+title+'</span>';
 dock.append(element);
 return element;
});
const more=tabs[3],panel=document.createElement('dialog');
panel.id='campus-more';
panel.setAttribute('aria-labelledby','more-heading');
more.setAttribute('aria-controls',panel.id);
more.setAttribute('aria-expanded','false');
more.setAttribute('aria-haspopup','dialog');
panel.innerHTML='<div class="more-head"><h2 id="more-heading">More</h2><button type="button" aria-label="Close menu" autofocus>×</button></div><nav aria-label="More pages"></nav>';
const links=panel.querySelector('nav');
const seen=new Set(tabs.slice(0,3).map(a=>a.href));
const candidates=[...header.querySelectorAll('a'),...document.querySelectorAll('.quick-help a,.footer-main a[href*="/ords/"]')];
for(const a of candidates){
 if(seen.has(a.href) || (a.pathname===tabs[1].pathname && a.hash)) continue;
 seen.add(a.href);
 const link=document.createElement('a');
 link.href=a.href;
 link.textContent=a.textContent.trim();
 if(a.target==='_blank'){link.target='_blank';link.rel='noopener noreferrer';}
 if(link.origin===location.origin && link.pathname===location.pathname)link.setAttribute('aria-current','page');
 links.append(link);
}
document.body.append(dock,panel);
const refresh=()=>{
 const path=location.pathname.replace(/index\.html$/,'');
 const course=academy?/^(noorani-qaida|quran-reading|quran-translation|tajweed|hifz|islamic-studies|quran-tafsir)\//:/^(subjects|academics|mathematics|physics|chemistry|biology|science|english|humanities|computer-it|logical-reasoning|languages|business-economics|test-prep)\//;
 const rel=path.slice(root.pathname.length);
 const current=(!rel&&academy&&location.hash==='#courses')||course.test(rel)?2:!rel?0:/^(pricing|custom-package)\//.test(rel)?1:3;
 tabs.forEach((el,i)=>{el.classList.toggle('selected',current===i);if(current===i&&i<3)el.setAttribute('aria-current',el.pathname===path?'page':'location');else el.removeAttribute('aria-current')});
};
function close(){if(panel.open)panel.close();}
more.addEventListener('click',()=>{
 panel.showModal();
 more.setAttribute('aria-expanded','true');
 document.documentElement.classList.add('campus-sheet-open');
 links.scrollTop=0;
});
panel.querySelector('button').addEventListener('click',close);
panel.addEventListener('click',e=>{
 const b=panel.getBoundingClientRect();
 if(e.target.closest('a') || (e.target===panel && (e.clientY<b.top||e.clientX<b.left||e.clientX>b.right||e.clientY>b.bottom)))close();
});
panel.addEventListener('close',()=>{
 document.documentElement.classList.remove('campus-sheet-open');
 more.setAttribute('aria-expanded','false');
});
mobile.addEventListener('change',()=>{if(!mobile.matches)close();});
window.addEventListener('hashchange',refresh);
window.addEventListener('pageshow',()=>{close();refresh();});
window.addEventListener('pagehide',close);
refresh();
document.documentElement.classList.add('campus-tabs-ready');
})();