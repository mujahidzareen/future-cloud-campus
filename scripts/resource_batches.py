"""Plan sparse resource checkouts and combine independently cached, complete batches."""
import json, shutil, sys
from pathlib import Path

N=16
root=Path(__file__).resolve().parents[1]
resources={r['sha256'][:24]:r for r in json.loads((root/'resource_manifest.json').read_text())['resources']}
batches=[[] for _ in range(N)]
for kind in ['application','image','video']:
    rows=sorted((k for k,r in resources.items() if r['mime'].startswith(kind+'/')),key=lambda k:-resources[k]['bytes'])
    for i,k in enumerate(rows):
        batches[i%N].append(k)

def plan(i):
    paths=[]
    for key in batches[i]:
        r=resources[key]
        count=(r['bytes']+39999999)//40000000
        for n in range(count):
            paths.append('/files/'+Path(r['asset']).name+(f'.part-{n+1:02}' if count>1 else ''))
    print('ids='+' '.join(batches[i]))
    print('paths<<END')
    print('\n'.join(paths))
    print('END')

def merge(delivery):
    fast=root/'docs/assets/fcc-library/fast'
    if fast.exists():shutil.rmtree(fast)
    fast.mkdir(parents=True);delivery.mkdir(parents=True,exist_ok=True)
    index={};reports={}
    for i,keys in enumerate(batches):
        batch=root/'batches'/str(i)
        items=json.loads((batch/'fast/fast-index.json').read_text())
        report=json.loads((batch/'pdf/contact-report.json').read_text())
        assert set(items)==set(keys)==set(report) and not set(items)&set(index)
        for k,item in items.items():
            shutil.move(batch/'fast'/k,fast/k)
            if item['kind']=='pdf':shutil.move(batch/'pdf'/(k+'.pdf'),delivery/(k+'.pdf'))
        index.update(items);reports.update(report)
    assert set(index)==set(resources) and len(index)==643
    for dest in (delivery,fast):
        (dest/'fast-index.json').write_text(json.dumps(index,sort_keys=True))
    (delivery/'contact-report.json').write_text(json.dumps(reports,sort_keys=True,ensure_ascii=False))
    total=sum(p.stat().st_size for p in fast.rglob('*') if p.is_file())
    print('Fast asset bytes',total,'PDF bytes',sum(r['bytes'] for r in index.values() if r['kind']=='pdf'))
    print('Contact matches',sum(len(x.get('removed_contacts',[])) for x in reports.values()),'Preserved credits',sum(len(x.get('preserved_notices',[])) for x in reports.values()))
    # The publication step applies the size budget to previews before checking them.

if __name__=='__main__':
    if sys.argv[1]=='plan':plan(int(sys.argv[2]))
    else:merge(Path(sys.argv[2]))
