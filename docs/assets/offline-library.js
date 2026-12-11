'use strict';
document.querySelectorAll('[data-offline-library]').forEach(library=>{
 const form=library.querySelector('[data-offline-filters]'),search=form.querySelector('[data-offline-search]'),type=form.querySelector('[data-offline-type]'),cards=[...library.querySelectorAll('[data-offline-file]')],count=library.querySelector('[data-offline-count]'),empty=library.querySelector('[data-offline-empty]'),pagination=library.querySelector('[data-offline-pagination]'),prev=library.querySelector('[data-offline-prev]'),next=library.querySelector('[data-offline-next]'),label=library.querySelector('[data-offline-page]');
 const perPage=24;let page=0,results=cards;
 const show=(focus=false)=>{
  const total=results.length,pages=Math.max(1,Math.ceil(total/perPage));page=Math.max(0,Math.min(pages-1,page));const visible=new Set(results.slice(page*perPage,(page+1)*perPage));cards.forEach(card=>card.hidden=!visible.has(card));
  count.textContent=total?`Showing ${page*perPage+1}–${Math.min((page+1)*perPage,total)} of ${total} resources.`:'No matching resources.';empty.hidden=!!total;pagination.hidden=total<=perPage;prev.disabled=page===0;next.disabled=page>=pages-1;label.textContent=`Page ${page+1} of ${pages}`;
  if(focus){count.tabIndex=-1;count.focus({preventScroll:true});count.scrollIntoView({block:'start',behavior:'auto'});}
 };
 const filter=()=>{const query=search.value.trim().toLocaleLowerCase(),kind=type.value;results=cards.filter(card=>(kind==='all'||card.dataset.kind===kind)&&card.dataset.search.includes(query));page=0;show();};
 form.hidden=false;form.addEventListener('submit',e=>e.preventDefault());search.addEventListener('input',filter);type.addEventListener('change',filter);form.addEventListener('reset',()=>{search.value='';type.value='all';filter();});prev.addEventListener('click',()=>{page--;show(true);});next.addEventListener('click',()=>{page++;show(true);});show();
});
