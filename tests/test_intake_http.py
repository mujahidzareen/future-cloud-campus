"""Integration test of the real PHP endpoint; no outbound email or CRM calls."""
import json, os, socket, sqlite3, subprocess, tempfile, time
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError
ROOT=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory(prefix='fcc-http-') as temp:
    private=Path(temp);config=private/'config.php'
    config.write_text("<?php return "+"['enabled'=>true,'privacy_reviewed'=>true,'controller_name'=>'Test','privacy_version'=>'test','allowed_origin'=>'https://example.test','notification_email'=>'test@example.test','from_email'=>'','retention_days'=>30,'hash_key'=>'"+'x'*64+"','data_dir'=>'"+str(private/'data')+"'];")
    with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
    env=dict(os.environ,FCC_PRIVATE_CONFIG=str(config))
    with (private/'server.log').open('w') as log:
        proc=subprocess.Popen(['php','-S',f'127.0.0.1:{port}','-t',str(ROOT/'hosting')],env=env,stdout=log,stderr=log)
        try:
            base=f'http://127.0.0.1:{port}/api/enquiries.php'
            def request(payload=None,csrf='',origin='https://example.test',cookie='',raw=None):
                headers={'Origin':origin,'Content-Type':'application/json','X-CSRF-Token':csrf}
                if cookie:headers['Cookie']=cookie
                data=raw if raw is not None else json.dumps(payload).encode() if payload is not None else None
                try:r=urlopen(Request(base,data=data,headers=headers),timeout=5)
                except HTTPError as e:r=e
                return r.status,json.loads(r.read()),r.headers
            for _ in range(30):
                try:status,body,headers=request();break
                except OSError:time.sleep(.1)
            assert status==200 and body['ready']
            cookie=headers['Set-Cookie'].split(';')[0];token=body['csrf']
            assert 'HttpOnly' in headers['Set-Cookie'] and 'secure' in headers['Set-Cookie'].lower()
            p={'name':'Test adult','phone':'+441234567890','programme':'academics','country':'United Kingdom','level':'Year 8','kind':'demo','consent':True,'idempotency_key':'http-test-request-1234567'}
            assert request(p,cookie=cookie)[0]==419
            assert request(p,token,'https://wrong.test',cookie)[0]==403
            assert request(dict(p,consent=False),token,cookie=cookie)[0]==422
            assert request(dict(p,website='spam'),token,cookie=cookie)[0]==422
            assert request(csrf=token,cookie=cookie,raw=b'x'*16001)[0]==413
            assert request(csrf=token,cookie=cookie,raw=b'{')[0]==400
            status,saved,_=request(p,token,cookie=cookie);assert status==200 and saved['ok']
            assert request(p,token,cookie=cookie)[1]['reference']==saved['reference']
            db=sqlite3.connect(private/'data/enquiries.sqlite');assert db.execute('SELECT COUNT(*) FROM leads').fetchone()[0]==1
            assert db.execute('SELECT COUNT(*) FROM jobs').fetchone()[0]==1
            # Empty sender settings must retry, without calling PHP mail or a network.
            for _ in range(8):
                subprocess.run(['php',str(ROOT/'hosting/worker.php')],env=env,check=True,stdout=subprocess.DEVNULL)
                db.execute('UPDATE jobs SET available=0');db.commit()
            assert db.execute('SELECT attempts,status FROM jobs').fetchone()==(8,'failed')
            subprocess.run(['php',str(ROOT/'hosting/admin.php'),'retry-failed'],env=env,check=True,stdout=subprocess.DEVNULL)
            assert db.execute('SELECT attempts,status FROM jobs').fetchone()==(0,'pending')
            config.write_text('<?php return [];')
            assert request()[0]==503
            db.close()
        finally:proc.terminate();proc.wait(timeout=10)
print('PASS: endpoint availability, secure cookie, CSRF, origin, validation, spam trap, body limit, receipt, durable dedupe and 8-attempt notification retry/recovery.')
