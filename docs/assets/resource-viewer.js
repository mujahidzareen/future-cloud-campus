'use strict';
(()=>{
 const root=document.querySelector('[data-resource-viewer]');if(!root)return;
 const manifestURL=new URL('resource-index.json',document.currentScript.src);
 const title=root.querySelector('[data-resource-title]'),info=root.querySelector('[data-resource-info]'),status=root.querySelector('[data-resource-status]'),message=root.querySelector('[data-resource-message]'),progress=root.querySelector('[data-resource-progress]'),content=root.querySelector('[data-resource-content]'),download=root.querySelector('[data-resource-download]'),open=root.querySelector('[data-resource-open]'),retry=root.querySelector('[data-resource-retry]');
 const query=new URLSearchParams(location.search);let currentURL=null,working=false;
 const size=n=>n>=1e6?`${(n/1e6).toFixed(1)} MB`:`${Math.max(1,Math.round(n/1000))} KB`;
 async function load(){
  if(working)return;working=true;status.hidden=false;status.classList.remove('is-error');retry.hidden=true;progress.value=0;content.hidden=true;download.hidden=true;open.hidden=true;content.replaceChildren();
  if(currentURL){URL.revokeObjectURL(currentURL);currentURL=null;}
  try{
   const key=query.get('file');if(!/^[a-f0-9]{24}$/.test(key||''))throw new Error('Choose a resource from the library to open it here.');
   const response=await fetch(manifestURL,{cache:'no-cache'});if(!response.ok)throw new Error('The resource library could not load. Please try again.');
   const index=await response.json(),r=index[key];if(!r)throw new Error('This resource was not found. Please choose it again from the library.');
   title.textContent=r.title;document.title=`${r.title} | FCC Resource Reader`;info.textContent=`${r.mime==='application/pdf'?'PDF':r.mime.startsWith('video/')?'Video':'Image'} · ${size(r.bytes)} · Original resource`;
   message.textContent=`Opening ${r.title}… Larger files may take a moment.`;
   let received=0;const chunks=[];
   for(const part of r.parts){
    const result=await fetch(part.url,{cache:'force-cache',credentials:'omit'});if(!result.ok)throw new Error('This file could not load. Check your connection and try again.');
    let partBytes=0;
    if(result.body){const reader=result.body.getReader();while(true){const {done,value}=await reader.read();if(done)break;chunks.push(value);received+=value.byteLength;partBytes+=value.byteLength;progress.value=Math.min(100,received/r.bytes*100);message.textContent=`Loading your resource: ${size(received)} of ${size(r.bytes)}`;}}
    else{const value=new Uint8Array(await result.arrayBuffer());chunks.push(value);received+=value.byteLength;partBytes=value.byteLength;progress.value=received/r.bytes*100;}
    if(partBytes!==part.bytes)throw new Error('The file download was incomplete. Please try again.');
   }
   if(received!==r.bytes)throw new Error('The file download was incomplete. Please try again.');
   const blob=new Blob(chunks,{type:r.mime});currentURL=URL.createObjectURL(blob);
   download.href=currentURL;download.download=r.title.replace(/[^\p{L}\p{N} -]/gu,'').trim().slice(0,110)+'.'+r.filename.split('.').pop();download.hidden=false;open.href=currentURL;open.hidden=false;
   let media;
   if(r.mime==='application/pdf'){media=document.createElement('iframe');media.title=r.title;media.src=currentURL+'#view=FitH';}
   else if(r.mime.startsWith('image/')){media=document.createElement('img');media.alt=r.title;media.src=currentURL;}
   else if(r.mime.startsWith('video/')){media=document.createElement('video');media.controls=true;media.playsInline=true;media.preload='metadata';media.setAttribute('aria-label',r.title);media.src=currentURL;}
   else throw new Error('Use Download to save this file.');
   content.append(media);content.hidden=false;status.hidden=true;
   if(query.get('download')==='1')download.click();
  }catch(error){status.classList.add('is-error');message.textContent=error.message||'Something went wrong while opening this file.';retry.hidden=false;}
  finally{working=false;}
 }
 retry.addEventListener('click',load);load();
})();
