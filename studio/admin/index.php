<?php
declare(strict_types=1);
require __DIR__ . '/lib.php';
header('X-Frame-Options: SAMEORIGIN'); header('X-Content-Type-Options: nosniff'); header('Referrer-Policy: same-origin');
header("Content-Security-Policy: default-src 'self'; img-src 'self' data: https:; style-src 'self' 'unsafe-inline'; script-src 'self'; frame-src 'self'; frame-ancestors 'self'; form-action 'self'");
header('Cache-Control: no-store');
if (!is_dir(DATA_DIR)) @mkdir(DATA_DIR, 0700, true);
start_session(); decode_secrets();
$page = preg_replace('/[^a-z_]/', '', (string)($_GET['page'] ?? 'dashboard')); $post = $_SERVER['REQUEST_METHOD'] === 'POST'; $act = (string)($_POST['action'] ?? '');
$D = defaults(); $BRAND = brand_name(); $keyFile = DATA_DIR . '/setup.key';

/* ---------- first-time setup ---------- */
if (!users()) {
    if (!is_file($keyFile)) { @file_put_contents($keyFile, rtrim(strtr(base64_encode(random_bytes(18)), '+/', '-_'), '=')); @chmod($keyFile, 0600); }
    $err = null;
    if ($post && $act === 'setup') {
        csrf_check(); $u = trim((string)($_POST['username'] ?? '')); $p = (string)($_POST['password'] ?? ''); $key = trim((string)($_POST['key'] ?? ''));
        if (rl_count('setup:' . client_ip(), 900) >= 8) $err = 'Too many attempts. Wait 15 minutes.';
        elseif (!hash_equals(trim((string)@file_get_contents($keyFile)), $key)) { rl_hit('setup:' . client_ip(), 900); $err = 'Wrong setup key.'; }
        elseif (!preg_match('/^[A-Za-z0-9_.-]{3,30}$/', $u)) $err = 'Username: 3–30 letters or numbers.';
        elseif (!password_ok($p) || $p !== (string)($_POST['password2'] ?? '')) $err = 'Password must be at least 12 characters and both boxes must match.';
        else { save_users([['id' => bin2hex(random_bytes(6)), 'username' => $u, 'hash' => password_hash($p, PASSWORD_DEFAULT), 'role' => 'owner', 'created' => date('c')]]); @unlink($keyFile); write_configs(); $_SESSION['user'] = ['username' => $u, 'role' => 'owner']; session_regenerate_id(true); audit('Owner account created'); flash('Welcome! Your admin is ready. Start with Design.', 'ok'); redirect('?page=dashboard'); }
    }
    layout_public('First-time setup', '<h1>First-time setup</h1><p class="muted small">Open <b>File Manager</b> → <code>admin/data/setup.key</code> and copy the text inside. It proves you own this website.</p>' . ($err ? '<div class="flash err">' . h($err) . '</div>' : '') . '<form method="post" autocomplete="off">' . csrf_field() . '<input type="hidden" name="action" value="setup"><label>Setup key<input name="key" required autocomplete="off"></label><label>Choose a username<input name="username" required autocomplete="off"></label><label>Password (12+ characters)<input type="password" name="password" required minlength="12" autocomplete="new-password"></label><label>Repeat password<input type="password" name="password2" required minlength="12" autocomplete="new-password"></label><button class="btn">Create my account</button></form>');
    exit;
}
if ($page === 'login') {
    $err = null;
    if ($post) {
        csrf_check(); $name = trim((string)($_POST['username'] ?? '')); $rk = 'login:' . client_ip() . ':' . strtolower($name);
        if (rl_count($rk, 900) >= 5 || rl_count('ip:' . client_ip(), 900) >= 20) $err = 'Too many attempts. Wait 15 minutes and try again.';
        else { $u = find_user($name); $ok = $u && password_verify((string)($_POST['password'] ?? ''), $u['hash']); if ($ok) { rl_clear($rk); session_regenerate_id(true); $_SESSION['user'] = ['username' => $u['username'], 'role' => $u['role']]; audit('Signed in'); redirect('?page=dashboard'); } rl_hit($rk, 900); rl_hit('ip:' . client_ip(), 900); audit('Failed sign-in for "' . substr($name, 0, 40) . '"'); $err = 'Wrong username or password.'; }
    }
    $fl = ''; foreach (take_flash() as [$t, $m]) $fl .= '<div class="flash ' . h($t) . '">' . h($m) . '</div>';
    layout_public('Sign in', '<h1>Sign in</h1>' . $fl . ($err ? '<div class="flash err">' . h($err) . '</div>' : '') . '<form method="post">' . csrf_field() . '<label>Username<input name="username" required autofocus></label><label>Password<input type="password" name="password" required></label><button class="btn">Sign in</button></form>');
    exit;
}
if ($page === 'logout') { if ($post) { csrf_check(); audit('Signed out'); $_SESSION = []; session_destroy(); } redirect('?page=login'); }
$user = require_login();
if ($post && ($_POST['_probe'] ?? '') === '1') { header('Content-Type: application/json'); echo json_encode(['ok' => true]); exit; }

/* ---------- actions ---------- */
if ($post) {
    csrf_check(); $S = state();
    if ($act === 'design_save') {
        $in = (array)($_POST['d'] ?? []); $d = [];
        foreach (['c1', 'c2', 'ink', 'muted', 'bg', 'alt', 'dark'] as $k) if (isset($in[$k]) && valid_color((string)$in[$k])) $d[$k] = strtolower((string)$in[$k]);
        if (isset($in['hf']) && in_array($in['hf'], font_list(), true)) $d['hf'] = $in['hf']; if (isset($in['bf']) && in_array($in['bf'], font_list(), true)) $d['bf'] = $in['bf'];
        if (isset($in['radius'])) $d['radius'] = (string)max(0, min(40, (int)$in['radius'])); if (isset($in['btn']) && in_array($in['btn'], ['solid', 'pill', 'square'], true)) $d['btn'] = $in['btn'];
        $S['design'] = $d; $ok = save_state($S, 'Changed the design (colours, fonts, shape)'); $w = '';
        if (isset($d['ink'], $d['bg']) && contrast($d['ink'], $d['bg']) < 4.5) $w = ' Warning: the text colour is hard to read on the background colour.';
        flash(($ok ? 'Design saved and live.' : 'Could not save. Open Health check.') . $w, $ok ? ($w ? 'err' : 'ok') : 'err'); redirect('?page=design');
    }
    if ($act === 'design_reset') { unset($S['design']); save_state($S, 'Restored the original design'); flash('Original design restored.', 'ok'); redirect('?page=design'); }
    if ($act === 'logo_save') {
        $S['logo'] = (array)($S['logo'] ?? []); $msg = [];
        if (!empty($_FILES['logo']['name'])) { [$p, $e] = store_logo($_FILES['logo']); if ($e) { flash($e, 'err'); redirect('?page=brand'); } $S['logo']['src'] = $p; $msg[] = 'Logo updated'; }
        if (isset($_POST['logo_remove'])) { unset($S['logo']['src']); $msg[] = 'Logo removed (the text name is shown)'; }
        $src = null; if (!empty($_FILES['fav']['name']) && ($_FILES['fav']['error'] ?? 4) === UPLOAD_ERR_OK) { $i = @getimagesize($_FILES['fav']['tmp_name']); if (!$i || !in_array($i['mime'], ['image/png', 'image/jpeg', 'image/webp'], true)) { flash('Favicon: use a square PNG, JPG or WebP (at least 512 × 512 is best).', 'err'); redirect('?page=brand'); } $src = $_FILES['fav']['tmp_name']; }
        elseif (!empty($_POST['fav_from_logo']) && !empty($S['logo']['src']) && !str_ends_with($S['logo']['src'], '.svg')) $src = SITE_DIR . '/' . $S['logo']['src'];
        if ($src) { if (make_favicons($src)) { $S['favicon'] = time(); $msg[] = 'Favicon and phone icons generated'; } else { flash('Could not create the favicon (image library or folder permissions).', 'err'); redirect('?page=brand'); } }
        $S['text'] = (array)($S['text'] ?? []); if (isset($_POST['brand_name']) && ($bn = clean_line($_POST['brand_name'], 60)) !== '') { $S['text']['brand_name'] = $bn; $msg[] = 'Name saved'; }
        $ok = save_state($S, implode(', ', $msg) ?: 'Brand saved'); flash($ok ? (implode('. ', $msg) ?: 'Saved.') . '. Refresh the website once to see it.' : 'Could not save.', $ok ? 'ok' : 'err'); redirect('?page=brand');
    }
    if ($act === 'texts_save') {
        $sc = schema(); $gi = (int)($_POST['g'] ?? 0); $gk = array_keys($sc['texts'])[$gi] ?? null; if ($gk === null) redirect('?page=texts');
        $S['text'] = (array)($S['text'] ?? []);
        foreach ($sc['texts'][$gk] as $k => $f) { $v = trim(str_replace("\r", '', (string)(($_POST['t'] ?? [])[$k] ?? $f['default']))); $v = mb_substr($v, 0, 1500); if ($v === '' || $v === $f['default']) unset($S['text'][$k]); else $S['text'][$k] = $v; }
        $ok = save_state($S, 'Edited texts: ' . $gk); flash($ok ? 'Texts saved and live.' : 'Could not save.', $ok ? 'ok' : 'err'); redirect('?page=texts&g=' . $gi);
    }
    if ($act === 'media_save') {
        $k = (string)($_POST['key'] ?? ''); $dm = $D['media'] ?? []; if (!isset($dm[$k])) redirect('?page=images');
        $S['media'] = (array)($S['media'] ?? []); $gi = (int)($_POST['g'] ?? 0);
        if (isset($_POST['reset'])) { unset($S['media'][$k]); $m = 'Original photo restored.'; }
        else { if (empty($_FILES['photo']['name'])) { flash('Choose a photo first.', 'err'); redirect('?page=images&g=' . $gi); } [$p, $e] = store_image($_FILES['photo']); if ($e) { flash($e, 'err'); redirect('?page=images&g=' . $gi); } $S['media'][$k] = ['src' => $p]; $m = 'Photo replaced and live.'; }
        $ok = save_state($S, 'Photo "' . $k . '" ' . (isset($_POST['reset']) ? 'restored' : 'replaced')); flash($ok ? $m : 'Could not save.', $ok ? 'ok' : 'err'); redirect('?page=images&g=' . $gi);
    }
    if ($act === 'sections_save') { $sc = schema(); $S['sections'] = []; foreach ($sc['sections'] as $k => $s) if (empty($s['always']) && !isset(($_POST['show'] ?? [])[$k])) $S['sections'][$k] = false; save_state($S, 'Changed which sections are shown'); flash('Sections saved.', 'ok'); redirect('?page=sections'); }
    if ($act === 'site_save') {
        $S['site'] = []; foreach ((array)($_POST['s'] ?? []) as $k => $v) if (isset(($D['site'] ?? [])[$k]) && $k !== 'formEndpoint') { $v = clean_line($v, 300); if ($v !== (string)$D['site'][$k]) $S['site'][$k] = $v; }
        $S['seo'] = ['desc' => clean_line($_POST['seo_desc'] ?? '', 300)]; save_state($S, 'Changed contact details'); flash('Contact details saved and live.', 'ok'); redirect('?page=contact');
    }
    if ($act === 'password') { $u = find_user($user['username']); $new = (string)($_POST['new'] ?? ''); if (!$u || !password_verify((string)($_POST['current'] ?? ''), $u['hash'])) flash('Current password is wrong.', 'err'); elseif (!password_ok($new)) flash('New password must be at least 12 characters.', 'err'); else { $all = users(); foreach ($all as &$x) if ($x['username'] === $u['username']) $x['hash'] = password_hash($new, PASSWORD_DEFAULT); unset($x); save_users($all); audit('Changed password'); flash('Password changed.', 'ok'); } redirect('?page=account'); }
    if ($act === 'msg_delete') { $f = DATA_DIR . '/forms.jsonl'; $t = (string)($_POST['time'] ?? ''); if (is_file($f)) { $keep = []; foreach (file($f, FILE_IGNORE_NEW_LINES | FILE_SKIP_EMPTY_LINES) as $l) { $r = json_decode($l, true); if (!is_array($r) || ($r['time'] ?? '') !== $t) $keep[] = $l; } file_put_contents($f, $keep ? implode("\n", $keep) . "\n" : '', LOCK_EX); } flash('Message deleted.', 'ok'); redirect('?page=messages'); }
}
if ($page === 'messages' && isset($_GET['csv'])) { header('Content-Type: text/csv; charset=utf-8'); header('Content-Disposition: attachment; filename="messages-' . date('Ymd') . '.csv"'); $o = fopen('php://output', 'w'); fputcsv($o, ['Time', 'Form', 'Name', 'Email', 'Details']); foreach (messages() as $r) { $f = $r['fields'] ?? []; fputcsv($o, [$r['time'] ?? '', $r['type'] ?? '', $f['name'] ?? '', $f['email'] ?? '', json_encode($f, JSON_UNESCAPED_UNICODE)]); } exit; }

/* ---------- pages ---------- */
$S = state(); $sc = schema(); ob_start();
switch ($page) {
    case 'design':
        $cur = design_now(); $pre = $D['presets'] ?? []; $lab = ['c1' => 'Main colour', 'c2' => 'Accent colour', 'ink' => 'Text', 'muted' => 'Soft text', 'bg' => 'Page background', 'alt' => 'Alternate sections', 'dark' => 'Dark sections'];
        echo '<h1>Design</h1><p class="muted">Change colours, fonts and shape. The preview on the right updates as you type; press <b>Save and publish</b> to make it live.</p><div class="dz"><div>';
        if ($pre) { echo '<div class="card"><h3>Ready-made styles</h3><p class="muted small">One click fills in a whole colour and font set. You can still adjust it.</p><div class="presets">'; foreach ($pre as $p) { $c = $p['design']; echo '<button type="button" class="preset" data-preset="' . h(json_encode($p['design'])) . '"><i style="background:' . h($c['c1'] ?? '#888') . '"></i><i style="background:' . h($c['c2'] ?? '#bbb') . '"></i><i style="background:' . h($c['dark'] ?? '#222') . '"></i><span>' . h($p['name']) . '</span></button>'; } echo '</div></div>'; }
        echo '<form method="post" class="card" id="dform" data-nolive>' . csrf_field() . '<input type="hidden" name="action" value="design_save"><h3>Colours</h3><div class="swatches">';
        foreach ($lab as $k => $l) echo '<label class="sw">' . h($l) . '<span class="swrow"><input type="color" data-c="' . $k . '" value="' . h($cur[$k] ?? '#000000') . '"><input name="d[' . $k . ']" data-h="' . $k . '" value="' . h($cur[$k] ?? '') . '" maxlength="7" spellcheck="false"></span></label>';
        echo '</div><h3 style="margin-top:20px">Fonts</h3><div class="grid2"><label>Headings<select name="d[hf]" data-k="hf">'; foreach (font_list() as $f) echo '<option' . (($cur['hf'] ?? '') === $f ? ' selected' : '') . '>' . h($f) . '</option>'; echo '</select></label><label>Body text<select name="d[bf]" data-k="bf">'; foreach (font_list() as $f) echo '<option' . (($cur['bf'] ?? '') === $f ? ' selected' : '') . '>' . h($f) . '</option>'; echo '</select></label></div>';
        echo '<h3 style="margin-top:20px">Shape</h3><div class="grid2"><label>Corner roundness (px)<input type="range" name="d[radius]" data-k="radius" min="0" max="40" value="' . h($cur['radius'] ?? '14') . '"></label><label>Buttons<select name="d[btn]" data-k="btn">'; foreach (['pill' => 'Pill (very round)', 'solid' => 'Rounded', 'square' => 'Square'] as $k => $l) echo '<option value="' . $k . '"' . (($cur['btn'] ?? 'pill') === $k ? ' selected' : '') . '>' . $l . '</option>'; echo '</select></label></div><div class="row"><button class="btn">Save and publish</button></div></form>';
        echo '<form method="post" data-confirm="Go back to the original design that came with the template?">' . csrf_field() . '<input type="hidden" name="action" value="design_reset"><button class="link danger small">Restore the original design</button></form></div>';
        echo '<div class="pvbox"><div class="pvbar"><span>Live preview</span><a href="../index.html" target="_blank" rel="noopener">open site ↗</a></div><iframe id="pv" src="../index.html?preview=1" title="Preview"></iframe></div></div>'; break;
    case 'brand':
        $L = $S['logo']['src'] ?? ''; $bn = $S['text']['brand_name'] ?? ($sc['texts']['Header, footer and shared parts']['brand_name']['default'] ?? $BRAND);
        echo '<h1>Logo and favicon</h1><p class="muted">Upload your logo once. The favicon (the small icon in the browser tab) and the phone home-screen icons are created for you.</p>';
        echo '<form method="post" enctype="multipart/form-data" class="card">' . csrf_field() . '<input type="hidden" name="action" value="logo_save"><div class="grid2"><div><h3>Logo</h3>' . ($L ? '<div class="logoprev"><img src="../' . h($L) . '" alt="Logo"></div>' : '<p class="muted small">No logo uploaded: the name below is shown as text.</p>') . '<label>Upload a logo (PNG with transparent background or SVG is best)<input type="file" name="logo" accept="image/png,image/jpeg,image/webp,image/svg+xml"></label>' . ($L ? '<label class="chk small"><input type="checkbox" name="logo_remove" value="1"> Remove the logo and show the name as text</label>' : '') . '<label>Business name (shown when there is no logo)<input name="brand_name" value="' . h($bn) . '" maxlength="60"></label></div>';
        echo '<div><h3>Favicon</h3><div class="favprev"><img src="../favicon-32x32.png?v=' . h((string)($S['favicon'] ?? 0)) . '" alt="" width="32" height="32"><img src="../apple-touch-icon.png?v=' . h((string)($S['favicon'] ?? 0)) . '" alt="" width="60" height="60"></div><label>Upload a square image (at least 512 × 512)<input type="file" name="fav" accept="image/png,image/jpeg,image/webp"></label>' . ($L && !str_ends_with($L, '.svg') ? '<label class="chk small"><input type="checkbox" name="fav_from_logo" value="1"> Or make the favicon from my logo</label>' : '') . '<p class="muted small">Browsers keep favicons for a long time: press Ctrl+F5, or reopen the tab, to see a new one.</p></div></div><button class="btn">Save</button></form>'; break;
    case 'texts':
        $gk = array_keys($sc['texts']); $gi = max(0, min(count($gk) - 1, (int)($_GET['g'] ?? 0))); $cur = $S['text'] ?? [];
        echo '<h1>Texts</h1><p class="muted">Change any wording on the website. Leave a box unchanged to keep the original; clear it to go back to the original.</p><div class="jump">'; foreach ($gk as $i => $g) echo '<a href="?page=texts&g=' . $i . '"' . ($i === $gi ? ' style="background:var(--ok-bg);border-color:var(--g)"' : '') . '>' . h($g) . '</a>'; echo '</div>';
        if (!$gk) { echo '<p class="muted">No editable texts found.</p>'; break; }
        echo '<form method="post">' . csrf_field() . '<input type="hidden" name="action" value="texts_save"><input type="hidden" name="g" value="' . $gi . '"><div class="card"><h3>' . h($gk[$gi]) . '</h3>';
        foreach ($sc['texts'][$gk[$gi]] as $k => $f) { $v = $cur[$k] ?? $f['default']; echo '<label>' . h($f['label']) . ($f['long'] ? '<textarea name="t[' . h($k) . ']" rows="' . (strlen($v) > 180 ? 5 : 3) . '">' . h($v) . '</textarea>' : '<input name="t[' . h($k) . ']" value="' . h($v) . '">') . '</label>'; }
        echo '</div><div class="sticky"><button class="btn">Save and publish</button></div></form>'; break;
    case 'images':
        $gk = array_keys($sc['media']); $gi = max(0, min(count($gk) - 1, (int)($_GET['g'] ?? 0))); $mm = merged_media();
        echo '<h1>Photos</h1><p class="muted">Replace any photo on the website. Photos are resized and optimised automatically. "Restore original" brings the first one back.</p><div class="jump">'; foreach ($gk as $i => $g) echo '<a href="?page=images&g=' . $i . '"' . ($i === $gi ? ' style="background:var(--ok-bg);border-color:var(--g)"' : '') . '>' . h($g) . '</a>'; echo '</div>';
        if (!$gk) { echo '<p class="muted">No photos found.</p>'; break; }
        echo '<h2>' . h($gk[$gi]) . '</h2><div class="slots">';
        foreach ($sc['media'][$gk[$gi]] as $k => $f) { $src = (string)($mm[$k]['src'] ?? ''); $url = preg_match('#^https?://#', $src) ? $src : '../' . ltrim($src, '/'); $own = isset(($S['media'] ?? [])[$k]);
            echo '<form class="slot card" method="post" enctype="multipart/form-data">' . csrf_field() . '<input type="hidden" name="action" value="media_save"><input type="hidden" name="key" value="' . h($k) . '"><input type="hidden" name="g" value="' . $gi . '"><b>' . h($f['label']) . '</b><img src="' . h($url) . '" alt="" loading="lazy"><input type="file" name="photo" accept="image/*"><div class="row"><button class="btn sm">Replace photo</button>' . ($own ? '<button class="btn sm ghost" name="reset" value="1">Restore original</button>' : '') . '</div></form>'; }
        echo '</div>'; break;
    case 'sections':
        echo '<h1>Sections</h1><p class="muted">Show or hide whole sections of the pages. Hidden sections are simply not displayed; nothing is deleted.</p><form method="post">' . csrf_field() . '<input type="hidden" name="action" value="sections_save">'; $byPage = []; foreach ($sc['sections'] as $k => $s) if (empty($s['always'])) $byPage[$s['page']][$k] = $s;
        foreach ($byPage as $pg => $items) { echo '<div class="card"><h3>' . h($pg) . '</h3>'; foreach ($items as $k => $s) echo '<label class="chk"><input type="checkbox" name="show[' . h($k) . ']" value="1"' . (($S['sections'][$k] ?? true) === false ? '' : ' checked') . '> ' . h($s['name']) . '</label>'; echo '</div>'; }
        echo '<div class="sticky"><button class="btn">Save sections</button></div></form>'; break;
    case 'contact':
        $names = ['name' => 'Business name', 'phone' => 'Phone', 'email' => 'Email (also receives form messages)', 'address' => 'Address', 'hours' => 'Opening hours', 'whatsapp' => 'WhatsApp number', 'facebook' => 'Facebook link', 'instagram' => 'Instagram link', 'twitter' => 'X / Twitter link', 'youtube' => 'YouTube link', 'linkedin' => 'LinkedIn link'];
        echo '<h1>Contact details</h1><p class="muted">Change a detail once and it updates in the header, footer, contact page and everywhere else.</p><form method="post" class="card">' . csrf_field() . '<input type="hidden" name="action" value="site_save"><div class="grid2">';
        $site = array_merge($D['site'] ?? [], (array)($S['site'] ?? [])); foreach (($D['site'] ?? []) as $k => $dv) { if ($k === 'formEndpoint') continue; echo '<label>' . h($names[$k] ?? ucfirst($k)) . '<input name="s[' . h($k) . ']" value="' . h($site[$k] ?? '') . '"></label>'; }
        echo '</div><h3 style="margin-top:18px">Search engines</h3><label>Short description for Google (about 150 characters)<textarea name="seo_desc" rows="2" maxlength="300">' . h($S['seo']['desc'] ?? '') . '</textarea></label><button class="btn">Save</button></form>'; break;
    case 'messages':
        $all = messages(); echo '<h1>Form messages</h1><p class="muted">Everything sent through the website forms. Each is also emailed to your business email.</p>' . ($all ? '<p><a class="btn sm ghost" href="?page=messages&csv=1">Download as spreadsheet</a></p>' : '');
        if (!$all) echo '<div class="card muted">No messages yet.</div>'; foreach (array_slice($all, 0, 100) as $r) { $f = $r['fields'] ?? []; echo '<div class="card"><div class="subhead"><b>' . h($f['name'] ?? '—') . '</b><span class="tag">' . h($r['type'] ?? 'form') . '</span><span class="muted small">' . h(date('d M Y H:i', strtotime($r['time'] ?? 'now'))) . '</span></div><p class="small">' . h($f['email'] ?? '') . '</p>'; foreach ($f as $k => $v) if (!in_array($k, ['name', 'email'], true)) echo '<p class="small"><b>' . h(ucfirst($k)) . ':</b> ' . nl2br(h($v)) . '</p>'; echo '<form method="post" data-confirm="Delete this message?">' . csrf_field() . '<input type="hidden" name="action" value="msg_delete"><input type="hidden" name="time" value="' . h($r['time'] ?? '') . '"><button class="link danger small">Delete</button></form></div>'; } break;
    case 'account':
        echo '<h1>My account</h1><div class="card"><h3>Change password</h3><form method="post">' . csrf_field() . '<input type="hidden" name="action" value="password"><div class="grid2"><label>Current password<input type="password" name="current" required></label><label>New password (12+ characters)<input type="password" name="new" required minlength="12" autocomplete="new-password"></label></div><button class="btn sm">Change password</button></form></div>'; break;
    case 'health':
        $w = fn($p) => is_writable($p); $chk = [['Website files found', is_file(SITE_DIR . '/index.html'), ''], ['Can save design and texts (studio-config.js)', is_file(SITE_DIR . '/studio-config.js') ? $w(SITE_DIR . '/studio-config.js') : $w(SITE_DIR), 'Make the website folder writable (permissions 755).'], ['Can save contact details (config.js)', is_file(SITE_DIR . '/config.js') ? $w(SITE_DIR . '/config.js') : $w(SITE_DIR), 'Make config.js writable (permissions 644, owner = you).'], ['Photo upload folder', is_dir(uploads_dir()) ? $w(uploads_dir()) : $w(SITE_DIR . '/images'), 'Make the images folder writable (755).'], ['Image library (GD)', function_exists('imagecreatefromstring'), 'cPanel → Select PHP Version → tick "gd".'], ['HTML reader (dom)', class_exists('DOMDocument'), 'cPanel → Select PHP Version → tick "dom" (xml).'], ['Admin data is private', is_file(DATA_DIR . '/.htaccess'), 'The file admin/data/.htaccess is missing: upload it again.'], ['HTTPS', is_https() || php_sapi_name() === 'cli-server', 'Install the free SSL certificate in cPanel → SSL/TLS Status.'], ['PHP 8.0 or newer', PHP_VERSION_ID >= 80000, 'cPanel → MultiPHP Manager.']];
        echo '<h1>Health check</h1><p class="muted">Everything here should be green.</p><div class="card"><table>'; foreach ($chk as [$n, $ok, $hint]) echo '<tr><td class="' . ($ok ? 'okc' : 'errc') . '">' . ($ok ? '✔' : '✖') . '</td><td>' . h($n) . ($ok ? '' : '<br><span class="small errc">' . h($hint) . '</span>') . '</td></tr>'; echo '</table></div><div class="card"><h3>Server</h3><p class="small">Upload limit: <b>' . fmt_bytes(upload_limit()) . '</b> · PHP ' . h(PHP_VERSION) . ' · Version ' . h(app_version()) . '</p></div>'; break;
    default: $page = 'dashboard'; $msgs = count(messages()); $ch = count($S['text'] ?? []); $im = count($S['media'] ?? []);
        echo '<section class="hero"><div><h1>Welcome, ' . h($user['username']) . '</h1><p>Customise <b>' . h($BRAND) . '</b>: colours, fonts, logo, texts and photos, with no code.</p></div><div class="chips"><a class="chip ok" href="../index.html" target="_blank"><i></i><span>Your website</span><b>View it ↗</b></a></div></section><div class="stats"><div class="stat"><span>Texts you changed</span><b>' . $ch . '</b></div><div class="stat"><span>Photos you replaced</span><b>' . $im . '</b></div><div class="stat"><span>Form messages</span><b>' . $msgs . '</b></div></div><h2>Start here</h2><div class="tiles">';
        foreach ([['design', 'settings', 'Design', 'Colours, fonts and shape with a live preview'], ['brand', 'user', 'Logo and favicon', 'Upload your logo; icons are made for you'], ['texts', 'type', 'Texts', 'Edit every heading and paragraph'], ['images', 'image', 'Photos', 'Replace any photo'], ['sections', 'layers', 'Sections', 'Show or hide parts of each page'], ['contact', 'phone', 'Contact details', 'Phone, email, address, social links'], ['messages', 'mail', 'Form messages', $msgs . ' received']] as [$u2, $ic, $t, $d2]) echo '<a class="tile" href="?page=' . $u2 . '"><span class="tic">' . icon($ic) . '</span><b>' . h($t) . '</b><span>' . h($d2) . '</span></a>';
        echo '</div>';
}
$body = ob_get_clean();
layout_app($page, $body, $user);

function icon(string $n): string {
    static $P = ['home' => '<path d="M3 11l9-8 9 8"/><path d="M5 10v10h14V10"/>', 'image' => '<rect x="3" y="4" width="18" height="16" rx="2"/><circle cx="9" cy="10" r="2"/><path d="M21 16l-5-5-8 8"/>', 'video' => '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M10 9l5 3-5 3z"/>', 'news' => '<path d="M4 5h13v14H6a2 2 0 0 1-2-2z"/><path d="M17 8h3v9a2 2 0 0 1-2 2"/><path d="M7 9h7M7 13h7"/>', 'layers' => '<path d="M12 3l9 5-9 5-9-5z"/><path d="M3 13l9 5 9-5"/>', 'grid' => '<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/>', 'user' => '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4 4-6 8-6s8 2 8 6"/>', 'type' => '<path d="M5 6V4h14v2"/><path d="M12 4v16M9 20h6"/>', 'globe' => '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18"/>', 'power' => '<path d="M12 3v9"/><path d="M6.3 6.3a8 8 0 1 0 11.4 0"/>', 'phone' => '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/>', 'mail' => '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>', 'users' => '<circle cx="9" cy="8" r="3.5"/><path d="M2 20c0-3.5 3-5.5 7-5.5s7 2 7 5.5"/><path d="M16 4.5a3.5 3.5 0 0 1 0 7M18 15c2.5.6 4 2.2 4 5"/>', 'clock' => '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>', 'pulse' => '<path d="M3 12h4l3-8 4 16 3-8h4"/>', 'settings' => '<circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M5 5l2 2M17 17l2 2M19 5l-2 2M7 17l-2 2"/>', 'external' => '<path d="M14 4h6v6"/><path d="M20 4l-9 9"/><path d="M18 14v5H5V6h5"/>', 'at' => '<circle cx="12" cy="12" r="4"/><path d="M16 8v5a3 3 0 0 0 6 0v-1a10 10 0 1 0-4 8"/>', 'search' => '<circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/>', 'upload' => '<path d="M12 16V4M7 9l5-5 5 5"/><path d="M4 20h16"/>', 'menu' => '<path d="M4 6h16M4 12h16M4 18h16"/>', 'logout' => '<path d="M15 4h4v16h-4"/><path d="M10 8l-4 4 4 4M6 12h10"/>'];
    return '<svg class="ic" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' . ($P[$n] ?? '') . '</svg>';
}
function layout_public(string $title, string $inner): void { echo '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>' . h($title) . ' – Admin</title><link rel="stylesheet" href="admin.css?v=' . h(app_version()) . '"></head><body class="pub"><main class="authbox"><p class="authsub" style="margin-top:0">' . h(brand_name()) . '</p>' . $inner . '</main><p class="authfoot">Website administration · Authorised staff only</p><script src="admin.js?v=' . h(app_version()) . '"></script></body></html>'; }
function layout_app(string $page, string $body, array $user): void {
    $groups = ['Overview' => ['dashboard' => ['Dashboard', 'home']], 'Customise' => ['design' => ['Design', 'settings'], 'brand' => ['Logo and favicon', 'user'], 'texts' => ['Texts', 'type'], 'images' => ['Photos', 'image'], 'sections' => ['Sections', 'layers'], 'contact' => ['Contact details', 'phone']], 'Inbox' => ['messages' => ['Form messages', 'mail']], 'Administration' => ['account' => ['My account', 'user'], 'health' => ['Health check', 'pulse']]];
    $labels = []; foreach ($groups as $its) foreach ($its as $k2 => $v2) $labels[$k2] = $v2[0]; $init = strtoupper(mb_substr((string)$user['username'], 0, 1));
    echo '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>Admin – ' . h(brand_name()) . '</title><link rel="stylesheet" href="admin.css?v=' . h(app_version()) . '"></head><body class="app" data-limit="' . upload_limit() . '"><input type="checkbox" id="navtoggle" class="navtoggle" aria-label="Menu"><div class="shell"><aside><div class="brand"><span class="bmark">' . h(mb_substr(brand_name(), 0, 1)) . '</span><b>' . h(brand_name()) . '</b><small>Admin</small></div><nav>';
    foreach ($groups as $gn => $items) { echo '<div class="ngroup">' . h($gn) . '</div>'; foreach ($items as $k => [$label, $ic]) echo '<a href="?page=' . $k . '"' . ($page === $k ? ' class="on"' : '') . '>' . icon($ic) . '<span>' . h($label) . '</span></a>'; }
    echo '</nav><div class="me"><span class="av">' . h($init) . '</span><div><b>' . h($user['username']) . '</b><small>owner</small></div><form method="post" action="?page=logout">' . csrf_field() . '<button class="iconbtn" title="Sign out" aria-label="Sign out">' . icon('logout') . '</button></form></div></aside><label for="navtoggle" class="scrim"></label><div class="content"><header class="topbar"><label for="navtoggle" class="burger" aria-label="Open menu">' . icon('menu') . '</label><span class="crumb">' . h(brand_name()) . ' <i>/</i> <b>' . h($labels[$page] ?? 'Dashboard') . '</b></span><span class="grow"></span><a class="btn sm ghost vis" href="../index.html" target="_blank" rel="noopener">View website ' . icon('external') . '</a></header><main>';
    foreach (take_flash() as [$t, $m]) echo '<div class="flash ' . h($t) . '">' . h($m) . '</div>';
    echo $body . '</main></div></div><script src="admin.js?v=' . h(app_version()) . '"></script></body></html>';
}
