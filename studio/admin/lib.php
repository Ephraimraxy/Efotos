<?php
declare(strict_types=1);
require __DIR__ . '/lib_base.php';
/* ===== Studio specifics: what the site contains, what the owner changed, and the files that make it live ===== */
function defaults(): array { static $d = null; if ($d === null) $d = jread(APP_DIR . '/defaults.json', []); return $d; }
function brand_name(): string { return (string)(defaults()['brand'] ?? 'Your website'); }
function state(): array { return jread(DATA_DIR . '/site.json', []); }
function page_files(): array { $o = []; foreach ((array)glob(SITE_DIR . '/*.html') as $f) $o[] = basename($f); sort($o); return $o; }
function uploads_dir(): string { return SITE_DIR . '/images/uploads'; }
function ensure_uploads_dir(): void { $d = uploads_dir(); if (!is_dir($d)) @mkdir($d, 0755, true); $h = $d . '/.htaccess'; if (!is_file($h)) @file_put_contents($h, "<IfModule mod_php.c>\n  php_flag engine off\n</IfModule>\nRemoveHandler .php .phtml .php3 .php4 .php5 .php7 .php8 .phar\nOptions -ExecCGI -Indexes\n<FilesMatch \"\\.(php[0-9]?|phtml|phar|pl|py|cgi|sh|htaccess)$\">\n  Require all denied\n</FilesMatch>\n"); }
function store_image(array $f): array {
    if (($f['error'] ?? UPLOAD_ERR_NO_FILE) !== UPLOAD_ERR_OK) return [null, upload_error_text((int)($f['error'] ?? 4))];
    if (!is_uploaded_file($f['tmp_name'])) return [null, 'Invalid upload.'];
    if ($f['size'] > 25 * 1048576) return [null, 'Photo is larger than 25 MB.'];
    $info = @getimagesize($f['tmp_name']); if (!$info) return [null, 'That file is not an image.'];
    if (!in_array($info['mime'] ?? '', ['image/jpeg', 'image/png', 'image/webp', 'image/gif'], true)) return [null, 'Use a JPG, PNG or WebP photo.'];
    if (!function_exists('imagecreatefromstring')) return [null, 'The server has no image library (GD). Enable it in cPanel → Select PHP Version.'];
    $img = @imagecreatefromstring((string)file_get_contents($f['tmp_name'])); if (!$img) return [null, 'The photo could not be read.'];
    $w = imagesx($img); $hh = imagesy($img); $max = (int)cfg('max_image_px', 2000);
    $r = max($w, $hh) > $max ? $max / max($w, $hh) : 1; $nw = (int)round($w * $r); $nh = (int)round($hh * $r); $n = imagecreatetruecolor($nw, $nh); imagefill($n, 0, 0, imagecolorallocate($n, 255, 255, 255)); imagecopyresampled($n, $img, 0, 0, 0, 0, $nw, $nh, $w, $hh); imagedestroy($img);
    ensure_uploads_dir(); $sub = date('Ym'); $dir = uploads_dir() . '/' . $sub; if (!is_dir($dir)) @mkdir($dir, 0755, true);
    $name = bin2hex(random_bytes(8)) . '.jpg'; $ok = imagejpeg($n, $dir . '/' . $name, 82); imagedestroy($n);
    if (!$ok) return [null, 'Could not save the photo on the server (check folder permissions).'];
    @chmod($dir . '/' . $name, 0644); return ['images/uploads/' . $sub . '/' . $name, null];
}
/** Logo: PNG, JPG, WebP or (checked) SVG. Returns [relative path, error]. */
function store_logo(array $f): array {
    if (($f['error'] ?? 4) !== UPLOAD_ERR_OK) return [null, upload_error_text((int)($f['error'] ?? 4))];
    if (!is_uploaded_file($f['tmp_name']) || $f['size'] > 4 * 1048576) return [null, 'Choose a logo smaller than 4 MB.'];
    $raw = (string)file_get_contents($f['tmp_name']); $ext = null;
    if (preg_match('/^\s*(<\?xml[^>]*>\s*)?(<!--.*?-->\s*)*<svg\b/is', $raw)) {
        if (preg_match('/<script|on[a-z]+\s*=|javascript:|<foreignObject|<iframe|<embed|<object|xlink:href\s*=\s*["\']\s*(?!#)/i', $raw)) return [null, 'That SVG contains code and was refused. Export a clean SVG or use PNG.'];
        $ext = 'svg';
    } else { $i = @getimagesize($f['tmp_name']); $m = $i['mime'] ?? ''; $ext = ['image/png' => 'png', 'image/jpeg' => 'jpg', 'image/webp' => 'webp'][$m] ?? null; if (!$ext) return [null, 'Use a PNG, JPG, WebP or SVG logo.']; }
    $name = 'images/logo-' . substr(sha1($raw), 0, 10) . '.' . $ext; @mkdir(SITE_DIR . '/images', 0755, true);
    if (@file_put_contents(SITE_DIR . '/' . $name, $raw) === false) return [null, 'Could not save the logo (check folder permissions).'];
    @chmod(SITE_DIR . '/' . $name, 0644); return [$name, null];
}
/** Builds favicon.ico + PNG icons from one image (transparent PNG works best). */
function make_favicons(string $srcPath): bool {
    if (!function_exists('imagecreatefromstring')) return false; $img = @imagecreatefromstring((string)file_get_contents($srcPath)); if (!$img) return false;
    $w = imagesx($img); $h = imagesy($img); $sq = min($w, $h); $cx = (int)(($w - $sq) / 2); $cy = (int)(($h - $sq) / 2);
    $mk = function (int $s, bool $solid, float $pad) use ($img, $sq, $cx, $cy) { $c = imagecreatetruecolor($s, $s); imagesavealpha($c, true); imagealphablending($c, false); imagefill($c, 0, 0, imagecolorallocatealpha($c, 255, 255, 255, $solid ? 0 : 127)); imagealphablending($c, true); $in = (int)round($s * (1 - 2 * $pad)); imagecopyresampled($c, $img, (int)(($s - $in) / 2), (int)(($s - $in) / 2), $cx, $cy, $in, $in, $sq, $sq); return $c; };
    $png = function ($c): string { ob_start(); imagepng($c, null, 9); $d = (string)ob_get_clean(); imagedestroy($c); return $d; };
    $out = ['favicon-16x16.png' => $png($mk(16, false, .04)), 'favicon-32x32.png' => $png($mk(32, false, .04)), 'favicon-48x48.png' => $png($mk(48, false, .05)), 'apple-touch-icon.png' => $png($mk(180, true, .12)), 'icon-192.png' => $png($mk(192, true, .12)), 'icon-512.png' => $png($mk(512, true, .12))];
    imagedestroy($img);
    foreach ($out as $n => $d) if (@file_put_contents(SITE_DIR . '/' . $n, $d) === false) return false;
    $ents = [[16, $out['favicon-16x16.png']], [32, $out['favicon-32x32.png']], [48, $out['favicon-48x48.png']]]; $hdr = pack('vvv', 0, 1, count($ents)); $dir = ''; $data = ''; $off = 6 + 16 * count($ents);
    foreach ($ents as [$s, $d]) { $dir .= pack('CCCCvvVV', $s, $s, 0, 0, 1, 32, strlen($d), $off + strlen($data)); $data .= $d; }
    return @file_put_contents(SITE_DIR . '/favicon.ico', $hdr . $dir . $data) !== false;
}
/** Reads every page of the site and lists what can be edited: texts, photos, sections. */
function schema(): array {
    $files = page_files(); $sig = ''; foreach ($files as $f) $sig .= $f . filemtime(SITE_DIR . '/' . $f) . ';'; $sig = md5($sig . app_version());
    $c = jread(DATA_DIR . '/schema.json', []); if (($c['sig'] ?? '') === $sig) return $c;
    $texts = []; $media = []; $secs = []; $seenT = []; $seenM = [];
    foreach ($files as $f) {
        $dom = new DOMDocument(); libxml_use_internal_errors(true); $dom->loadHTML('<?xml encoding="utf-8"?>' . (string)file_get_contents(SITE_DIR . '/' . $f)); libxml_clear_errors(); $xp = new DOMXPath($dom);
        $title = trim((string)($xp->query('//title')->item(0)->textContent ?? $f)); $page = $f === 'index.html' ? 'Home page' : ucfirst(str_replace(['-', '.html'], [' ', ''], $f)) . ' page';
        $group = function (DOMNode $n) use ($page) { for ($p = $n; $p && $p->nodeType === XML_ELEMENT_NODE; $p = $p->parentNode) { $nm = strtolower($p->nodeName); if ($nm === 'header' || $nm === 'footer' || ($p instanceof DOMElement && $p->getAttribute('data-shared') === '1')) return ['Header, footer and shared parts', 0]; if ($p instanceof DOMElement && $p->hasAttribute('data-sec')) return [$page . ' › ' . ($p->getAttribute('data-secname') ?: $p->getAttribute('data-sec')), 1]; } return [$page, 1]; };
        foreach ($xp->query('//*[@data-sec]') as $n) { $k = $n->getAttribute('data-sec'); if (!isset($secs[$k])) $secs[$k] = ['name' => ($n->getAttribute('data-secname') ?: $k), 'page' => $page, 'always' => $n->getAttribute('data-fixed') === '1']; }
        foreach ($xp->query('//*[@data-t]') as $n) { $k = $n->getAttribute('data-t'); if (isset($seenT[$k])) continue; $seenT[$k] = 1; [$g, $o] = $group($n); $v = trim(preg_replace('/\s+/', ' ', $n->textContent)); $texts[$g][$k] = ['label' => $n->getAttribute('data-label') ?: ucfirst(str_replace('_', ' ', $k)), 'default' => $v, 'long' => strlen($v) > 90 || $n->nodeName === 'p']; }
        foreach ($xp->query('//*[@data-media]') as $n) { $k = $n->getAttribute('data-media'); if (isset($seenM[$k])) continue; $seenM[$k] = 1; [$g, $o] = $group($n); $media[$g][$k] = ['label' => $n->getAttribute('data-label') ?: ucfirst(str_replace(['_', '-'], ' ', $k))]; }
    }
    $order = function (array $a) { uksort($a, function ($x, $y) { return [$x !== 'Header, footer and shared parts' ? 1 : 0, $x] <=> [$y !== 'Header, footer and shared parts' ? 1 : 0, $y]; }); return $a; };
    $out = ['sig' => $sig, 'texts' => $order($texts), 'media' => $order($media), 'sections' => $secs]; jwrite(DATA_DIR . '/schema.json', $out); return $out;
}
function app_version(): string { $f = APP_DIR . '/VERSION'; return is_file($f) ? trim((string)file_get_contents($f)) : '1'; }
function js_json($v): string { return json_encode($v, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_HEX_TAG | JSON_HEX_AMP | JSON_HEX_APOS | JSON_HEX_QUOT | JSON_PRETTY_PRINT); }
function merged_media(): array { $D = defaults(); $S = state(); $m = $D['media'] ?? []; foreach (($S['media'] ?? []) as $k => $v) if (isset($m[$k]) && !empty($v['src'])) $m[$k] = array_merge($m[$k], array_filter($v, fn($x) => $x !== null && $x !== '')); return $m; }
function design_now(): array { $D = defaults(); return array_merge($D['design'] ?? [], array_filter((state()['design'] ?? []), fn($v) => $v !== null && $v !== '')); }
/** Writes config.js (contact details, photos, effects) and studio-config.js (look, texts, sections, logo). */
function write_configs(): bool {
    $D = defaults(); $S = state(); $site = array_merge($D['site'] ?? [], array_filter((array)($S['site'] ?? []), fn($v) => $v !== null && $v !== ''));
    $site['formEndpoint'] = $site['formEndpoint'] ?? 'forms.php';
    $cfg = "/* AUTO-GENERATED by the admin panel (" . date('Y-m-d H:i') . "). Do not edit by hand: use the admin. */\nwindow.SITE = " . js_json($site) . ";\nwindow.FX = " . js_json($D['fx'] ?? new stdClass) . ";\nwindow.MEDIA = " . js_json(merged_media() ?: new stdClass) . ";\nwindow.VIDEOS = " . js_json($D['videos'] ?? new stdClass) . ";\n";
    $stu = ['v' => 1, 'design' => design_now(), 'text' => (object)array_filter((array)($S['text'] ?? []), fn($v) => $v !== null && $v !== ''), 'sections' => (object)($S['sections'] ?? []), 'logo' => (object)($S['logo'] ?? []), 'favicon' => $S['favicon'] ?? null, 'seo' => (object)($S['seo'] ?? [])];
    $st = "/* AUTO-GENERATED by the admin panel. */\nwindow.STUDIO = " . js_json($stu) . ";\n";
    return upd_write(SITE_DIR . '/config.js', $cfg) && upd_write(SITE_DIR . '/studio-config.js', $st);
}
function upd_write(string $dest, string $data): bool { $t = $dest . '.tmp' . getmypid(); if (@file_put_contents($t, $data, LOCK_EX) === false) return false; @chmod($t, 0644); return @rename($t, $dest); }
function save_state(array $s, string $note): bool {
    @mkdir(DATA_DIR . '/history', 0700, true); $cur = DATA_DIR . '/site.json'; if (is_file($cur)) { @copy($cur, DATA_DIR . '/history/' . date('Ymd-His') . '.json'); $h = glob(DATA_DIR . '/history/*.json') ?: []; sort($h); foreach (array_slice($h, 0, max(0, count($h) - 30)) as $o) @unlink($o); }
    $s['updated'] = date('c'); $s['updated_by'] = $_SESSION['user']['username'] ?? ''; if (!jwrite($cur, $s)) return false; audit($note); return write_configs();
}
function messages(): array { $f = DATA_DIR . '/forms.jsonl'; if (!is_file($f)) return []; $o = []; foreach (file($f, FILE_IGNORE_NEW_LINES | FILE_SKIP_EMPTY_LINES) ?: [] as $l) { $r = json_decode($l, true); if (is_array($r)) $o[] = $r; } return array_reverse($o); }
function valid_color(string $c): bool { return (bool)preg_match('/^#[0-9a-fA-F]{6}$/', $c); }
function contrast(string $a, string $b): float { $l = function (string $c) { $c = ltrim($c, '#'); $r = []; foreach ([0, 2, 4] as $i) { $v = hexdec(substr($c, $i, 2)) / 255; $r[] = $v <= .03928 ? $v / 12.92 : pow(($v + .055) / 1.055, 2.4); } return .2126 * $r[0] + .7152 * $r[1] + .0722 * $r[2]; }; $x = $l($a); $y = $l($b); return (max($x, $y) + .05) / (min($x, $y) + .05); }
function font_list(): array { return ['Poppins', 'Inter', 'Montserrat', 'Playfair Display', 'DM Sans', 'Manrope', 'Space Grotesk', 'Rubik', 'Barlow', 'Barlow Condensed', 'Oswald', 'Raleway', 'Nunito', 'Lora', 'Merriweather', 'Libre Baskerville', 'Cormorant Garamond', 'Syne', 'Outfit', 'Plus Jakarta Sans', 'Urbanist', 'Sora', 'Work Sans', 'Bebas Neue', 'Anton', 'Archivo Black', 'Fraunces', 'Caveat', 'Quicksand', 'Atkinson Hyperlegible']; }
