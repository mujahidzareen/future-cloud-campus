"""Constrain only redundant page previews to fit static hosting, never the books."""
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
from PIL import Image

def resize(args):
    path,width,quality=args
    with Image.open(path) as image:
        image.thumbnail((width,2*width),Image.Resampling.LANCZOS)
        tmp=path.with_suffix('.tmp')
        image.save(tmp,'WEBP',quality=quality,method=4)
        if tmp.stat().st_size<path.stat().st_size:
            tmp.replace(path)
            return image.width,image.height,path.stat().st_size
        tmp.unlink()

def fit(fast,limit):
    total=sum(p.stat().st_size for p in fast.rglob('*') if p.is_file())
    if total<=limit:return
    metadata={p:json.loads(p.read_text()) for p in fast.glob('*/pages.json')}
    pages={p.parent/f'p{i:04}.webp':page for p,meta in metadata.items() for i,page in enumerate(meta['pages'],1)}
    print('Sizing previews for hosting',total,limit,flush=True)
    with ProcessPoolExecutor(max_workers=4) as pool:
        for width,quality in ((920,66),(840,60),(780,54)):
            ordered=sorted(pages,key=lambda p:-pages[p]['bytes'])
            for i in range(0,len(ordered),128):
                chunk=ordered[i:i+128]
                for path,result in zip(chunk,pool.map(resize,[(p,width,quality) for p in chunk])):
                    if result:
                        w,h,size=result
                        total+=size-pages[path]['bytes']
                        pages[path].update(width=w,height=h,bytes=size)
                if total<=limit-100000:break
            if total<=limit-100000:break
    for path,meta in metadata.items():path.write_text(json.dumps(meta))
    print('Final preview library bytes',total)
    if total>limit:raise ValueError('Check media size against hosting budget')

if __name__=='__main__':
    docs=Path('docs')
    fast=docs/'assets/fcc-library/fast'
    other=sum(p.stat().st_size for p in docs.rglob('*') if p.is_file() and fast not in p.parents)
    fit(fast,min(847_000_000,965_000_000-other))
