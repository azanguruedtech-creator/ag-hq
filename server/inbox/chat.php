<?php
/**
 * AG HQ team chat (founder <-> Chief of Staff and desks). Same pool and login as inbox.php: no WordPress, no network.
 * This file only (1) returns the feed the worker wrote and (2) drops the founder's message into chat/in/.
 * All thinking happens in /usr/local/lib/ag-hq/chat_worker.py. Off switch: remove /etc/ag-hq/chat.enabled
 */
declare(strict_types=1);
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');

const CHAT  = '/var/lib/ag-hq/chat';
const DESKS = ['chief-of-staff','data-analyst','trend-scout','content-strategist','video-studio','image-studio','social-publisher','seo-blog',
               'performance-marketing','lifecycle-crm','teaching-quality','support-insights','finance','investor-readiness','linkedin-brand','guardian'];
const BTNS  = ['', 'approve', 'change', 'reject', 'later', 'notneeded', 'confirm', 'cancel', 'undo', 'bring'];
const AUDIO = ['webm' => ['audio/webm','video/webm','application/octet-stream'], 'ogg' => ['audio/ogg','video/ogg'], 'm4a' => ['audio/mp4','audio/x-m4a','video/mp4'], 'mp3' => ['audio/mpeg']];
const MAX_AUDIO = 15728640; // 15 MB
// Attachments (paste, drag, +): extension => [kind, max bytes, allowed detected MIME prefixes]
const FILES = ['jpg' => ['image', 26214400, ['image/jpeg']], 'jpeg' => ['image', 26214400, ['image/jpeg']], 'png' => ['image', 26214400, ['image/png']],
               'webp' => ['image', 26214400, ['image/webp']], 'gif' => ['image', 26214400, ['image/gif']], 'heic' => ['image', 26214400, ['image/heic', 'image/heif']],
               'mp4' => ['video', 1073741824, ['video/mp4', 'video/quicktime', 'application/octet-stream']], 'mov' => ['video', 1073741824, ['video/quicktime', 'video/mp4']],
               'm4v' => ['video', 1073741824, ['video/x-m4v', 'video/mp4']], 'webm' => ['video', 1073741824, ['video/webm', 'audio/webm']],
               'mp3' => ['audio', 104857600, ['audio/mpeg']], 'm4a' => ['audio', 104857600, ['audio/mp4', 'audio/x-m4a', 'video/mp4']], 'wav' => ['audio', 104857600, ['audio/x-wav', 'audio/wav']],
               'ogg' => ['audio', 104857600, ['audio/ogg', 'video/ogg']], 'opus' => ['audio', 104857600, ['audio/ogg', 'audio/opus']], 'aac' => ['audio', 104857600, ['audio/aac', 'audio/x-hx-aac-adts']],
               'pdf' => ['file', 52428800, ['application/pdf']]];

function out(int $code, array $body): void { http_response_code($code); echo json_encode($body, JSON_UNESCAPED_UNICODE | JSON_INVALID_UTF8_SUBSTITUTE); exit; }

if (!is_file('/etc/ag-hq/chat.enabled')) out(503, ['ok' => false, 'error' => 'Chat is switched off']);
if ((string)($_SERVER['REMOTE_USER'] ?? '') === '') out(401, ['ok' => false, 'error' => 'Login required']);

if (($_SERVER['REQUEST_METHOD'] ?? 'GET') === 'GET' && isset($_GET['draft'])) {   // voice note turned into text for the message box
	$id = (string)$_GET['draft'];
	if (!preg_match('/^[a-z0-9]{8,32}$/', $id)) out(400, ['ok' => false, 'error' => 'Bad id']);
	$d = json_decode((string)@file_get_contents(CHAT . "/drafts/$id.json"), true);
	out(200, is_array($d) ? $d : ['ok' => true, 'pending' => true]);
}
if (($_SERVER['REQUEST_METHOD'] ?? 'GET') === 'GET') {
	$after = max(0, (int)($_GET['after'] ?? 0));
	$items = [];
	foreach (@file(CHAT . '/feed.jsonl', FILE_IGNORE_NEW_LINES | FILE_SKIP_EMPTY_LINES) ?: [] as $l) {
		$j = json_decode($l, true);
		if (is_array($j) && (int)($j['n'] ?? 0) > $after) $items[] = $j;
	}
	$pub = json_decode((string)@file_get_contents(CHAT . '/public.json'), true) ?: [];
	clearstatcache();
	out(200, ['ok' => true, 'alive' => time() - (int)@filemtime(CHAT . '/heartbeat') < 100, 'typing' => $pub['typing'] ?? '',
	          'queue' => $pub['queue'] ?? [], 'desks' => $pub['desks'] ?? new stdClass(), 'jobs' => ($pub['jobs'] ?? []) ?: new stdClass(), 'epoch' => $pub['epoch'] ?? '', 'items' => $items]);
}

if ($_SERVER['REQUEST_METHOD'] !== 'POST') out(405, ['ok' => false, 'error' => 'POST only']);
if (($_SERVER['HTTP_X_AG_HQ'] ?? '') !== '1') out(403, ['ok' => false, 'error' => 'Bad request']);
$origin = (string)($_SERVER['HTTP_ORIGIN'] ?? '');
if ($origin !== '' && $origin !== 'https://hq.azanguru.com') out(403, ['ok' => false, 'error' => 'Bad origin']);

$cid = (string)($_POST['cid'] ?? '');
if (!preg_match('/^[a-z0-9]{8,32}$/', $cid)) out(400, ['ok' => false, 'error' => 'Bad message id']);
$to = (string)($_POST['to'] ?? '');       // tagged people in the group, comma separated
$room = (string)($_POST['room'] ?? '');   // private chat with one person; '' = group
if (($to !== '' && array_diff(explode(',', $to), DESKS)) || ($room !== '' && !in_array($room, DESKS, true))) out(400, ['ok' => false, 'error' => 'Unknown desk']);
$btn = (string)($_POST['btn'] ?? '');
if (!in_array($btn, BTNS, true)) out(400, ['ok' => false, 'error' => 'Bad button']);
$ref = (string)($_POST['ref'] ?? '');
if ($ref !== '' && !preg_match('/^[A-Za-z0-9][A-Za-z0-9_.-]{0,140}$/', $ref)) out(400, ['ok' => false, 'error' => 'Bad reference']);
$text = preg_replace('/[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]/u', '', (string)($_POST['text'] ?? '')) ?? '';
$text = mb_substr(trim($text), 0, 6000);
if (count(glob(CHAT . '/in/*.json') ?: []) > 40) out(429, ['ok' => false, 'error' => 'Bahut saare message line mein hain. Thoda ruk kar bhejein.']);
// Same message sent twice (retry on a weak network): accept once.
if (glob(CHAT . "/in/*-$cid.json") || is_file(CHAT . "/in/done/$cid")) out(200, ['ok' => true, 'dup' => true]);

$audio = '';
if (!empty($_FILES['audio']['name'])) {
	$f = $_FILES['audio'];
	if ($f['error'] !== UPLOAD_ERR_OK || $f['size'] <= 0 || $f['size'] > MAX_AUDIO) out(413, ['ok' => false, 'error' => 'Voice note nahi gaya (max 15 MB)']);
	$ext = strtolower(pathinfo((string)$f['name'], PATHINFO_EXTENSION));
	$mime = (string)(new finfo(FILEINFO_MIME_TYPE))->file($f['tmp_name']);
	if (!isset(AUDIO[$ext]) || !in_array($mime, AUDIO[$ext], true)) out(415, ['ok' => false, 'error' => 'Yeh audio type nahi chalta']);
	$audio = "$cid.$ext";
	if (!move_uploaded_file($f['tmp_name'], CHAT . "/in/$audio")) out(500, ['ok' => false, 'error' => 'Could not save voice note']);
}
$files = [];
if (!empty($_FILES['files']['name']) && is_array($_FILES['files']['name'])) {
	$F = $_FILES['files']; $n = count($F['name']);
	if ($n > 6) out(413, ['ok' => false, 'error' => 'Ek baar mein 6 files tak']);
	for ($k = 0; $k < $n; $k++) {
		if ($F['error'][$k] === UPLOAD_ERR_INI_SIZE || $F['error'][$k] === UPLOAD_ERR_FORM_SIZE) out(413, ['ok' => false, 'error' => 'File bahut badi hai (max 1 GB)']);
		if ($F['error'][$k] !== UPLOAD_ERR_OK || $F['size'][$k] <= 0) out(400, ['ok' => false, 'error' => 'File nahi pahunchi. Dobara bhejein.']);
		$ext = strtolower(pathinfo((string)$F['name'][$k], PATHINFO_EXTENSION));
		if (!isset(FILES[$ext])) out(415, ['ok' => false, 'error' => "Yeh file type ($ext) nahi chalta"]);
		[$kind, $max, $mimes] = FILES[$ext];
		if ($F['size'][$k] > $max) out(413, ['ok' => false, 'error' => 'File bahut badi hai: ' . mb_substr((string)$F['name'][$k], 0, 60)]);
		$mime = (string)(new finfo(FILEINFO_MIME_TYPE))->file($F['tmp_name'][$k]); $ok = false;
		foreach ($mimes as $m) if (strpos($mime, $m) === 0) $ok = true;
		if (!$ok) out(415, ['ok' => false, 'error' => "File andar se .$ext jaisi nahi hai"]);
		$name = "$cid-$k.$ext";
		if (!move_uploaded_file($F['tmp_name'][$k], CHAT . "/in/$name")) out(500, ['ok' => false, 'error' => 'Could not save file']);
		$orig = preg_replace('/[^\p{L}\p{N} ._()-]/u', '', (string)$F['name'][$k]) ?? '';
		$files[] = ['name' => $name, 'orig' => mb_substr($orig, 0, 100), 'kind' => $kind, 'mime' => $mime, 'bytes' => (int)$F['size'][$k]];
	}
}
$draft = ($_POST['draft'] ?? '') === '1';
if ($draft && $audio === '') out(400, ['ok' => false, 'error' => 'No audio']);
if ($text === '' && $btn === '' && $audio === '' && !$files) out(400, ['ok' => false, 'error' => 'Kuch likhein']);

$now = new DateTimeImmutable('now', new DateTimeZone('Asia/Kolkata'));
$rec = ['cid' => $cid, 'at' => $now->format(DATE_ATOM), 'to' => $to, 'room' => $room, 'btn' => $btn, 'ref' => $ref, 'text' => $text, 'audio' => $audio, 'files' => $files, 'draft' => $draft];
$name = CHAT . '/in/' . $now->format('Ymd-His-v') . "-$cid.json";
if (file_put_contents("$name.tmp", json_encode($rec, JSON_UNESCAPED_UNICODE)) === false || !rename("$name.tmp", $name)) out(500, ['ok' => false, 'error' => 'Could not save']);
out(200, ['ok' => true]);
