'use strict';
(()=>{
 const root=document.querySelector('[data-resource-viewer]');if(!root)return;
 const catalogue=new URL('resource-index.json',document.currentScript.src),assets=new URL('/future-cloud-campus/assets/',location.origin),query=new URLSearchParams(location.search);
 const title=root.querySelector('[data-resource-title]'),info=root.querySelector('[data-resource-info]'),status=root.querySelector('[data-resource-status]'),message=root.querySelector('[data-resource-message]'),progress=root.querySelector('[data-resource-progress]'),content=root.querySelector('[data-resource-content]'),download=root.querySelector('[data-resource-download]'),open=root.querySelector('[data-resource-open]'),retry=root.querySelector('[data-resource-retry]');
 const key=query.get('file');let resource=null,blobURL=null,busy=false,pageNumber=1,requestNumber=0;
 const url=value=>new URL(value,assets).href;
 const size=n=>n>=1e6?`${(n/1e6).toFixed(1)} MB`:`${Math.max(1,Math.round(n/1000))} KB`;
 const error=text=>{status.hidden=false;status.classList.add('is-error');message.textContent=text;retry.hidden=false;progress.hidden=true;};
 const ready=()=>{status.hidden=true;status.classList.remove('is-error');content.hidden=false;retry.hidden=true;};
 async function fullRecord(){
  const r=await fetch(catalogue,{cache:'no-cache'});
  if(!r.ok)throw Error('The resource library could not load.');
  const item=(await r.json())[key];
  if(!item)throw Error('This resource was not found.');
  return item;
 }
 async function pdf(){
  const base=url(resource.fast.base);
  let total=resource.fast.pages;
  if(!Number.isInteger(total)){
   const r=await fetch(new URL('pages.json',base));
   if(!r.ok)throw Error('The page index could not load.');
   total=(await r.json()).pages?.length;
  }
  if(!total)throw Error('No reading pages were found.');
  const tools=document.createElement('div');tools.className='resource-page-controls';tools.setAttribute('aria-label','PDF page controls');
  const prev=document.createElement('button'),next=document.createElement('button'),zoom=document.createElement('button'),number=document.createElement('input'),label=document.createElement('label'),count=document.createElement('span'),viewport=document.createElement('div'),picture=document.createElement('img'),textToggle=document.createElement('button'),transcript=document.createElement('pre'),pageStatus=document.createElement('p');
  for(const b of [prev,next,zoom,textToggle]){b.type='button';b.className='btn secondary';}
  prev.textContent='Previous';next.textContent='Next';zoom.textContent='Zoom in';textToggle.textContent='Page text';textToggle.setAttribute('aria-expanded','false');
  number.type='number';number.min='1';number.max=String(total);number.inputMode='numeric';number.setAttribute('aria-label','Page number');label.append('Page ',number);count.textContent=' of '+total;
  tools.append(prev,label,count,next,zoom,textToggle);viewport.className='resource-page-viewport';picture.className='resource-pdf-page';picture.decoding='async';picture.fetchPriority='high';viewport.append(picture);transcript.className='resource-page-text';transcript.hidden=true;transcript.dir='auto';pageStatus.className='resource-page-status';pageStatus.setAttribute('role','status');
  content.replaceChildren(tools,pageStatus,viewport,transcript);content.hidden=false;
  async function go(value){
   pageNumber=Math.max(1,Math.min(total,Math.trunc(Number(value))||1));const current=++requestNumber,p=pageNumber,file=`p${String(p).padStart(4,'0')}`;number.value=String(p);prev.disabled=p===1;next.disabled=p===total;transcript.hidden=true;textToggle.setAttribute('aria-expanded','false');pageStatus.textContent='Opening page '+p+'…';
   picture.alt=`${resource.title} — page ${p} of ${total}`;viewport.scrollTo(0,0);
   picture.onload=()=>{if(current!==requestNumber)return;ready();pageStatus.textContent=`Page ${p} of ${total}`;performance.mark('fcc-resource-visible');if(p<total&&!navigator.connection?.saveData){const prefetch=new Image();prefetch.fetchPriority='low';prefetch.src=new URL(`p${String(p+1).padStart(4,'0')}.webp`,base).href;}};
   picture.onerror=()=>{if(current===requestNumber)error('This page could not load. Check your connection and choose Try again.');};picture.src=new URL(file+'.webp',base).href;
   const locationURL=new URL(location.href);locationURL.searchParams.set('page',String(p));history.replaceState(null,'',locationURL);
  }
  prev.addEventListener('click',()=>go(pageNumber-1));next.addEventListener('click',()=>go(pageNumber+1));number.addEventListener('change',()=>go(number.value));number.addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();go(number.value);}});
  zoom.addEventListener('click',()=>{const expanded=viewport.classList.toggle('is-zoomed');zoom.textContent=expanded?'Fit page':'Zoom in';zoom.setAttribute('aria-pressed',String(expanded));});
  textToggle.addEventListener('click',async()=>{if(!transcript.hidden){transcript.hidden=true;textToggle.setAttribute('aria-expanded','false');return;}const p=pageNumber;transcript.textContent='Opening page text…';transcript.hidden=false;textToggle.setAttribute('aria-expanded','true');try{const r=await fetch(new URL(`p${String(p).padStart(4,'0')}.txt`,base),{cache:'force-cache'});if(!r.ok)throw Error();const text=await r.text();if(p===pageNumber)transcript.textContent=text||'This page is an image. Use the full PDF or ask the teaching team for an accessible explanation.';}catch{transcript.textContent='Page text is unavailable. Please use the visual page or contact the teaching team.';}});
  tools.addEventListener('keydown',e=>{if(['INPUT','TEXTAREA','SELECT'].includes(e.target.tagName))return;if(e.key==='ArrowRight'){e.preventDefault();go(pageNumber+1);}if(e.key==='ArrowLeft'){e.preventDefault();go(pageNumber-1);}});
  await go(query.get('page')||resource.fast.startPage||1);
 }
 async function show(){
  ++requestNumber;status.hidden=false;status.classList.remove('is-error');progress.hidden=true;retry.hidden=true;content.replaceChildren();content.hidden=true;
  try{
   if(!/^[a-f0-9]{24}$/.test(key||''))throw Error('Choose a resource from the library to open it here.');
   const preview=window.fccPreview?.key===key?window.fccPreview:null;
   resource=preview?.record||await fullRecord();
   title.textContent=resource.title;document.title=`${resource.title} | Al-Huda Resource Reader`;info.textContent=resource.fast?.kind==='pdf'?('Reading copy · '+resource.fast.pages+' pages'):`${resource.mime==='application/pdf'?'PDF learning copy':resource.mime.startsWith('video/')?'Video':'Image'} · ${size(resource.bytes)}`;download.hidden=false;download.href='?file='+key+'&download=1';download.textContent='Download file';open.hidden=true;
   const support=root.querySelector('[data-reader-support]');
   if(support)support.hidden=resource.mime!=='application/pdf';
   message.textContent='Opening your resource…';
   if(resource.fast?.kind==='pdf'){await pdf();}
   else if(resource.fast?.kind==='video'){
    const video=preview?.video||document.createElement('video');
    if(preview)delete preview.video;
    video.controls=true;
    video.playsInline=true;
    video.setAttribute('aria-label',resource.title);
    const loaded=()=>{
     if(!content.contains(video))return;
     ready();
     performance.mark('fcc-resource-visible');
    };
    const failed=()=>{
     if(content.contains(video))error('This video could not load. Please retry or download the file.');
    };
    video.addEventListener('loadedmetadata',loaded,{once:true});
    video.addEventListener('error',failed,{once:true});
    content.append(video);
    content.hidden=false;
    if(!video.getAttribute('src')){
     video.preload='metadata';
     video.poster=url(resource.fast.base+'poster.webp');
     video.src=url(resource.fast.video||resource.fast.base+'video.mp4');
    }else if(video.error)failed();
    else if(video.readyState>=1)loaded();
   }else if(resource.mime.startsWith('image/')){
    const image=document.createElement('img');image.alt=resource.title;image.decoding='async';image.fetchPriority='high';image.onload=()=>{ready();performance.mark('fcc-resource-visible');};image.onerror=()=>error('This picture could not load. Please retry.');image.src=resource.fast?url(resource.fast.base+'image.webp'):resource.parts[0].url;content.append(image);
   }else throw Error('Please select a resource from the library.');
   if(query.get('download')==='1'&&!busy)save();
  }catch(e){error(e.message||'This resource could not open. Please try again.');}
 }
 // Make a printable reading copy out of the same self-hosted pages used by the reader.
 // Keep a bounded number of pages in memory while decoding the book.
 async function printable(record){
  const parts=[],positions=[0],total=record.fast.pages;
  let bytes=0;
  const append=part=>{
   parts.push(part);
   bytes+=typeof part==='string'?part.length:part.size;
  };
  const object=(id,value)=>{
   positions[id]=bytes;
   append(id+' 0 obj\n'+value+'\nendobj\n');
  };
  append('%PDF-1.4\n');
  object(1,'<< /Type /Catalog /Pages 2 0 R >>');
  const pages=Array.from({length:total},(_,i)=>(3+3*i)+' 0 R');
  object(2,'<< /Type /Pages /Count '+total+' /Kids ['+pages.join(' ')+'] >>');
  const canvas=document.createElement('canvas');
  const ctx=canvas.getContext('2d',{alpha:false});
  async function read(n){
   const link=url(record.fast.base+'p'+String(n).padStart(4,'0')+'.webp');
   for(let round=0;round<3;round++){
    try{
     const response=await fetch(link,{cache:'force-cache'});
     if(response.ok)return await response.blob();
    }catch{}
   }
   return null;
  }
  const queue=[];
  for(let n=1;n<=Math.min(total,5);n++)queue.push(read(n));
  for(let n=1;n<=total;n++){
   download.textContent='Preparing PDF '+n+' / '+total;
   const blob=await queue.shift();
   if(n+5<=total)queue.push(read(n+5));
   if(!blob)throw Error('Could not load page '+n+'. Try downloading again.');
   const image=new Image();
   image.src=URL.createObjectURL(blob);
   try{
    await image.decode();
    canvas.width=image.naturalWidth;
    canvas.height=image.naturalHeight;
    ctx.drawImage(image,0,0);
   }finally{URL.revokeObjectURL(image.src);}
   const jpg=await new Promise(resolve=>canvas.toBlob(resolve,'image/jpeg',.89));
   if(!jpg)throw Error('Unable to prepare this PDF on your device.');
   const id=3*n,w=canvas.width,h=canvas.height;
   const a=w>=h?842:595,b=Number((a*h/w).toFixed(2));
   object(id,'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 '+a+' '+b+'] /Resources << /XObject << /Im '+(id+1)+' 0 R >> >> /Contents '+(id+2)+' 0 R >>');
   positions[id+1]=bytes;
   append((id+1)+' 0 obj\n<< /Type /XObject /Subtype /Image /Width '+w+' /Height '+h+' /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length '+jpg.size+' >>\nstream\n');
   append(jpg);
   append('\nendstream\nendobj\n');
   const draw='q '+a+' 0 0 '+b+' 0 0 cm /Im Do Q\n';
   object(id+2,'<< /Length '+draw.length+' >>\nstream\n'+draw+'endstream');
  }
  const xref=bytes;
  append('xref\n0 '+positions.length+'\n0000000000 65535 f \n');
  for(const offset of positions.slice(1))append(String(offset).padStart(10,'0')+' 00000 n \n');
  append('trailer\n<< /Size '+positions.length+' /Root 1 0 R >>\nstartxref\n'+xref+'\n%%EOF\n');
  return new Blob(parts,{type:'application/pdf'});
 }
 async function save(){
  if(busy||!resource)return;
  busy=true;
  download.setAttribute('aria-disabled','true');
  const before=download.textContent;
  try{
   const record=await fullRecord();
   const a=document.createElement('a');
   const isPDF=record.fast.kind==='pdf';
   if(isPDF){
    if(!blobURL)blobURL=URL.createObjectURL(await printable(record));
    a.href=blobURL;
   }else a.href=url(record.localFile);
   a.download=record.title.replace(/[^\p{L}\p{N} -]/gu,'').slice(0,110)+'.'+record.filename.split('.').pop();
   download.href=a.href;
   download.download=a.download;
   document.body.append(a);
   a.click();
   a.remove();
   if(isPDF)info.textContent='PDF ready. Tap Download file again if needed.';
  }catch(e){
   info.textContent='Could not prepare the download. Please try again.';
  }finally{
   busy=false;
   download.removeAttribute('aria-disabled');
   download.textContent=before;
  }
 }
 download.addEventListener('click',e=>{if(!download.download){e.preventDefault();save();}});
 retry.addEventListener('click',show);
 show();
})();
