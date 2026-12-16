<?php
require __DIR__.'/../hosting/api/bootstrap.php';
function check(bool $ok,string $message): void { if (!$ok) throw new RuntimeException($message); }
$dir=sys_get_temp_dir().'/fcc-test-'.bin2hex(random_bytes(6));
$c=['enabled'=>true,'privacy_reviewed'=>true,'controller_name'=>'Test controller','privacy_version'=>'test-only','allowed_origin'=>'https://example.test','notification_email'=>'test@example.test','retention_days'=>30,'hash_key'=>str_repeat('x',64),'data_dir'=>$dir,'crm_url'=>'https://crm.example.test/webhook'];
check(fcc_ready($c),'Configured service ready'); check(!fcc_ready([]),'Unconfigured service disabled');
$p=['name'=>'Test adult','phone'=>'+441234567890','programme'=>'academics','country'=>'United Kingdom','level'=>'Year 8','email'=>'','kind'=>'demo','message'=>'','consent'=>true,'idempotency_key'=>'test-request-123456789'];
check(fcc_validation($p)===[],'Valid payload');
check(isset(fcc_validation(array_replace($p,['name'=>[]]))['name']),'Type validation');
check(isset(fcc_validation(array_replace($p,['consent'=>false]))['consent']),'Consent enforced');
check(isset(fcc_validation(array_replace($p,['email'=>'not valid']))['email']),'Email validation');
check(isset(fcc_validation(array_replace($p,['phone'=>'abcdefg']))['phone']),'Phone validation');
check(isset(fcc_validation(array_replace($p,['kind'=>'contact','message'=>'']))['message']),'Contact message required');
$db=fcc_db($c); $one=fcc_save($db,$c,$p,'127.0.0.1');
check(str_starts_with($one['reference'],'FCC-'),'Saved receipt');
$two=fcc_save($db,$c,$p,'127.0.0.1'); check($two['reference']===$one['reference'],'Idempotency receipt');
$p['idempotency_key']='different-request-12345'; $three=fcc_save($db,$c,$p,'127.0.0.1'); check($three['reference']===$one['reference'],'Content dedupe');
check((int)$db->query('SELECT COUNT(*) FROM leads')->fetchColumn()===1,'Exactly one lead');
check((int)$db->query('SELECT COUNT(*) FROM jobs')->fetchColumn()===2,'Durable email and CRM outbox');
$stored=json_decode($db->query('SELECT payload FROM leads')->fetchColumn(),true); check($stored['brand']==='Future Cloud Campus','Brand attribution'); check(!isset($stored['ip']),'No raw IP in lead');
for ($i=1;$i<8;$i++) { $p['message']='New enquiry '.$i; $p['idempotency_key']='unique-request-number-'.$i; fcc_save($db,$c,$p,'127.0.0.1'); }
$limited=false; try { $p['message']='Ninth enquiry';$p['idempotency_key']='unique-request-number-9';fcc_save($db,$c,$p,'127.0.0.1'); } catch (OverflowException $e) { $limited=true; }
check($limited,'Rate limit applied');
check((int)$db->query('SELECT COUNT(*) FROM leads')->fetchColumn()===8,'Rate-limited write rolled back');
$rejected=false; try { fcc_db(array_replace($c,['data_dir'=>__DIR__.'/../hosting/public-test'])); } catch (RuntimeException $e) { $rejected=true; } check($rejected,'Public storage rejected');
@rmdir(__DIR__.'/../hosting/public-test');
$db=null; @unlink($dir.'/enquiries.sqlite'); @rmdir($dir);
echo "PASS: validation, consent, idempotency, deduplication, transactional outbox, attribution, rate limit and private storage.\n";
