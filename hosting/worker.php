<?php
declare(strict_types=1);
if (PHP_SAPI!=='cli') { http_response_code(404); exit; }
require __DIR__.'/api/bootstrap.php';
$c=fcc_config(); if (!fcc_ready($c)) { fwrite(STDERR,"Configure approved private settings first.\n"); exit(1); }
$db=fcc_db($c); $now=time();
$db->prepare('DELETE FROM leads WHERE created<?')->execute([$now-$c['retention_days']*86400]);
$db->exec('BEGIN IMMEDIATE');
$jobs=$db->query('SELECT jobs.*,leads.reference,leads.payload FROM jobs JOIN leads ON leads.id=jobs.lead_id WHERE status="pending" AND available<='.time().' AND lease_until<'.time().' ORDER BY jobs.id LIMIT 20')->fetchAll(PDO::FETCH_ASSOC);
foreach ($jobs as $job) $db->prepare('UPDATE jobs SET lease_until=? WHERE id=?')->execute([$now+600,$job['id']]);
$db->exec('COMMIT');
foreach ($jobs as $job) {
    $ok=false; $reason='delivery_unavailable';
    try {
        if ($job['kind']==='crm') {
            $u=parse_url($c['crm_url'] ?? '');
            if (($u['scheme'] ?? '')!=='https' || empty($u['host']) || !empty($u['user']) || !empty($u['pass']) || !empty($u['fragment']) || !function_exists('curl_init')) throw new RuntimeException('Invalid CRM settings.');
            $h=curl_init($c['crm_url']);
            curl_setopt_array($h,[CURLOPT_POST=>true,CURLOPT_POSTFIELDS=>json_encode(['reference'=>$job['reference'],'enquiry'=>json_decode($job['payload'],true)],JSON_THROW_ON_ERROR),CURLOPT_HTTPHEADER=>['Content-Type: application/json','Authorization: Bearer '.($c['crm_token'] ?? ''),'Idempotency-Key: '.$job['reference']],CURLOPT_CONNECTTIMEOUT=>5,CURLOPT_TIMEOUT=>15,CURLOPT_RETURNTRANSFER=>true,CURLOPT_FOLLOWLOCATION=>false,CURLOPT_PROTOCOLS=>CURLPROTO_HTTPS]);
            curl_exec($h); $code=curl_getinfo($h,CURLINFO_HTTP_CODE); $ok=$code>=200 && $code<300; curl_close($h); $reason='crm_http_'.(int)$code;
        } else {
            $from=$c['from_email'] ?? '';
            if (!filter_var($from,FILTER_VALIDATE_EMAIL) || preg_match('/[\r\n]/',$from)) throw new RuntimeException('Configure the sending mailbox.');
            // Email contains only a reference; staff export private details via CLI.
            $ok=mail($c['notification_email'],'New FCC enquiry '.$job['reference'],"A new enquiry was recorded: ".$job['reference']."\nUse the private admissions export or configured CRM to review it.",['From'=>$from]);
            $reason='mail_not_accepted';
        }
    } catch (Throwable $e) { $reason='delivery_configuration_or_network'; }
    $attempts=(int)$job['attempts']+1;
    $status=$ok ? 'sent' : ($attempts>=8 ? 'failed' : 'pending');
    $db->prepare('UPDATE jobs SET attempts=?,available=?,lease_until=0,status=?,last_error=? WHERE id=?')->execute([$attempts,time()+min(86400,60*(2**$attempts)),$status,$ok?null:$reason,$job['id']]);
    echo 'Job '.$job['id'].': '.$status."\n";
}
