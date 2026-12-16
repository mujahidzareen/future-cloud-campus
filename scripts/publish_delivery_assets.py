"""Retain branded PDF variants in the existing resource branch in bounded pushes."""
import argparse,hashlib,json,shutil,subprocess
from pathlib import Path
CHUNK=40_000_000

def git(store,*args):return subprocess.check_output(['git','-C',str(store),*args],text=True)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--store',type=Path,required=True);ap.add_argument('--pdf-store',type=Path,required=True);a=ap.parse_args()
 dest=a.store/'delivery';dest.mkdir(exist_ok=True);index=json.loads((a.pdf_store/'fast-index.json').read_text());pending=0
 def push():
  nonlocal pending
  git(a.store,'add','delivery')
  if git(a.store,'status','--porcelain').strip():
   git(a.store,'-c','user.name=github-actions[bot]','-c','user.email=41898282+github-actions[bot]@users.noreply.github.com','commit','-m','Publish branded FCC/Al-Huda PDF learning copies')
   git(a.store,'-c','core.compression=1','push','origin','HEAD:refs/heads/fcc-resource-assets')
  pending=0
 for key,item in index.items():
  if item['kind']!='pdf':continue
  source=a.pdf_store/(key+'.pdf');count=(item['bytes']+CHUNK-1)//CHUNK
  if source.stat().st_size!=item['bytes']:raise ValueError('Incorrect PDF delivery bytes')
  with source.open('rb') as f:
   if hashlib.file_digest(f,'sha256').hexdigest()!=item['sha256']:raise ValueError('Incorrect PDF delivery hash')
  with source.open('rb') as f:
   for n in range(count):
    name=key+'.pdf'+(f'.part-{n+1:02}' if count>1 else '')
    block=f.read(CHUNK);(dest/name).write_bytes(block);pending+=len(block)
  if pending>=250_000_000:push()
 for name in ('fast-index.json','contact-report.json'):shutil.copy2(a.pdf_store/name,dest/name)
 push()
 print('Published verified PDF delivery variants; original source files preserved.')
if __name__=='__main__':main()
