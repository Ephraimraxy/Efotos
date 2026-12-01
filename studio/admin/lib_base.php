<?php
declare(strict_types=1);
/* Studio admin core. No database: everything is stored as JSON files in /data. */
define('APP_DIR', __DIR__);
define('DATA_DIR', __DIR__ . '/data');
define('SITE_DIR', dirname(__DIR__));
$GLOBALS['CFG'] = is_file(DATA_DIR . '/config.php') ? require DATA_DIR . '/config.php' : [];
if (!isset($GLOBALS['CFG']['timezone'])) $GLOBALS['CFG']['timezone'] = 'UTC';
date_default_timezone_set((string)cfg('timezone', 'UTC'));

function cfg(string $k, $d = null) { return $GLOBALS['CFG'][$k] ?? $d; }
function h($s): string { return htmlspecialchars((string)$s, ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8'); }
function is_https(): bool { return (!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off') || (($_SERVER['HTTP_X_FORWARDED_PROTO'] ?? '') === 'https'); }
function client_ip(): string { return $_SERVER['HTTP_CF_CONNECTING_IP'] ?? $_SERVER['REMOTE_ADDR'] ?? '0.0.0.0'; }
function jread(string $f, $d = []) { if (!is_file($f)) return $d; $x = json_decode((string)file_get_contents($f), true); return $x === null ? $d : $x; }
function jwrite(string $f, $data): bool {
    $dir = dirname($f); if (!is_dir($dir)) @mkdir($dir, 0750, true);
    $tmp = $f . '.' . bin2hex(random_bytes(4)) . '.tmp';
    if (file_put_contents($tmp, json_encode($data, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES), LOCK_EX) === false) return false;
    return rename($tmp, $f);
}
function start_session(): void {
    if (session_status() === PHP_SESSION_ACTIVE) return;
    session_name('cssadm');
    ini_set('session.use_strict_mode', '1'); ini_set('session.use_only_cookies', '1');
    session_set_cookie_params(['lifetime' => 0, 'path' => '/', 'secure' => is_https(), 'httponly' => true, 'samesite' => 'Strict']);
    $dir = DATA_DIR . '/sessions'; if (!is_dir($dir)) @mkdir($dir, 0750, true); if (is_dir($dir) && !is_executable($dir)) @chmod($dir, 0700); if (is_dir($dir) && is_writable($dir) && is_executable($dir)) session_save_path($dir);
    session_start();
    if (isset($_SESSION['last']) && time() - $_SESSION['last'] > (int)cfg('idle_minutes', 60) * 60) { $_SESSION = []; }
    $_SESSION['last'] = time();
}
function csrf(): string { if (empty($_SESSION['csrf'])) $_SESSION['csrf'] = bin2hex(random_bytes(24)); return $_SESSION['csrf']; }
function csrf_field(): string { return '<input type="hidden" name="_t" value="' . h(csrf()) . '">'; }
function csrf_check(): void {
    $t = $_POST['_t'] ?? ''; if (is_string($t) && hash_equals(csrf(), $t)) return;
    // Stale page or expired session: never a dead end - go back with a friendly note, nothing is changed.
    if (!current_user()) { flash('Your session ended (or the page was open too long). Please sign in again.', 'err'); redirect('?page=login'); }
    $pg = preg_replace('/[^a-z_]/', '', (string)($_GET['page'] ?? 'dashboard')); flash('That page was out of date, so nothing was changed. Please try again.', 'err'); redirect('?page=' . ($pg ?: 'dashboard'));
}
function flash(string $msg, string $type = 'ok'): void { $_SESSION['flash'][] = [$type, $msg]; }
function take_flash(): array { $f = $_SESSION['flash'] ?? []; unset($_SESSION['flash']); return $f; }
function is_xhr(): bool { return strtolower((string)($_SERVER['HTTP_X_REQUESTED_WITH'] ?? '')) === 'xmlhttprequest'; }
function redirect(string $to): void { if (is_xhr()) { header('Content-Type: application/json; charset=utf-8'); echo json_encode(['redirect' => $to]); exit; } header('Location: ' . $to); exit; }
function decode_secrets(): void { if (($_POST['_enc'] ?? '') !== '1') return; foreach (['password', 'password2', 'current', 'new', 'pw', 'cptoken'] as $k) if (isset($_POST[$k]) && is_string($_POST[$k]) && str_starts_with($_POST[$k], 'b64:')) { $d = base64_decode(substr($_POST[$k], 4), true); if ($d !== false) $_POST[$k] = $d; } }
function rl_count(string $key, int $window): int { $d = jread(DATA_DIR . '/ratelimit.json', []); $now = time(); $a = array_values(array_filter($d[$key] ?? [], fn($t) => $now - $t < $window)); return count($a); }
function rl_hit(string $key, int $window): void { $f = DATA_DIR . '/ratelimit.json'; $d = jread($f, []); $now = time(); foreach ($d as $k => $v) { $d[$k] = array_values(array_filter($v, fn($t) => $now - $t < 3600)); if (!$d[$k]) unset($d[$k]); } $d[$key][] = $now; jwrite($f, $d); }
function rl_clear(string $key): void { $f = DATA_DIR . '/ratelimit.json'; $d = jread($f, []); unset($d[$key]); jwrite($f, $d); }
function audit(string $what): void {
    $u = $_SESSION['user']['username'] ?? '-';
    $line = json_encode(['t' => date('c'), 'u' => $u, 'ip' => client_ip(), 'a' => $what], JSON_UNESCAPED_UNICODE) . "\n";
    @file_put_contents(DATA_DIR . '/audit.log', $line, FILE_APPEND | LOCK_EX);
}
function users(): array { return jread(DATA_DIR . '/users.json', []); }
function save_users(array $u): void { jwrite(DATA_DIR . '/users.json', array_values($u)); }
function find_user(string $name): ?array { foreach (users() as $u) if (strcasecmp($u['username'], $name) === 0) return $u; return null; }
function current_user(): ?array { return $_SESSION['user'] ?? null; }
function require_login(): array { $u = current_user(); if (!$u) { if (($_SERVER['REQUEST_METHOD'] ?? '') === 'POST') flash('Your session ended (or the page was open too long). Please sign in again and repeat the step.', 'err'); redirect('?page=login'); } return $u; }
function password_ok(string $p): bool { return strlen($p) >= 12; }
function ini_bytes(string $v): int { $v = trim($v); $n = (int)$v; return match (strtolower(substr($v, -1))) { 'g' => $n * 1073741824, 'm' => $n * 1048576, 'k' => $n * 1024, default => $n }; }
function upload_limit(): int { return min(ini_bytes((string)ini_get('upload_max_filesize')), ini_bytes((string)ini_get('post_max_size')) ?: PHP_INT_MAX); }
function fmt_bytes(int $b): string { return $b >= 1048576 ? round($b / 1048576, 1) . ' MB' : round($b / 1024) . ' KB'; }
function upload_error_text(int $e): string {
    return match ($e) { UPLOAD_ERR_INI_SIZE, UPLOAD_ERR_FORM_SIZE => 'The file is larger than the server allows (' . fmt_bytes(upload_limit()) . '). Raise upload_max_filesize and post_max_size in cPanel → MultiPHP INI Editor.', UPLOAD_ERR_PARTIAL => 'Upload was interrupted. Try again.', UPLOAD_ERR_NO_FILE => 'Choose a file first.', default => 'Upload failed (code ' . $e . ').' };
}
function rrmdir(string $d): void { if (!is_dir($d) || is_link($d)) { @unlink($d); return; } foreach ((array)scandir($d) as $n) { if ($n === '.' || $n === '..') continue; rrmdir($d . '/' . $n); } @rmdir($d); }
function b32_encode(string $bin): string { $a = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ234567'; $bits = ''; foreach (str_split($bin) as $c) $bits .= str_pad(decbin(ord($c)), 8, '0', STR_PAD_LEFT); $out = ''; foreach (str_split($bits, 5) as $ch) $out .= $a[bindec(str_pad($ch, 5, '0'))]; return $out; }
function b32_decode(string $s): string { $a = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ234567'; $bits = ''; foreach (str_split(strtoupper(preg_replace('/[^A-Z2-7]/i', '', $s))) as $c) $bits .= str_pad(decbin(strpos($a, $c)), 5, '0', STR_PAD_LEFT); $out = ''; foreach (str_split($bits, 8) as $b) if (strlen($b) === 8) $out .= chr(bindec($b)); return $out; }
function totp_code(string $secret, int $t): string { $c = pack('N*', 0, intdiv($t, 30)); $h = hash_hmac('sha1', $c, b32_decode($secret), true); $o = ord($h[19]) & 15; $n = ((ord($h[$o]) & 0x7f) << 24) | (ord($h[$o + 1]) << 16) | (ord($h[$o + 2]) << 8) | ord($h[$o + 3]); return str_pad((string)($n % 1000000), 6, '0', STR_PAD_LEFT); }
function totp_ok(string $secret, string $code): bool { $code = preg_replace('/\D/', '', $code); $now = time(); foreach ([-30, 0, 30] as $d) if (hash_equals(totp_code($secret, $now + $d), $code)) return true; return false; }
function clean_line($v, int $max): string { $v = is_string($v) ? $v : ''; $v = preg_replace('/[\x00-\x1F\x7F]+/u', ' ', $v); return mb_substr(trim($v), 0, $max); }
function slug(string $s): string { return strtolower(trim(preg_replace('/[^A-Za-z0-9]+/', '-', $s), '-')); }
