<?php
declare(strict_types=1);
if (PHP_SAPI!=='cli') { http_response_code(404); exit; }
require __DIR__.'/api/bootstrap.php';
$c=fcc_config(); if (!fcc_ready($c)) exit("Private settings are not ready.\n");
$db=fcc_db($c); $command=$argv[1] ?? 'status';
if ($command==='status') {
    foreach ($db->query('SELECT status,COUNT(*) AS count FROM jobs GROUP BY status') as $row) echo $row['status'].': '.$row['count']."\n";
} elseif ($command==='export') {
    // Contains adult personal data. Redirect to a private, access-controlled file.
    foreach ($db->query('SELECT reference,created,payload FROM leads ORDER BY id') as $row) echo json_encode(['reference'=>$row['reference'],'created'=>$row['created'],'enquiry'=>json_decode($row['payload'],true)],JSON_THROW_ON_ERROR)."\n";
} elseif ($command==='retry-failed') {
    $db->exec('UPDATE jobs SET status="pending",attempts=0,lease_until=0,available='.time().' WHERE status="failed"'); echo "Failed jobs requeued.\n";
} elseif ($command==='purge') {
    $db->prepare('DELETE FROM leads WHERE created<?')->execute([time()-$c['retention_days']*86400]); echo "Retention cleanup complete.\n";
} else { fwrite(STDERR,"Commands: status, export, retry-failed, purge\n"); exit(1); }
