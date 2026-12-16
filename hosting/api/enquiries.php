<?php
declare(strict_types=1);
require __DIR__.'/bootstrap.php';
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store'); header('X-Content-Type-Options: nosniff');
function answer(int $status,array $data): never { http_response_code($status); echo json_encode($data,JSON_THROW_ON_ERROR); exit; }
try {
    $c=fcc_config();
    if (!fcc_ready($c)) answer(503,['ok'=>false,'ready'=>false,'message'=>'Enquiries are not connected yet. Please use a confirmed official contact channel.']);
    $method=$_SERVER['REQUEST_METHOD'] ?? 'GET';
    if (!in_array($method,['GET','POST'],true)) { header('Allow: GET, POST'); answer(405,['ok'=>false,'message'=>'Method not allowed.']); }
    $origin=$_SERVER['HTTP_ORIGIN'] ?? '';
    if (($method==='POST' && $origin!==$c['allowed_origin']) || ($origin!=='' && $origin!==$c['allowed_origin'])) answer(403,['ok'=>false,'message'=>'Please use the official website.']);
    ini_set('session.use_strict_mode','1'); ini_set('session.gc_maxlifetime','1800');
    $sessionDir=$c['data_dir'].'/sessions';
    fcc_db($c); // Validates the private path before session files are created.
    if (!is_dir($sessionDir)) mkdir($sessionDir,0700,true);
    session_save_path($sessionDir); session_name('fcc_enquiry');
    session_set_cookie_params(['lifetime'=>0,'path'=>'/','secure'=>true,'httponly'=>true,'samesite'=>'Strict']);
    session_start();
    if (empty($_SESSION['csrf']) || ($_SESSION['issued'] ?? 0)<time()-1800) { session_regenerate_id(true); $_SESSION['csrf']=bin2hex(random_bytes(32)); $_SESSION['issued']=time(); }
    if ($method==='GET') answer(200,['ok'=>true,'ready'=>true,'csrf'=>$_SESSION['csrf'],'privacy_version'=>$c['privacy_version']]);
    if (!hash_equals($_SESSION['csrf'],$_SERVER['HTTP_X_CSRF_TOKEN'] ?? '')) answer(419,['ok'=>false,'message'=>'Please refresh the form and try again.']);
    if (stripos($_SERVER['CONTENT_TYPE'] ?? '', 'application/json')!==0) answer(415,['ok'=>false,'message'=>'Use the website enquiry form.']);
    if ((int)($_SERVER['CONTENT_LENGTH'] ?? 0)>16000) answer(413,['ok'=>false,'message'=>'The request is too large.']);
    $raw=file_get_contents('php://input',false,null,0,16001);
    if (strlen($raw)>16000) answer(413,['ok'=>false,'message'=>'The request is too large.']);
    try { $p=json_decode($raw,true,32,JSON_THROW_ON_ERROR); } catch (JsonException $e) { answer(400,['ok'=>false,'message'=>'Invalid request.']); }
    if (!is_array($p)) answer(400,['ok'=>false,'message'=>'Invalid request.']);
    if (!empty($p['website'])) answer(422,['ok'=>false,'message'=>'The request could not be accepted.']);
    $errors=fcc_validation($p);
    if ($errors) answer(422,['ok'=>false,'message'=>'Please check the highlighted fields.','errors'=>$errors]);
    $db=fcc_db($c);
    $saved=fcc_save($db,$c,$p,$_SERVER['REMOTE_ADDR'] ?? 'unknown');
    answer(200,['ok'=>true,'reference'=>$saved['reference'],'message'=>'Your enquiry has been recorded. A demo time still needs confirmation.']);
} catch (OverflowException $e) { header('Retry-After: 3600'); answer(429,['ok'=>false,'message'=>$e->getMessage()]); }
catch (Throwable $e) { error_log('FCC intake unavailable: '.get_class($e)); answer(503,['ok'=>false,'message'=>'The enquiry could not be recorded. Your details remain in the form; please try again.']); }
