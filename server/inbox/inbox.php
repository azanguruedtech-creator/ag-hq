<?php
/**
 * AG HQ phone inbox. Owner answers "Needs you" items and gives new work from his phone.
 * Runs in its own PHP-FPM pool as user `aghq` (no WordPress access). Behind nginx basic auth.
 * Writes JSON (+ optional media file) into /var/lib/ag-hq/inbox/{answers,tasks,media}. Never executes uploads.
 * Off switch: remove /etc/ag-hq/inbox.enabled
 */
declare(strict_types=1);
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');

const BASE      = '/var/lib/ag-hq/inbox';
const MAX_FILE  = 1073741824;   // 1 GB
const MAX_TOTAL = 21474836480;  // 20 GB for the whole inbox
const DESKS = ['chief-of-staff','data-analyst','trend-scout','content-strategist','video-studio','image-studio','social-publisher','seo-blog',
               'performance-marketing','lifecycle-crm','teaching-quality','support-insights','finance','investor-readiness','linkedin-brand','guardian'];
const TYPES = [ // extension => allowed detected MIME prefixes
	'webm' => ['audio/webm','video/webm'], 'ogg' => ['audio/ogg','video/ogg'], 'mp3' => ['audio/mpeg'], 'm4a' => ['audio/mp4','audio/x-m4a','video/mp4'],
	'wav' => ['audio/x-wav','audio/wav'], 'aac' => ['audio/aac','audio/x-hx-aac-adts'], 'mp4' => ['video/mp4','audio/mp4'], 'mov' => ['video/quicktime'],
	'jpg' => ['image/jpeg'], 'jpeg' => ['image/jpeg'], 'png' => ['image/png'], 'webp' => ['image/webp'], 'heic' => ['image/heic','image/heif'], 'pdf' => ['application/pdf'],
];

function out(int $code, array $body): void { http_response_code($code); echo json_encode($body, JSON_UNESCAPED_UNICODE); exit; }
function clean(string $s, int $max): string { $s = preg_replace('/[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]/u', '', $s) ?? ''; return mb_substr(trim($s), 0, $max); }
function dir_size(string $d): int { $n = 0; foreach (new RecursiveIteratorIterator(new RecursiveDirectoryIterator($d, FilesystemIterator::SKIP_DOTS)) as $f) $n += $f->getSize(); return $n; }

if (!is_file('/etc/ag-hq/inbox.enabled')) out(503, ['ok' => false, 'error' => 'Inbox is switched off']);
$user = (string)($_SERVER['REMOTE_USER'] ?? '');
if ($user === '') out(401, ['ok' => false, 'error' => 'Login required']);

$method = $_SERVER['REQUEST_METHOD'] ?? 'GET';
$action = (string)($_GET['action'] ?? '');

if ($method === 'GET' && $action === 'recent') {
	$items = [];
	foreach (['answers', 'tasks'] as $kind) {
		foreach (glob(BASE . "/$kind/*.json") ?: [] as $f) {
			$j = json_decode((string)file_get_contents($f), true);
			if (is_array($j)) $items[] = ['kind' => $kind, 'id' => $j['id'] ?? '', 'at' => $j['at'] ?? '', 'task_id' => $j['task_id'] ?? '', 'to' => $j['to'] ?? '',
				'title' => $j['title'] ?? '', 'choice' => $j['choice'] ?? '', 'has_file' => !empty($j['file']), 'picked_up' => !empty($j['picked_up'])];
		}
	}
	usort($items, fn($a, $b) => strcmp($b['at'], $a['at']));
	out(200, ['ok' => true, 'items' => array_slice($items, 0, 50)]);
}

if ($method !== 'POST') out(405, ['ok' => false, 'error' => 'POST only']);
// CSRF: same-origin fetch only (custom header forces a CORS preflight that this server never allows) + Origin check.
if (($_SERVER['HTTP_X_AG_HQ'] ?? '') !== '1') out(403, ['ok' => false, 'error' => 'Bad request']);
$origin = (string)($_SERVER['HTTP_ORIGIN'] ?? '');
if ($origin !== '' && $origin !== 'https://hq.azanguru.com') out(403, ['ok' => false, 'error' => 'Bad origin']);
if (empty($_POST) && empty($_FILES) && (int)($_SERVER['CONTENT_LENGTH'] ?? 0) > 0) out(413, ['ok' => false, 'error' => 'File too large (max 1 GB)']);

$now = new DateTimeImmutable('now', new DateTimeZone('Asia/Kolkata'));
$id  = $now->format('Ymd-His') . '-' . bin2hex(random_bytes(4));
$rec = ['id' => $id, 'at' => $now->format(DATE_ATOM), 'by' => 'owner', 'picked_up' => false];

if ($action === 'answer') {
	$tid = (string)($_POST['task_id'] ?? '');
	if (!preg_match('/^[A-Za-z0-9][A-Za-z0-9_.-]{0,120}$/', $tid)) out(400, ['ok' => false, 'error' => 'Unknown item']);
	$choice = (string)($_POST['choice'] ?? '');
	if (!in_array($choice, ['', 'approve', 'change', 'reject'], true)) out(400, ['ok' => false, 'error' => 'Bad choice']);
	$rec += ['kind' => 'answer', 'task_id' => $tid, 'choice' => $choice, 'text' => clean((string)($_POST['text'] ?? ''), 8000)];
	$dir = 'answers';
} elseif ($action === 'task') {
	$to = (string)($_POST['to'] ?? 'chief-of-staff');
	if (!in_array($to, DESKS, true)) out(400, ['ok' => false, 'error' => 'Unknown desk']);
	$title = clean((string)($_POST['title'] ?? ''), 200);
	$text  = clean((string)($_POST['text'] ?? ''), 8000);
	if ($title === '' && $text === '' && empty($_FILES['file']['name'])) out(400, ['ok' => false, 'error' => 'Write something or attach a file']);
	$rec += ['kind' => 'task', 'to' => $to, 'title' => $title !== '' ? $title : mb_substr($text, 0, 80), 'text' => $text,
	         'priority' => in_array($_POST['priority'] ?? '', ['high', 'normal', 'low'], true) ? $_POST['priority'] : 'normal'];
	$dir = 'tasks';
} else {
	out(400, ['ok' => false, 'error' => 'Unknown action']);
}

if (!empty($_FILES['file']) && ($_FILES['file']['error'] ?? UPLOAD_ERR_NO_FILE) !== UPLOAD_ERR_NO_FILE) {
	$f = $_FILES['file'];
	if ($f['error'] !== UPLOAD_ERR_OK) out(400, ['ok' => false, 'error' => 'Upload failed (code ' . (int)$f['error'] . ')']);
	if ($f['size'] <= 0 || $f['size'] > MAX_FILE) out(413, ['ok' => false, 'error' => 'File too large (max 1 GB)']);
	if (dir_size(BASE) + $f['size'] > MAX_TOTAL) out(507, ['ok' => false, 'error' => 'Inbox storage full; ask Claude to clear old media']);
	$ext = strtolower(pathinfo((string)$f['name'], PATHINFO_EXTENSION));
	if (!isset(TYPES[$ext])) out(415, ['ok' => false, 'error' => 'This file type is not allowed']);
	$mime = (string)(new finfo(FILEINFO_MIME_TYPE))->file($f['tmp_name']);
	$okm = false; foreach (TYPES[$ext] as $m) if (strpos($mime, $m) === 0) $okm = true;
	if (!$okm && !($ext === 'webm' && $mime === 'application/octet-stream')) out(415, ['ok' => false, 'error' => "File content does not match .$ext"]);
	$name = "$id.$ext";
	if (!move_uploaded_file($f['tmp_name'], BASE . "/media/$name")) out(500, ['ok' => false, 'error' => 'Could not save file']);
	chmod(BASE . "/media/$name", 0640);
	$rec['file'] = ['name' => $name, 'original' => clean((string)$f['name'], 120), 'mime' => $mime, 'bytes' => (int)$f['size']];
}

$tmp = BASE . "/$dir/.$id.tmp";
if (file_put_contents($tmp, json_encode($rec, JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT)) === false || !rename($tmp, BASE . "/$dir/$id.json")) out(500, ['ok' => false, 'error' => 'Could not save']);
chmod(BASE . "/$dir/$id.json", 0640);
out(200, ['ok' => true, 'id' => $id, 'message' => 'Received. The office will pick it up in its next run.']);
