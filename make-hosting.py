import hashlib, json, zipfile
from pathlib import Path
cfg=json.loads(Path('hosting-index.json').read_text())
site=Path(cfg['path'])
files=cfg['files']
if not cfg['path']:
    assets=site/'assets/fcc-library/fast'
    for p in assets.rglob('*'):
        if p.is_file() and p.suffix in ['.webp','.txt','.mp4','.json']:
            files[p.as_posix()]=None
    assert len(files)>12000
    assert len(json.loads((site/'assets/resource-index.json').read_text()))==643
with zipfile.ZipFile(cfg['name'],'w') as z:
    for k,check in sorted(files.items()):
        assert '..' not in Path(k).parts and not k.startswith('/')
        if k in cfg['cfg']:
            buf=cfg['cfg'][k].encode()
        else:
            p=site/k
            assert p.is_file() and not p.is_symlink(),k
            buf=p.read_bytes()
        if k.endswith('.html'):
            buf=buf.decode().replace('https://mujahidzareen.github.io/al-huda-quran-academy/','https://alhudaquranacademy.uk/').replace('https://mujahidzareen.github.io/future-cloud-campus/','https://futurecloudcampus.com/').replace('/'+cfg['slug']+'/','/').encode()
        if check: assert hashlib.sha256(buf).hexdigest()==check,k
        mode=zipfile.ZIP_STORED if Path(k).suffix in ('.webp','.mp4','.gz','.jpg','.png','.woff2') else zipfile.ZIP_DEFLATED
        z.writestr(k,buf,compress_type=mode)
with zipfile.ZipFile(cfg['name']) as z:
    assert z.testzip() is None
    assert 'index.html' in z.namelist() and '.htaccess' in z.namelist()
    assert 'assets/mobile-menu.js' not in z.namelist() and 'assets/mobile-menu.css' not in z.namelist()
    assert b'menu-toggle' in z.read('index.html')
    print('Verified files',len(z.namelist()),'ZIP size',Path(cfg['name']).stat().st_size)
