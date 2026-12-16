<?php
declare(strict_types=1);
function fcc_config(): array {
    $path = getenv('FCC_PRIVATE_CONFIG') ?: dirname(__DIR__, 2) . '/fcc-private/config.php';
    $webroot = realpath(dirname(__DIR__));
    $resolved = realpath($path);
    if (!$resolved || ($webroot && str_starts_with($resolved, $webroot . DIRECTORY_SEPARATOR))) return [];
    $config = require $resolved;
    return is_array($config) ? $config : [];
}
function fcc_ready(array $c): bool {
    $origin = $c['allowed_origin'] ?? '';
    $u = parse_url($origin);
    return ($c['enabled'] ?? false) === true && ($c['privacy_reviewed'] ?? false) === true
        && !empty($c['controller_name']) && !empty($c['privacy_version'])
        && is_string($origin) && ($u['scheme'] ?? '') === 'https' && !empty($u['host'])
        && empty($u['user']) && empty($u['pass']) && empty($u['query']) && empty($u['fragment']) && empty($u['path'])
        && filter_var($c['notification_email'] ?? '', FILTER_VALIDATE_EMAIL) !== false
        && is_int($c['retention_days'] ?? null) && $c['retention_days'] >= 1 && $c['retention_days'] <= 365
        && strlen($c['hash_key'] ?? '') >= 32 && extension_loaded('pdo_sqlite') && extension_loaded('mbstring');
}
function fcc_db(array $c): PDO {
    $dir = $c['data_dir'] ?? '';
    if (!is_string($dir) || !str_starts_with($dir, DIRECTORY_SEPARATOR)) throw new RuntimeException('Private storage must be absolute.');
    if (!is_dir($dir) && !mkdir($dir, 0700, true) && !is_dir($dir)) throw new RuntimeException('Private storage unavailable.');
    $real = realpath($dir); $webroot = realpath(dirname(__DIR__));
    if (!$real || ($webroot && ($real === $webroot || str_starts_with($real, $webroot . DIRECTORY_SEPARATOR)))) throw new RuntimeException('Private storage cannot be public.');
    chmod($real, 0700);
    $db = new PDO('sqlite:' . $real . '/enquiries.sqlite', null, null, [PDO::ATTR_ERRMODE=>PDO::ERRMODE_EXCEPTION]);
    chmod($real . '/enquiries.sqlite', 0600);
    $db->exec('PRAGMA busy_timeout=5000; PRAGMA journal_mode=DELETE; PRAGMA foreign_keys=ON');
    $db->exec('CREATE TABLE IF NOT EXISTS leads (id INTEGER PRIMARY KEY, reference TEXT UNIQUE NOT NULL, request_key TEXT UNIQUE NOT NULL, fingerprint TEXT NOT NULL, created INTEGER NOT NULL, payload TEXT NOT NULL); CREATE INDEX IF NOT EXISTS lead_fingerprint ON leads(fingerprint,created); CREATE TABLE IF NOT EXISTS jobs (id INTEGER PRIMARY KEY, lead_id INTEGER NOT NULL REFERENCES leads(id) ON DELETE CASCADE, kind TEXT NOT NULL, attempts INTEGER NOT NULL DEFAULT 0, available INTEGER NOT NULL, lease_until INTEGER NOT NULL DEFAULT 0, status TEXT NOT NULL DEFAULT "pending", last_error TEXT, UNIQUE(lead_id,kind)); CREATE TABLE IF NOT EXISTS rate_limits (ip_hash TEXT PRIMARY KEY, window_start INTEGER NOT NULL, attempts INTEGER NOT NULL)');
    return $db;
}
function fcc_validation(array $p): array {
    $errors=[];
    $limits=['name'=>100,'phone'=>40,'programme'=>30,'country'=>80,'level'=>80,'email'=>254,'message'=>1200,'timezone'=>80,'availability'=>160,'referral'=>120,'kind'=>12,'idempotency_key'=>80];
    foreach ($limits as $k=>$n) if (isset($p[$k]) && (!is_string($p[$k]) || strlen($p[$k])>$n*4 || mb_strlen($p[$k])>$n)) $errors[$k]='Please shorten this field.';
    if ($errors) return $errors;
    foreach (['name','phone','programme','country'] as $k) if (!is_string($p[$k] ?? null) || trim($p[$k])==='') $errors[$k]='This field is required.';
    if (($p['kind'] ?? '')==='demo' && trim($p['level'] ?? '')==='') $errors['level']='Add an age or grade.';
    if (!preg_match('/^[+0-9 ()-]{7,40}$/D', $p['phone'] ?? '')) $errors['phone']='Enter a valid adult contact number.';
    if (!in_array($p['programme'] ?? '', ['academics','quran','islamic-studies','general'], true)) $errors['programme']='Choose a programme.';
    if (!empty($p['email']) && filter_var($p['email'], FILTER_VALIDATE_EMAIL)===false) $errors['email']='Enter a valid email address.';
    if (($p['consent'] ?? false)!==true) $errors['consent']='Adult enquiry consent is required.';
    if (!in_array($p['kind'] ?? '', ['demo','contact'],true)) $errors['kind']='Choose a valid enquiry type.';
    if (($p['kind'] ?? '')==='contact' && mb_strlen(trim($p['message'] ?? ''))<10) $errors['message']='Please add a short question.';
    if (!preg_match('/^[a-zA-Z0-9-]{16,80}$/D',$p['idempotency_key'] ?? '')) $errors['idempotency_key']='Please reload and try again.';
    return $errors;
}
function fcc_save(PDO $db, array $c, array $p, string $ip): array {
    $now=time(); $key=$p['idempotency_key'];
    $payload=[];
    foreach (['name','phone','programme','country','level','email','message','timezone','availability','referral','kind'] as $k) $payload[$k]=trim($p[$k] ?? '');
    $payload['consent']=true; $payload['privacy_version']=$c['privacy_version']; $payload['source']='FCC website';
    $payload['brand']=$payload['programme']==='quran' || $payload['programme']==='islamic-studies' ? 'AL-Huda Quran Academy' : 'Future Cloud Campus';
    $payload['owner']=$c['admissions_owner'] ?? 'admissions';
    // Attribution is restricted; never use these fields for public analytics.
    $payload['attribution']=[];
    foreach (['utm_source','utm_medium','utm_campaign'] as $k) if (is_string($p[$k] ?? null)) $payload['attribution'][$k]=substr(preg_replace('/[^a-zA-Z0-9_. -]/','',$p[$k]),0,100);
    $json=json_encode($payload,JSON_THROW_ON_ERROR|JSON_UNESCAPED_UNICODE);
    $fingerprint=hash_hmac('sha256',$json,$c['hash_key']);
    $hash=hash_hmac('sha256',$ip,$c['hash_key']);
    $db->exec('BEGIN IMMEDIATE');
    try {
        // Repeated browser requests return the original receipt before rate limiting.
        $stmt=$db->prepare('SELECT reference FROM leads WHERE request_key=?'); $stmt->execute([$key]);
        if ($old=$stmt->fetchColumn()) { $db->exec('COMMIT'); return ['reference'=>$old,'duplicate'=>true]; }
        $stmt=$db->prepare('SELECT reference FROM leads WHERE fingerprint=? AND created>? ORDER BY id DESC LIMIT 1'); $stmt->execute([$fingerprint,$now-900]);
        if ($old=$stmt->fetchColumn()) { $db->exec('COMMIT'); return ['reference'=>$old,'duplicate'=>true]; }
        $stmt=$db->prepare('SELECT window_start,attempts FROM rate_limits WHERE ip_hash=?'); $stmt->execute([$hash]); $rate=$stmt->fetch(PDO::FETCH_ASSOC);
        if ($rate && (int)$rate['window_start']>$now-3600 && (int)$rate['attempts']>=8) throw new OverflowException('Please wait before making another enquiry.');
        $start=$rate && (int)$rate['window_start']>$now-3600 ? (int)$rate['window_start'] : $now;
        $attempts=$rate && (int)$rate['window_start']>$now-3600 ? (int)$rate['attempts']+1 : 1;
        $stmt=$db->prepare('INSERT INTO rate_limits VALUES(?,?,?) ON CONFLICT(ip_hash) DO UPDATE SET window_start=excluded.window_start,attempts=excluded.attempts'); $stmt->execute([$hash,$start,$attempts]);
        $ref='FCC-'.gmdate('Ymd').'-'.strtoupper(bin2hex(random_bytes(5)));
        $stmt=$db->prepare('INSERT INTO leads(reference,request_key,fingerprint,created,payload) VALUES(?,?,?,?,?)'); $stmt->execute([$ref,$key,$fingerprint,$now,$json]);
        $id=(int)$db->lastInsertId();
        $stmt=$db->prepare('INSERT INTO jobs(lead_id,kind,available) VALUES(?,?,?)'); $stmt->execute([$id,'email',$now]);
        if (!empty($c['crm_url'])) $stmt->execute([$id,'crm',$now]);
        $db->prepare('DELETE FROM rate_limits WHERE window_start<?')->execute([$now-86400]);
        $db->exec('COMMIT'); return ['reference'=>$ref,'duplicate'=>false];
    } catch (Throwable $e) { $db->exec('ROLLBACK'); throw $e; }
}
