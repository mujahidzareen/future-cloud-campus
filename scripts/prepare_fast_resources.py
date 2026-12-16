"""Build small page previews, branded PDF learning copies and seekable video files.

Original imports stay immutable. Publisher/author/copyright credits are preserved.
"""
import argparse, concurrent.futures, csv, hashlib, io, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path
import fitz
from PIL import Image, ImageOps
import pikepdf

ROOT=Path(__file__).resolve().parents[1]
PUBLIC_CONTACT=json.loads((ROOT/'site_content.json').read_text())['admissions']
CHUNK=40_000_000
CONTACT=re.compile(r'(?:https?://|www\.)[^\s<>|]+|[A-Z0-9_.+\-]+@[A-Z0-9.\-]+\.[A-Z]{2,}|(?<![\w])(?:[A-Z0-9\-]+\.)+(?:com|org|net|uk|pk|ca|info|co\.za|com\.my)(?:/[^\s<>|]*)?|\+\s*\(?\d[\d ()\-]{8,}\d',re.I)
PHONE=re.compile(r'(?<!\w)(?:\+?\(?\d{1,3}\)?[ .-]?)?(?:\d[ .()-]?){9,14}\d(?!\w)')
PROTECTED=re.compile(r'copyright|all rights|rights reserved|©|\blicen[sc]e\b|\bISBN\b|image credit|photo credit|illustration credit|source credit|translated by|written by|compiled by|author\b',re.I)
OWN=('futurecloudcampus.com','alhudaquranacademy.uk','923370186360')

def sha(path):
    with Path(path).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def source_file(r,store,local,temp):
    name=Path(r['asset']).name
    if local:
        path=local/name
        if not path.exists():raise FileNotFoundError(path)
    else:
        path=temp/name
        count=(r['bytes']+CHUNK-1)//CHUNK
        with path.open('wb') as out:
            for n in range(count):
                f=store/'files'/(name+(f'.part-{n+1:02}' if count>1 else ''))
                with f.open('rb') as src:shutil.copyfileobj(src,out,1024*1024)
    if path.stat().st_size!=r['bytes'] or sha(path)!=r['sha256']:raise ValueError('Original integrity mismatch: '+name)
    return path

def contact_line(text):
    if any(x in text.lower().replace(' ','') for x in OWN):return False
    return bool(CONTACT.search(text) or (re.search(r'phone|tel\b|fax|whatsapp|mobile|call|UAN',text,re.I) and PHONE.search(text)))

def ocr_lines(page,clip,temp):
    margin=clip.height<page.rect.height*.5
    # Oversized scans sometimes encode device pixels as PDF points. Bound the
    # actual OCR bitmap, keeping the coordinate transform for redaction boxes.
    scale=min(3 if margin else 1.8,1600/clip.width,2200/clip.height)
    pix=page.get_pixmap(matrix=fitz.Matrix(scale,scale),clip=clip,alpha=False)
    path=temp/'ocr.ppm';pix.save(path)
    run=subprocess.run(['tesseract',str(path),'stdout','-l','eng','--psm','6' if margin else '11','tsv'],capture_output=True,text=True,timeout=30,env=dict(os.environ,OMP_THREAD_LIMIT='1'))
    if run.returncode:raise RuntimeError('OCR failed')
    groups={}
    for x in csv.DictReader(io.StringIO(run.stdout),delimiter='\t'):
        try:
            if not x.get('text','').strip() or float(x['conf'])<35:continue
            key=(x['block_num'],x['par_num'],x['line_num']);groups.setdefault(key,[]).append(x)
        except (ValueError,KeyError,TypeError):continue
    lines=[]
    for words in groups.values():
        text=' '.join(w['text'] for w in words)
        if not contact_line(text):continue
        matched=[w for w in words if CONTACT.search(w['text']) or PHONE.search(w['text'])]
        if matched:words=matched
        x=min(int(w['left']) for w in words);y=min(int(w['top']) for w in words)
        x1=max(int(w['left'])+int(w['width']) for w in words);y1=max(int(w['top'])+int(w['height']) for w in words)
        lines.append((text,fitz.Rect(clip.x0+x/scale,clip.y0+y/scale,clip.x0+x1/scale,clip.y0+y1/scale)))
    return lines

def safe_redactions(page,number,total,temp,key):
    lines=[];all_text=[]
    data=page.get_text('dict',flags=fitz.TEXTFLAGS_DICT & ~fitz.TEXT_PRESERVE_IMAGES)
    for b in data['blocks']:
        for line in b.get('lines',[]):
            text=''.join(s['text'] for s in line['spans']);all_text.append(text)
            if contact_line(text):lines.append((text,fitz.Rect(line['bbox']),'text'))
    text='\n'.join(all_text)
    # OCR the margins of scanned pages, plus complete opening/closing pages.
    clips=[]
    if number<2 or number==total-1:clips=[page.rect,fitz.Rect(0,page.rect.height*.76,page.rect.width,page.rect.height)]
    elif len(text.strip())<80 and not any(contact_line(x) for x in all_text):clips=[fitz.Rect(0,0,page.rect.width,page.rect.height*.17),fitz.Rect(0,page.rect.height*.78,page.rect.width,page.rect.height)]
    for clip in clips:
        for line,rect in ocr_lines(page,clip,temp):lines.append((line,rect,'ocr'))
    rules=json.loads((ROOT/'pdf_contact_redactions.json').read_text()).get(key,{}).get(str(number+1),[])
    for rule in rules:lines.append((rule['reason'],fitz.Rect(rule['rect']),'reviewed region'))
    removed=[];retained=[];rects=[]
    for line,rect,method in lines:
        # Credit/legal statements are never relabelled as FCC authorship.
        nearby=' '.join(page.get_textbox(fitz.Rect(max(0,rect.x0-15),max(0,rect.y0-10),min(page.rect.width,rect.x1+15),min(page.rect.height,rect.y1+10))).split())
        if PROTECTED.search(line+' '+nearby):retained.append({'page':number+1,'text':line,'reason':'publisher/copyright/author credit'});continue
        rect=rect & page.rect
        if rect.is_empty:continue
        rects.append(rect)
        # Match the local page background; this avoids white patches on tinted pages.
        sample=page.get_pixmap(matrix=fitz.Matrix(.4,.4),clip=fitz.Rect(max(0,rect.x0-4),max(0,rect.y0-3),min(page.rect.width,rect.x1+4),min(page.rect.height,rect.y1+3)),alpha=False)
        im=Image.frombytes('RGB',(sample.width,sample.height),sample.samples)
        colour=max(im.quantize(colors=16).convert('RGB').getcolors(im.width*im.height),key=lambda item:item[0])[1]
        background=tuple(v/255 for v in colour)
        page.add_redact_annot(rect+(-1.2,-1.2,1.2,1.2),fill=background,cross_out=False)
        removed.append({'page':number+1,'text':line,'method':method,'bbox':list(rect)})
    if rects:
        original_images={x[0] for x in page.get_images(full=True)}
        page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_PIXELS,graphics=0,text=0)
        # Redacted scanned pictures become lossless bitmaps; keep full resolution
        # while encoding those replacement images at high JPEG quality.
        for item in page.get_images(full=True):
            if item[0] in original_images:continue
            pix=fitz.Pixmap(page.parent,item[0])
            if pix.alpha or pix.colorspace is None:continue
            if pix.colorspace.n!=3:pix=fitz.Pixmap(fitz.csRGB,pix)
            image=Image.frombytes('RGB',(pix.width,pix.height),pix.samples)
            stream=io.BytesIO();image.save(stream,'JPEG',quality=95,subsampling=0,optimize=True)
            page.replace_image(item[0],stream=stream.getvalue())
        for a in page.get_links():
            if any(fitz.Rect(a['from']).intersects(r) for r in rects):page.delete_link(a)
    return removed,retained,text

def credit_names(removed):
    names=[]
    for row in removed:
        for match in CONTACT.finditer(row['text']):
            if '@' in match.group(0):continue
            token=match.group(0).lower().split('@')[-1].removeprefix('https://').removeprefix('http://').removeprefix('www.').split('/')[0]
            if '.' not in token or not re.search('[a-z]',token):continue
            stem=token.split('.')[0].replace('-',' ').replace('_',' ').strip()
            if stem not in names:names.append(stem)
    return names

def pdf_resource(r,source,folder,pdf_store,temp):
    document=fitz.open(source);out=fitz.open();removed=[];retained=[];page_texts=[]
    original_meta=document.metadata
    first_content=next((n+1 for n,p in enumerate(document) if p.get_contents()),1)
    for n,page in enumerate(document):
        changes,kept,text=safe_redactions(page,n,len(document),temp,r['sha256'][:24])
        removed.extend(changes);retained.extend(kept);page_texts.append(text)
    # Keep scanned learning text at a useful print resolution while reducing
    # oversized raster streams. Vector text and publisher credits stay intact.
    optimised=set()
    for page in document:
        for item in page.get_images(full=True):
            xref=item[0]
            if xref in optimised or item[2]<500 or item[3]<500:continue
            optimised.add(xref)
            # Avoid dropping transparency or flattening special PDF image types.
            if item[1] or item[5] not in ('DeviceRGB','DeviceGray','DeviceCMYK'):continue
            try:
                raw=document.extract_image(xref)
            except (RuntimeError, ValueError, fitz.mupdf.FzErrorArgument):
                continue
            if not raw or raw.get('smask') or len(raw['image'])<40_000:continue
            try:
                with Image.open(io.BytesIO(raw['image'])) as original:
                    if original.mode not in ('RGB','L','CMYK'):continue
                    image=original.convert('RGB');image.thumbnail((1800,2500),Image.Resampling.LANCZOS)
                    stream=io.BytesIO();image.save(stream,'JPEG',quality=86,subsampling=0,optimize=True)
                    if len(stream.getvalue())<len(raw['image'])*.94:page.replace_image(xref,stream=stream.getvalue())
            except (OSError,ValueError):continue
    cleaned=temp/'cleaned.pdf'
    document.save(cleaned,garbage=2,deflate=True);document.close()
    document=fitz.open(cleaned)
    for n,page in enumerate(document):
        new=out.new_page(width=page.rect.width,height=page.rect.height+52)
        if page.get_contents():
            new.show_pdf_page(fitz.Rect(0,0,page.rect.width,page.rect.height),document,n)
        new.draw_rect(fitz.Rect(0,page.rect.height,page.rect.width,page.rect.height+52),fill=(.95,.97,1),color=None)
        lines=['Future Cloud Campus | Al-Huda Quran Academy',PUBLIC_CONTACT['phone_display']+' | '+PUBLIC_CONTACT['email'],PUBLIC_CONTACT['quran_email']+' | Learning support copy; original authorship retained']
        for i,line in enumerate(lines):
            font=min(8,(page.rect.width-24)/max(1,fitz.get_text_length(line,fontname='helv',fontsize=1)))
            new.insert_text((12,page.rect.height+12+i*12),line,fontsize=font,fontname='helv',color=(.08,.18,.3))
    names=credit_names(removed)
    if names:
        # Preserve the source identities when a bare contact-only URL was removed.
        credits='Original source credits: '+', '.join(names)+'. FCC adds learning-support contacts and does not claim authorship.'
        first=out[0];first.insert_textbox(fitz.Rect(12,first.rect.height-14,first.rect.width-12,first.rect.height-1),credits,fontsize=4.9,fontname='helv',color=(.2,.3,.4))
    out.set_metadata({k:v for k,v in original_meta.items() if k in ('title','author','subject','keywords','creator','producer','creationDate','modDate')})
    out.set_metadata({**out.metadata,'subject':(out.metadata.get('subject') or '')+' | FCC/Al-Huda learning support copy. Original author/publisher credits retained.'})
    draft=temp/'branded.pdf';out.save(draft,garbage=2,deflate=True);out.close();document.close()
    final=pdf_store/(r['sha256'][:24]+'.pdf');final.parent.mkdir(parents=True,exist_ok=True)
    with pikepdf.open(draft) as q:q.save(final,linearize=True,compress_streams=True)
    check=fitz.open(final)
    if len(check)!=len(page_texts):raise ValueError('PDF page count changed')
    pages=[]
    for n,page in enumerate(check):
        image=page.get_pixmap(matrix=fitz.Matrix(1000/page.rect.width,1000/page.rect.width),alpha=False)
        im=Image.frombytes('RGB',(image.width,image.height),image.samples)
        target=folder/f'p{n+1:04}.webp';quality=76
        while True:
            im.save(target,'WEBP',quality=quality,method=2)
            if target.stat().st_size<=180_000 or quality<=54:break
            quality-=8
        text=page.get_text(clip=fitz.Rect(0,0,page.rect.width,page.rect.height-52)).strip();(folder/f'p{n+1:04}.txt').write_text(text,encoding='utf-8')
        pages.append({'width':image.width,'height':image.height,'bytes':target.stat().st_size})
    check.close()
    report={'pages':len(pages),'removed_contacts':removed,'preserved_notices':retained,'source_credit_names':names,'pdf_sha256':sha(final),'pdf_bytes':final.stat().st_size,'linearized':True}
    (folder/'pages.json').write_text(json.dumps({'title':r['title'],'pages':pages}))
    return {'kind':'pdf','pages':len(pages),'startPage':first_content,'bytes':final.stat().st_size,'sha256':sha(final),'filename':final.name},report

def video_resource(r,source,folder,temp):
    output=folder/'video.mp4'
    probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(source)],text=True))
    video=next(s for s in probe['streams'] if s['codec_type']=='video');audio=[s for s in probe['streams'] if s['codec_type']=='audio']
    args=['ffmpeg','-nostdin','-v','error','-y','-i',str(source)]
    if video['codec_name']=='h264' and all(s['codec_name']=='aac' for s in audio):args+=['-c','copy']
    else:args+=['-c:v','libx264','-crf','24','-preset','fast','-pix_fmt','yuv420p','-c:a','aac','-b:a','96k']
    subprocess.run(args+['-movflags','+faststart',str(output)],check=True)
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',str(output),'-frames:v','1','-vf','scale=640:-2',str(folder/'poster.webp')],check=True)
    raw=output.read_bytes()[:1024*1024]
    if b'moov' not in raw:raise ValueError('Video metadata is not at the beginning')
    return {'kind':'video','bytes':output.stat().st_size,'sha256':sha(output),'duration':float(probe['format'].get('duration',0))},{'faststart':True,'bytes':output.stat().st_size,'source_codec':video['codec_name']}

def image_resource(r,source,folder,temp):
    with Image.open(source) as original:
        im=ImageOps.exif_transpose(original).convert('RGB');im.thumbnail((1400,1800))
        im.save(folder/'image.webp','WEBP',quality=82,method=4)
    return {'kind':'image','width':im.width,'height':im.height,'bytes':(folder/'image.webp').stat().st_size},{}

def run_task(args):
    r,store,local,output,pdf_store=args;key=r['sha256'][:24];folder=output/key;folder.mkdir(parents=True,exist_ok=True)
    print('Processing',key,r['title'],flush=True)
    with tempfile.TemporaryDirectory(prefix='fcc-resource-') as td:
        temp=Path(td);source=source_file(r,store,local,temp)
        if r['mime']=='application/pdf':entry,report=pdf_resource(r,source,folder,pdf_store,temp)
        elif r['mime'].startswith('video/'):entry,report=video_resource(r,source,folder,temp)
        else:entry,report=image_resource(r,source,folder,temp)
    return key,entry,report

def task(args):
    try:return run_task(args)
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise RuntimeError(args[0]['title']+'\n'+traceback.format_exc()) from None

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--resource-store',type=Path);ap.add_argument('--original-dir',type=Path);ap.add_argument('--output',type=Path,required=True);ap.add_argument('--pdf-store',type=Path,required=True);ap.add_argument('--workers',type=int,default=4);ap.add_argument('--ids',nargs='*');ap.add_argument('--no-ocr',action='store_true');args=ap.parse_args()
    if args.no_ocr:raise SystemExit('OCR cannot be disabled for a public learning copy.')
    manifest=json.loads((ROOT/'resource_manifest.json').read_text());unique={r['sha256'][:24]:r for r in manifest['resources']}
    resources=[r for k,r in unique.items() if not args.ids or k in args.ids];args.output.mkdir(parents=True,exist_ok=True);args.pdf_store.mkdir(parents=True,exist_ok=True)
    index={};report={}
    with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers) as pool:
        futures=[pool.submit(task,(r,args.resource_store,args.original_dir,args.output,args.pdf_store)) for r in resources]
        for n,future in enumerate(concurrent.futures.as_completed(futures),1):
            key,entry,details=future.result();index[key]=entry;report[key]=details
            (args.output/'fast-index.json').write_text(json.dumps(index,sort_keys=True))
            (args.pdf_store/'contact-report.json').write_text(json.dumps(report,sort_keys=True,ensure_ascii=False))
            print(f'Prepared {n}/{len(resources)}: {key} {entry["kind"]}',flush=True)
    if not args.ids and len(index)!=643:raise ValueError('Missing resource variants')
    total=sum(p.stat().st_size for p in args.output.rglob('*') if p.is_file())
    if total>850_000_000:raise ValueError('Fast delivery assets exceed the Pages budget')
    (args.pdf_store/'fast-index.json').write_text(json.dumps(index,sort_keys=True))
    print(json.dumps({'resources':len(index),'fast_asset_bytes':total,'pdfs':sum(e['kind']=='pdf' for e in index.values()),'pdf_pages':sum(e.get('pages',0) for e in index.values()),'removed_contacts':sum(len(x.get('removed_contacts',[])) for x in report.values()),'preserved_notices':sum(len(x.get('preserved_notices',[])) for x in report.values())}),flush=True)
if __name__=='__main__':main()
