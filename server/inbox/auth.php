<?php
/**
 * AG HQ login (replaces nginx basic auth, which iPhone home-screen apps cannot show).
 * Modes (set by nginx fastcgi_param AGHQ_MODE):
 *   auth   - nginx auth_request subrequest: 204 + X-HQ-User if the session cookie is valid, else 401
 *   login  - POST user, pass (+ header X-AG-HQ: 1) -> sets a signed, HttpOnly, Secure cookie for 30 days
 *   logout - clears the cookie
 * Users: /etc/ag-hq/users  ("name:<bcrypt hash>" per line). Key: /etc/ag-hq/session.key (random, 32+ bytes).
 * Rotating session.key logs everyone out.
 */
declare(strict_types=1);

const KEY_FILE   = '/etc/ag-hq/session.key';
const USERS_FILE = '/etc/ag-hq/users';
const COOKIE     = 'aghq_s';
const TTL        = 2592000; // 30 days
const FAIL_DIR   = '/var/lib/ag-hq/tmp';

function secret(): string {
	$k = @file_get_contents(KEY_FILE);
	if (!is_string($k) || strlen($k) < 32) { http_response_code(500); exit; }
	return $k;
}
function sign(string $user, string $exp): string { return hash_hmac('sha256', "$user|$exp", secret()); }
function session_user(): ?string {
	$parts = explode('|', (string)($_COOKIE[COOKIE] ?? ''));
	if (count($parts) !== 3) return null;
	[$user, $exp, $sig] = $parts;
	if (!preg_match('/^[a-z0-9_]{1,32}$/', $user) || !ctype_digit($exp) || (int)$exp < time()) return null;
	return hash_equals(sign($user, $exp), $sig) ? $user : null;
}
function cookie(string $value, int $expires): void {
	setcookie(COOKIE, $value, ['expires' => $expires, 'path' => '/', 'secure' => true, 'httponly' => true, 'samesite' => 'Lax']);
}
function json_out(int $code, array $body): void {
	http_response_code($code);
	header('Content-Type: application/json; charset=utf-8');
	header('Cache-Control: no-store');
	echo json_encode($body);
	exit;
}

$mode = (string)($_SERVER['AGHQ_MODE'] ?? '');

if ($mode === 'auth') {
	$u = session_user();
	if ($u !== null) { header('X-HQ-User: ' . $u); http_response_code(204); } else { http_response_code(401); }
	exit;
}

if ($mode === 'logout') { cookie('', 1); json_out(200, ['ok' => true]); }

if ($mode !== 'login') json_out(404, ['ok' => false]);
if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST' || ($_SERVER['HTTP_X_AG_HQ'] ?? '') !== '1') json_out(403, ['ok' => false, 'error' => 'Bad request']);
$origin = (string)($_SERVER['HTTP_ORIGIN'] ?? '');
if ($origin !== '' && $origin !== 'https://hq.azanguru.com') json_out(403, ['ok' => false, 'error' => 'Bad origin']);

// Brute-force guard: 10 failed tries per IP in 15 minutes.
$failFile = FAIL_DIR . '/lf-' . hash('sha256', (string)($_SERVER['REMOTE_ADDR'] ?? 'x'));
$fails = [];
if (is_file($failFile)) {
	foreach (explode("\n", (string)file_get_contents($failFile)) as $t) if ((int)$t > time() - 900) $fails[] = (int)$t;
}
if (count($fails) >= 10) json_out(429, ['ok' => false, 'error' => 'Too many tries. Please wait 15 minutes.']);

$user = strtolower(trim((string)($_POST['user'] ?? '')));
$pass = (string)($_POST['pass'] ?? '');
$ok = false;
if ($user !== '' && $pass !== '' && strlen($pass) <= 200) {
	foreach (file(USERS_FILE, FILE_IGNORE_NEW_LINES | FILE_SKIP_EMPTY_LINES) ?: [] as $line) {
		[$u, $hash] = array_pad(explode(':', $line, 2), 2, '');
		if (hash_equals($u, $user) && password_verify($pass, $hash)) { $ok = true; break; }
	}
}
if (!$ok) {
	$fails[] = time();
	file_put_contents($failFile, implode("\n", $fails), LOCK_EX);
	usleep(500000);
	json_out(401, ['ok' => false, 'error' => 'Wrong username or password']);
}
@unlink($failFile);
$exp = (string)(time() + TTL);
cookie("$user|$exp|" . sign($user, $exp), (int)$exp);
json_out(200, ['ok' => true]);
