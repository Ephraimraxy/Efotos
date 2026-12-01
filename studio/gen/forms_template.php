<?php
// Form handler: saves every enquiry in the admin (Form messages) and emails it to the address in Contact details.
header('Content-Type: application/json; charset=utf-8'); header('X-Content-Type-Options: nosniff');
if ($_SERVER['REQUEST_METHOD'] !== 'POST') { http_response_code(405); echo '{"ok":false}'; exit; }
$raw = file_get_contents('php://input'); if (strlen($raw) > 20000) { http_response_code(413); echo '{"ok":false}'; exit; }
$d = json_decode($raw, true); if (!is_array($d)) { http_response_code(400); echo '{"ok":false}'; exit; }
if (!empty($d['website'])) { echo '{"ok":true}'; exit; }   // honeypot
function clean($v, $max = 2000) { $v = is_scalar($v) ? (string)$v : ''; $v = str_replace(["\r", "\0"], '', $v); return mb_substr(trim($v), 0, $max); }
$data = __DIR__ . '/admin/data'; if (!is_dir($data)) @mkdir($data, 0700, true);
$def = @json_decode((string)@file_get_contents(__DIR__ . '/admin/defaults.json'), true) ?: []; $st = @json_decode((string)@file_get_contents($data . '/site.json'), true) ?: [];
$site = array_merge($def['site'] ?? [], (array)($st['site'] ?? [])); $to = $site['email'] ?? ''; $brand = $site['name'] ?? 'Website';
$type = preg_replace('/[^a-z0-9_-]/i', '', clean($d['type'] ?? 'form', 40)); $name = clean($d['name'] ?? '', 120); $email = clean($d['email'] ?? '', 160);
if (($name === '' && $type !== 'newsletter') || !filter_var($email, FILTER_VALIDATE_EMAIL)) { http_response_code(422); echo '{"ok":false,"error":"invalid"}'; exit; }
$ip = $_SERVER['HTTP_CF_CONNECTING_IP'] ?? $_SERVER['REMOTE_ADDR'] ?? '0'; $rl = $data . '/rl-' . md5($ip) . '.txt'; $now = time(); $hits = [];
if (is_file($rl)) foreach (explode("\n", (string)@file_get_contents($rl)) as $t) if ($t && $now - (int)$t < 3600) $hits[] = (int)$t;
if (count($hits) >= 8) { http_response_code(429); echo '{"ok":false,"error":"rate"}'; exit; }
$hits[] = $now; @file_put_contents($rl, implode("\n", $hits));
$fields = []; foreach ($d as $k => $v) { if (in_array($k, ['website', 'type'], true)) continue; $fields[clean($k, 40)] = clean($v); }
@file_put_contents($data . '/forms.jsonl', json_encode(['time' => date('c'), 'type' => $type, 'ip' => $ip, 'fields' => $fields], JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) . "\n", FILE_APPEND | LOCK_EX);
if ($to && filter_var($to, FILTER_VALIDATE_EMAIL)) {
    $body = "New website form: $type\nTime: " . date('Y-m-d H:i:s') . "\n\n"; foreach ($fields as $k => $v) $body .= ucfirst($k) . ': ' . $v . "\n";
    $host = preg_replace('/^www\./', '', (string)($_SERVER['HTTP_HOST'] ?? 'localhost')); $from = 'website@' . preg_replace('/:\d+$/', '', $host);
    @mail($to, '=?UTF-8?B?' . base64_encode("Website enquiry – $type – " . mb_substr($name ?: $email, 0, 60)) . '?=', $body, "From: $brand <$from>\r\nReply-To: " . str_replace(["\r", "\n"], '', $email) . "\r\nContent-Type: text/plain; charset=utf-8\r\n");
}
echo '{"ok":true}';
