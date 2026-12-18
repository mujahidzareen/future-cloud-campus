'use strict';
(()=>{
 const script=document.currentScript,assetBase=new URL('.',script.src),configURL=new URL('admissions-config.json',assetBase);
 let config={endpoint:'',analytics_enabled:false},consent={choice:'refused'},opener=null;
 try{consent=JSON.parse(localStorage.getItem('fcc-privacy-choice')||'null')||consent;}catch{}
 const dialog=document.querySelector('[data-privacy-dialog]');
 const allowedEvents=new Set(['view_programme','click_whatsapp','start_trial_form','generate_lead']);
 const track=name=>{if(!allowedEvents.has(name)||!config.analytics_enabled||consent.choice!=='allowed'||navigator.globalPrivacyControl||navigator.doNotTrack==='1')return;window.dispatchEvent(new CustomEvent('fcc:analytics',{detail:{event:name,version:1}}));};
 document.querySelectorAll('[data-privacy-open]').forEach(button=>button.addEventListener('click',()=>{opener=button;dialog?.showModal();dialog?.querySelector('button')?.focus();}));
 dialog?.addEventListener('close',()=>opener?.focus());
 dialog?.querySelectorAll('[data-consent-choice]').forEach(button=>button.addEventListener('click',()=>{consent={choice:button.dataset.consentChoice,version:config.privacy_version||'2026-12-16',updated:new Date().toISOString()};try{localStorage.setItem('fcc-privacy-choice',JSON.stringify(consent));}catch{}dialog.querySelector('[data-consent-status]').textContent=consent.choice==='allowed'?'Your optional measurement preference has been saved.':'Optional measurement is off.';}));
 document.querySelectorAll('[data-whatsapp]').forEach(a=>a.addEventListener('click',()=>track('click_whatsapp')));
 const safeQuery=new URLSearchParams(location.search);
 document.querySelectorAll('[data-local-clock]').forEach(clock=>{try{clock.textContent=new Intl.DateTimeFormat('en-GB',{timeZone:clock.dataset.localClock,weekday:'short',hour:'numeric',minute:'2-digit',timeZoneName:'short'}).format(new Date());}catch{clock.textContent='Confirm your local time zone with admissions.';}});
 async function configuration(){try{const r=await fetch(configURL,{cache:'no-cache'});if(r.ok)config={...config,...await r.json()};}catch{}return config;}
 const ready=configuration();
 if(document.querySelector('[data-track-programme]'))ready.then(()=>track('view_programme'));
 document.querySelectorAll('[data-enquiry-form]').forEach(form=>{
  const panel=form.closest('.audit-form-panel'),connection=panel.querySelector('[data-enquiry-connection]'),fields=form.querySelector('[data-enquiry-fields]'),error=panel.querySelector('[data-enquiry-error]'),submit=panel.querySelector('[data-enquiry-submit]'),success=panel.querySelector('[data-enquiry-success]');
  let csrf='',endpoint=null,inflight=false,started=false,key='';
  const data=()=>Object.fromEntries(new FormData(form).entries());
  const uuid=()=>crypto.randomUUID?crypto.randomUUID():[...crypto.getRandomValues(new Uint8Array(16))].map(x=>x.toString(16).padStart(2,'0')).join('');
  const labelFor=field=>field.closest('label')?.childNodes[0]?.textContent.trim().replace(/\s*\*$/,'')||'This field';
  const clearErrors=()=>{error.hidden=true;error.textContent='';form.querySelectorAll('[aria-invalid]').forEach(x=>{x.removeAttribute('aria-invalid');x.removeAttribute('aria-describedby');});form.querySelectorAll('[data-field-error]').forEach(x=>x.remove());};
  const fieldError=(name,message)=>{const field=form.elements.namedItem(name);if(!field||!field.focus)return;field.setAttribute('aria-invalid','true');const text=document.createElement('span');text.className='audit-field-error';text.dataset.fieldError='';text.id='field-error-'+name+'-'+form.dataset.enquiryKind;text.textContent=message;field.setAttribute('aria-describedby',text.id);field.closest('label')?.append(text);};
  const validate=()=>{clearErrors();let first=null;for(const field of form.querySelectorAll('input,select,textarea')){if(field.name==='website'||field.disabled)continue;let message='';if(field.required&&!String(field.value).trim())message='Please complete '+labelFor(field).toLowerCase()+'.';else if(field.type==='checkbox'&&field.required&&!field.checked)message='Please confirm that you are an adult and agree to the enquiry notice.';else if(field.name==='phone'&&!/^\+?[0-9 ()-]{7,30}$/.test(field.value.trim()))message='Enter a phone number with country code.';else if(field.type==='email'&&field.value&&!field.validity.valid)message='Enter a valid email address.';else if(field.minLength>0&&field.value.length<field.minLength)message='Please add at least '+field.minLength+' characters.';if(message){fieldError(field.name,message);first??=field;}}if(first){error.textContent='Please check the highlighted fields.';error.hidden=false;first.focus();return false;}return true;};
  const getToken=async(url=endpoint)=>{const r=await fetch(url,{credentials:'include',cache:'no-store',headers:{Accept:'application/json'}});const type=r.headers.get('content-type')||'';if(!type.includes('application/json'))throw new Error('Online enquiries are not available on this host yet. Please use an official contact option if listed.');const body=await r.json();if(!r.ok||body.ready!==true||typeof body.csrf!=='string')throw new Error(body.message||'Online enquiries are currently unavailable. Please try an official contact option if listed.');csrf=body.csrf;};
  // Editing and prefilling are local. Only enable direct submission after a successful handshake.
  const submitLabel=submit.textContent, note=submit.nextElementSibling, originalNote=note.textContent;
  const kind=form.dataset.enquiryKind;
  let whatsappUsed=false;
  const preset=(name,value)=>{
   const field=form.elements.namedItem(name);
   if(!field||field.value||!value)return;
   if(field.tagName==='SELECT'){
    const option=[...field.options].find(o=>o.value.toLowerCase()===value.toLowerCase());
    if(option)field.value=option.value;
   }else field.value=value.slice(0,field.maxLength);
  };
  form.elements.programme.value='';
  const course=safeQuery.get('course')||'';
  preset('programme',safeQuery.get('programme')||(/islamic/i.test(course)?'islamic-studies':/quran|qaida|tajweed|hifz/i.test(course)?'quran':'quran'));
  if(!form.elements.programme.value)form.elements.programme.value='quran';
  preset('country',safeQuery.get('country'));
  preset('level',safeQuery.get('level'));
  preset('message',safeQuery.get('goal'));
  try{preset('timezone',Intl.DateTimeFormat().resolvedOptions().timeZone);}catch{}
  fields.disabled=false;
  const whatsapp=form.closest('.audit-enquiry-layout')?.querySelector('a[data-whatsapp]');
  connection.textContent='Send your enquiry to Al-Huda Quran Academy admissions via WhatsApp.';
  submit.textContent='Send';
  note.textContent='Send opens WhatsApp with your details filled in. Review the message and tap Send in WhatsApp to finish.';
  note.id='send-instructions-'+kind;
  submit.setAttribute('aria-describedby',note.id);
  const openWhatsApp=()=>{
   if(!whatsapp||!/^https:\/\/wa\.me\/\d+\/?$/.test(whatsapp.href)){
    error.textContent='WhatsApp is unavailable. Please use the admissions email or phone number above.';
    error.hidden=false;
    error.focus();
    return;
   }
   whatsappUsed=true;
   const values=data();
   const labels={name:'Name',phone:'Phone',programme:'Programme',country:'Country',level:'Age or grade',email:'Email',message:'Message',timezone:'Time zone',availability:'Preferred time',referral:'Referral code'};
   values.programme=form.elements.programme.selectedOptions[0]?.textContent;
   const lines=[kind==='contact'?'Contact enquiry':'Free demo request'];
   lines.push('Al-Huda Quran Academy');
   const courseNames={"noorani-qaida": "Noorani Qaida", "quran-reading": "Quran Nazra", "tajweed": "Tajweed & Makharij", "quran-translation": "Quran Translation", "hifz": "Hifz-ul-Quran", "quran-tafsir": "Quran Tafsir", "islamic-studies": "Islamic Studies"};
   if(Object.hasOwn(courseNames,course))lines.push('Course: '+courseNames[course]);
   for(const [name,label] of Object.entries(labels)){
    if(values[name]?.trim())lines.push(label+': '+values[name].trim());
   }
   lines.push('I am an adult and agree to be contacted about this enquiry.');
   const url=new URL(whatsapp.href);
   url.searchParams.set('text',lines.join('\n'));
   window.open(url.href,'_blank','noopener,noreferrer');
  };
  ready.then(async()=>{
   if(!config.endpoint||whatsappUsed)return;
   try{
    const url=new URL(config.endpoint,assetBase);
    if(url.protocol!=='https:'&&!(url.protocol==='http:'&&['localhost','127.0.0.1'].includes(url.hostname)))return;
    await getToken(url);
    if(whatsappUsed)return;
    key=uuid();
    endpoint=url;
    submit.textContent=submitLabel;
    note.textContent=originalNote;
    connection.textContent='Secure enquiry connection is active. A request is followed by a separate confirmation of availability.';
    connection.classList.add('is-ready');
   }catch{ /* Keep WhatsApp available when the direct receiver is offline. */ }
  });
  form.addEventListener('input',()=>{if(!started&&!fields.disabled){started=true;track('start_trial_form');}});
  form.addEventListener('submit',async event=>{event.preventDefault();if(inflight||fields.disabled||!validate())return;
   if(!endpoint){openWhatsApp();return;}
   inflight=true;submit.disabled=true;const label=submit.textContent;submit.textContent='Sending enquiry…';clearErrors();const payload=data();payload.consent=form.elements.consent.checked;payload.kind=form.dataset.enquiryKind;payload.idempotency_key=key;payload.analytics_consent=consent.choice==='allowed'&&config.analytics_enabled;payload.source='website';payload.attribution={};for(const name of ['utm_source','utm_medium','utm_campaign']){const value=safeQuery.get(name);if(value)payload[name]=value.replace(/[^a-zA-Z0-9 _.-]/g,'').slice(0,80);}const controller=new AbortController(),timeout=setTimeout(()=>controller.abort(),20000);try{const r=await fetch(endpoint,{method:'POST',credentials:'include',headers:{'Content-Type':'application/json',Accept:'application/json','X-CSRF-Token':csrf},body:JSON.stringify(payload),signal:controller.signal});const body=await r.json();if(!r.ok||body.ok!==true){if(body.errors)for(const [name,message] of Object.entries(body.errors))fieldError(name,message);if(r.status===419)await getToken();throw new Error(body.message||'Your enquiry was not recorded. Please check the details and try again.');}if(!/^FCC-[A-Z0-9-]+$/.test(body.reference||''))throw new Error('The confirmation could not be verified. Please retry; your enquiry reference will not be duplicated.');panel.querySelector('[data-enquiry-reference]').textContent=body.reference;form.hidden=true;connection.hidden=true;success.hidden=false;success.focus();track('generate_lead');}catch(e){error.textContent=e.name==='AbortError'?'The connection took too long. Your entries are still here. Please retry; the same request will not be recorded twice.':e.message||'Unable to send your enquiry. Your entries are still here; please retry.';error.hidden=false;error.focus();}finally{clearTimeout(timeout);inflight=false;submit.disabled=false;submit.textContent=label;}});
 });
})();
