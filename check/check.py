"""check.py <folder for the results>: installs, uses, updates and removes the app on a real Windows machine, and writes down what happened"""
import ctypes, functools, glob, hashlib, http.server, json, os, re, shutil, subprocess, sys, threading, time, traceback, winreg
from ctypes import wintypes
import pyautogui
from playwright.sync_api import sync_playwright
OUT = os.path.abspath(sys.argv[1]); HERE = os.path.dirname(os.path.abspath(__file__)); os.makedirs(OUT, exist_ok=True); n = 0; bad = []; pyautogui.FAILSAFE = False
U = ctypes.WinDLL('user32', use_last_error=True); LOCAL = os.environ['LOCALAPPDATA']; APP = LOCAL + r'\Programs\My Market Live'; DATA = LOCAL + r'\My Market Live'; EXE = APP + r'\MyMarketLive.exe'
UN = r'Software\Microsoft\Windows\CurrentVersion\Uninstall\{8D2B6C0E-3F57-4E4C-9C1B-5A7E21F0D9B4}_is1'; RUN = r'Software\Microsoft\Windows\CurrentVersion\Run'
def say(t): print(t, flush=True); open(OUT + '/log.txt', 'a', encoding='utf8').write(str(t) + '\n')
def ok(t, c, x=''):
    global n; n += 1; say(('  ok   ' if c else '  FAIL ') + t + ('' if c else f'   [{str(x)[:400]}]'))
    if not c: bad.append(t)
def part(t): say(f'\n== {t}  ({time.strftime("%H:%M:%S")})')
def shot(name): 
    try: pyautogui.screenshot(OUT + f'/{name}.png')
    except Exception as e: say(f'no picture {name}: {e}')
def reg(path, name=None):
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, path) as k: return winreg.QueryValueEx(k, name)[0] if name else [winreg.EnumValue(k, i)[:2] for i in range(winreg.QueryInfoKey(k)[1])]
    except OSError: return None
def windows():
    l = []
    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def f(h, _):
        if U.IsWindowVisible(h):
            t = ctypes.create_unicode_buffer(300); c = ctypes.create_unicode_buffer(300); U.GetWindowTextW(h, t, 300); U.GetClassNameW(h, c, 300); r = wintypes.RECT(); U.GetWindowRect(h, ctypes.byref(r)); l.append((h, t.value, c.value, (r.left, r.top, r.right, r.bottom)))
        return True
    U.EnumWindows(f, 0); return l
def wait(f, seconds=30, step=.25):
    e = time.time() + seconds
    while time.time() < e:
        try: r = f()
        except Exception: r = None
        if r: return r
        time.sleep(step)
    return None
def win(title='', cls=''): return next((w for w in windows() if (not title or title in w[1]) and (not cls or cls in w[2])), None)
def front(w): U.ShowWindow(w[0], 5); U.SetForegroundWindow(w[0]); time.sleep(.4)
def buttons(h):
    l = []
    @ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def f(c, _):
        t = ctypes.create_unicode_buffer(300); U.GetWindowTextW(c, t, 300); r = wintypes.RECT(); U.GetWindowRect(c, ctypes.byref(r))
        if U.IsWindowVisible(c) and t.value: l.append((t.value.replace('&', ''), (r.left + r.right) // 2, (r.top + r.bottom) // 2))
        return True
    U.EnumChildWindows(h, f, 0); return l
def press(title, text, cls='', seconds=15):
    def go():
        for w in windows():
            if title in w[1] and (not cls or cls in w[2]):
                for t, x, y in buttons(w[0]):
                    if t.startswith(text): front(w); pyautogui.click(x, y); return True
    r = wait(go, seconds)
    if not r: say(f'     no button {text}: {[(w[1], buttons(w[0])) for w in windows() if title in w[1]]}')
    return r
def running(): return 'MyMarketLive' in subprocess.run(['tasklist', '/fo', 'csv'], capture_output=True, text=True).stdout
def ps(c): return subprocess.run(['powershell', '-NoProfile', '-Command', c], capture_output=True, text=True).stdout.strip()
def resolution(w, h):
    class M(ctypes.Structure): _fields_ = [('name', wintypes.WCHAR * 32), ('spec', wintypes.WORD), ('drv', wintypes.WORD), ('size', wintypes.WORD), ('extra', wintypes.WORD), ('fields', wintypes.DWORD), ('u', ctypes.c_byte * 16), ('color', ctypes.c_short), ('duplex', ctypes.c_short), ('y', ctypes.c_short), ('tt', ctypes.c_short), ('coll', ctypes.c_short), ('form', wintypes.WCHAR * 32), ('logp', wintypes.WORD), ('bits', wintypes.DWORD), ('pw', wintypes.DWORD), ('ph', wintypes.DWORD), ('flags', wintypes.DWORD), ('freq', wintypes.DWORD), ('rest', wintypes.DWORD * 8)]
    m = M(); m.size = ctypes.sizeof(M); U.EnumDisplaySettingsW(None, -1, ctypes.byref(m)); m.pw, m.ph, m.fields = w, h, 0x180000; r = U.ChangeDisplaySettingsW(ctypes.byref(m), 0); time.sleep(1); return r, pyautogui.size()

def person(name='settings.txt'): # a file of the person, opened with the key that Windows keeps for this account
    b = open(DATA + '\\data\\' + name, 'rb').read()
    if b[:8] != b'MMLSAFE1': return json.loads(b.decode('utf8'))
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    class Blob(ctypes.Structure): _fields_ = [('n', wintypes.DWORD), ('p', ctypes.c_void_p)]
    v = open(DATA + r'\data\vault.bin', 'rb').read(); t = b"My Market Live, the person's own files"; x, y = ctypes.create_string_buffer(v, len(v)), ctypes.create_string_buffer(t, len(t)); o = Blob()
    if not ctypes.windll.crypt32.CryptUnprotectData(ctypes.byref(Blob(len(v), ctypes.addressof(x))), None, ctypes.byref(Blob(len(t), ctypes.addressof(y))), None, None, 1, ctypes.byref(o)): raise OSError('Windows does not open the key')
    return json.loads(AESGCM(ctypes.string_at(o.p, o.n)).decrypt(b[8:20], b[20:], name.encode()).decode('utf8'))

class App:
    """the page inside the app's own window, over WebView2's debugging port"""
    def __init__(s, pw): s.pw = pw; s.b = None; s.pg = None
    def join(s, seconds=60):
        s.drop(); t = time.time()
        def go():
            b = s.pw.chromium.connect_over_cdp('http://127.0.0.1:9222', timeout=4000); p = [p for c in b.contexts for p in c.pages if '127.0.0.1' in p.url]
            if p and p[0].evaluate("!!document.querySelector('.rail,.nav')"): s.b, s.pg = b, p[0]; return True
        r = wait(go, seconds, .5); s.took = time.time() - t; return bool(r)
    def drop(s):
        try: s.b and s.b.close()
        except Exception: pass
        s.b = s.pg = None
    def cmd(s, k, a=''): r = s.pg.evaluate("([k,a])=>Native.cmd(k,a)", [k, a]); 
    def ask(s, k, a=''): r = s.pg.evaluate("([k,a])=>Native.cmd(k,a)", [k, a]); return json.loads(r) if r else None
def start(*a): return subprocess.Popen([*a], close_fds=True)
def folder(p): return sorted(os.listdir(p)) if os.path.isdir(p) else None
def killall(): subprocess.run(['taskkill', '/f', '/im', 'MyMarketLive.exe'], capture_output=True); [subprocess.run(['taskkill', '/f', '/im', os.path.basename(x)], capture_output=True) for x in glob.glob(HERE + '/files/*.exe')]; time.sleep(1.5)

def main(pw):
    app = App(pw)
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r'Software\Policies\Microsoft\Edge\WebView2\AdditionalBrowserArguments') as k: winreg.SetValueEx(k, 'MyMarketLive.exe', 0, winreg.REG_SZ, '--remote-debugging-port=9222')
    os.environ['WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS'] = '--remote-debugging-port=9222'
    say(ps('(Get-CimInstance Win32_OperatingSystem).Caption')); say(f'screen {pyautogui.size()}, now {resolution(1600, 900)}')
    V = re.search(r'Setup-([\d.]+)\.exe', (glob.glob(HERE + '/files/MyMarketLive-Setup-*.exe') + ['Setup-0.exe'])[0])[1]; prod = HERE + f'/files/MyMarketLive-Setup-{V}.exe'; test = HERE + '/test/MyMarketLive-Setup-2.4.exe'

    if os.path.exists(prod):
        part('the files and their .sha256')
        for f in sorted(glob.glob(HERE + '/files/*.sha256')):
            h, name = open(f).read().split(); mine = ps(f"(Get-FileHash '{HERE}/files/{name}').Hash").lower() if os.path.exists(f'{HERE}/files/{name}') else '-'; ok(f'{name} fits to its .sha256', mine == h, mine)
        part('what Windows Defender says'); D = r'C:\Program Files\Windows Defender\MpCmdRun.exe'
        if os.path.exists(D):
            say('     ' + subprocess.run([D, '-SignatureUpdate'], capture_output=True, text=True).stdout.strip().replace('\n', ' ')[-160:]); say('     signatures from ' + ps('(Get-MpComputerStatus).AntivirusSignatureLastUpdated'))
            for f in glob.glob(HERE + '/files/*.exe'): r = subprocess.run([D, '-Scan', '-ScanType', '3', '-File', os.path.abspath(f), '-DisableRemediation'], capture_output=True, text=True); say(f'     {os.path.basename(f)}: code {r.returncode}: ' + ' '.join(r.stdout.split())[-220:])
        part('the installer, by hand'); p = start(prod); w = wait(lambda: win('My Market Live', 'TWizardForm'), 30); ok('the installer opens', w, windows()); 
        if w: time.sleep(1); shot('install-1'); press('My Market Live', 'Next', 'TWizardForm'); time.sleep(1.2); shot('install-2'); t = time.time(); press('My Market Live', 'Install', 'TWizardForm'); time.sleep(1); shot('install-3'); done = wait(lambda: os.path.exists(APP + r'\unins000.exe') and reg(UN, 'DisplayVersion'), 90); time.sleep(1.5); say(f'     installing took {time.time() - t - 1.5:.1f} s, buttons {buttons(w[0])}'); shot('install-4'); ok('installed', done == V, done); press('My Market Live', 'Finish', 'TWizardForm')
        part('the app, opened by the installer'); t = time.time(); ok('its window opens', wait(lambda: win('My Market Live', 'MyMarketLiveWindow'), 40), windows()); say(f'     window after {time.time() - t:.1f} s'); seen(t, 'start')
        use(app) if app.pg else by_hand()
        copylog('app')
        part('what Windows knows'); u = dict(reg(UN) or []); [say(f'     {k}: {u.get(k)}') for k in ('DisplayName', 'DisplayVersion', 'Publisher', 'EstimatedSize', 'InstallLocation', 'DisplayIcon', 'UninstallString', 'QuietUninstallString', 'URLInfoAbout')]; ok('in the list of installed apps', u.get('DisplayName') == 'My Market Live' and u.get('DisplayVersion') == V, u); s = ps("Get-StartApps | Where-Object Name -like 'My Market*' | ForEach-Object { $_.Name + ' = ' + $_.AppID }"); ok('in the Start menu, once', s == 'My Market Live = MyMarketLive.App', s); ok('icon on the desktop', os.path.exists(os.path.expanduser(r'~\Desktop\My Market Live.lnk')) or os.path.exists(os.path.join(os.environ.get('PUBLIC', ''), 'Desktop', 'My Market Live.lnk'))); ok('does not start with Windows unless asked', reg(RUN, 'My Market Live') is None); say('     signature: ' + ps(f"(Get-AuthenticodeSignature '{prod}').Status")); say('     Defender: ' + ps("(Get-MpComputerStatus).RealTimeProtectionEnabled"))
        if app.pg: tray(app)
        part('the uninstaller, by hand'); app.drop(); p = start(APP + r'\unins000.exe'); w = wait(lambda: win('My Market Live Uninstall'), 20); ok('the uninstaller asks', w, windows()); time.sleep(.8); shot('remove-1')
        if w: press('My Market Live Uninstall', 'Yes'); time.sleep(2.5); shot('remove-2'); press('My Market Live', 'Keep them'); gone = wait(lambda: not os.path.exists(APP), 40); time.sleep(1); shot('remove-3'); press('My Market Live Uninstall', 'OK'); ok('the app was closed and removed', gone and not running(), folder(APP)); ok('lists and alerts stayed', os.path.exists(DATA + r'\data\settings.txt'), folder(DATA)); say(f'     left: {folder(DATA)}'); ok('nothing left in the lists of Windows', reg(UN) is None and not ps("Get-StartApps | Where-Object Name -like 'My Market*'"))
        killall()

    if os.path.exists(test):
        part('an update from 2.4 to 2.5 inside the app (test build: a test key and a server on this machine)'); W = HERE + '/www'; new = W + '/v2.5/MyMarketLive-Setup-2.5.exe'; good = open(new, 'rb').read()
        class Q(http.server.SimpleHTTPRequestHandler):
            def log_message(s, *a): pass
        srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8500), functools.partial(Q, directory=W)); threading.Thread(target=srv.serve_forever, daemon=True).start()
        os.makedirs(DATA + r'\data', exist_ok=True); open(DATA + r'\data\settings.txt', 'w', encoding='utf8').write(json.dumps({'watch': ['INFY.NS', 'ITC.NS', 'SBIN.NS'], 'alerts': [{'code': 'ITC.NS', 'level': 500, 'made': 1798265078932, 'id': '1a2b0f38494', 'dir': 'up', 'on': True}], 'opt': {'auto': False}})) # with a click here, quiet.py tries it without
        r = subprocess.run([test, '/VERYSILENT', '/SUPPRESSMSGBOXES', '/NORESTART', '/TASKS=desktop'], timeout=120); ok('installs without questions', r.returncode == 0 and os.path.exists(EXE), r.returncode); start(EXE); ok('runs', wait(lambda: win('My Market Live', 'MyMarketLiveWindow'), 30)); time.sleep(27); shot('update-0')
        g = gold(0, 110, 430); ok('the app shows by itself that there is a new version', g); g and click(*g); time.sleep(1.5); shot('update-1')
        bad_ = bytearray(good); bad_[4000000] ^= 1; open(new, 'wb').write(bad_); g = gold(380); ok('the page of the new version has its button', g); g and click(*g); time.sleep(5); shot('update-2'); ok('a changed file was deleted, nothing was installed', not folder(DATA + r'\update') and reg(UN, 'DisplayVersion') == '2.4', folder(DATA + r'\update')); open(new, 'wb').write(good)
        g = gold(380); say(f'     clicks at {g}'); t = time.time(); g and click(*g)
        for i in range(14): shot(f'update-3-{i:02d}'); time.sleep(.3)
        ok('installed 2.5', wait(lambda: reg(UN, 'DisplayVersion') == '2.5', 60), reg(UN, 'DisplayVersion')); ok('the app is back by itself', wait(lambda: win('My Market Live', 'MyMarketLiveWindow'), 60)); say(f'     back after {time.time() - t:.1f} s'); time.sleep(7); shot('update-4'); copylog('update')
        d = person(); say('     kept: ' + json.dumps(d)[:400]); ok('lists and alerts are still there', 'INFY.NS' in json.dumps(d.get('lists') or d.get('watch')) and len(d['alerts']) == 1)
        ok('the old files are gone', [x for x in folder(APP) if x.startswith('app-')] == ['app-2.5'], folder(APP)); ok('nothing left of the download', wait(lambda: not folder(DATA + r'\update'), 40), folder(DATA + r'\update'))
        part('removing it without questions, with the data'); app.drop(); subprocess.run([APP + r'\unins000.exe', '/VERYSILENT', '/SUPPRESSMSGBOXES', '/DELETEDATA=1'], timeout=60); ok('nothing is left', wait(lambda: not os.path.exists(APP) and not os.path.exists(DATA), 40) and reg(UN) is None and not running(), (folder(APP), folder(DATA)))
        one = HERE + f'/files/MyMarketLive-{V}.exe'
        if os.path.exists(one):
            part('the .exe that runs without installing'); t = time.time(); start(one); ok('runs', wait(lambda: win('My Market Live', 'MyMarketLiveWindow'), 40)); say(f'     window after {time.time() - t:.1f} s'); [(shot(f'first-{i}'), time.sleep(.05)) for i in range(6)]; time.sleep(6); shot('portable'); w = win('My Market Live', 'MyMarketLiveWindow'); w and U.PostMessageW(w[0], 0x8003, 0, 0); ok('closes when it is asked to', wait(lambda: not running(), 15)); copylog('portable')
        for exe, k in ((next(iter(glob.glob(HERE + '/before/*.exe')), ''), 'before'), (one, 'now')):
            if os.path.exists(exe): part(f'how long a start takes: {k}'); twice(exe, k)
        two = HERE + '/test/MyMarketLive-2.4.exe'
        if os.path.exists(two):
            part('it updates itself from 2.4 to 2.5 (test build)'); D2 = os.path.expanduser(r'~\Downloads\mml'); os.makedirs(D2, exist_ok=True); shutil.copy(two, D2); start(D2 + r'\MyMarketLive-2.4.exe'); ok('runs', wait(lambda: win('My Market Live', 'MyMarketLiveWindow'), 40)); time.sleep(27)
            g = gold(0, 110, 430); ok('it shows by itself that there is a new version', g); g and click(*g); time.sleep(1.5); g = gold(380); say(f'     clicks at {g}'); t = time.time(); g and click(*g)
            ok('the new .exe lies in the same folder', wait(lambda: 'MyMarketLive-2.5.exe' in (folder(D2) or []), 60), folder(D2)); ok('the old .exe is gone', wait(lambda: folder(D2) == ['MyMarketLive-2.5.exe'], 40), folder(D2)); ok('the app is back by itself', wait(lambda: win('My Market Live', 'MyMarketLiveWindow'), 40)); say(f'     back after {time.time() - t:.1f} s'); time.sleep(7); shot('portable-2'); copylog('portable-2'); v = open(OUT + '/log-portable-2.txt', encoding='utf8').readline().strip(); ok('it is version 2.5', v.startswith('My Market Live 2.5'), v); w = win('My Market Live', 'MyMarketLiveWindow'); w and U.PostMessageW(w[0], 0x8003, 0, 0); ok('closes', wait(lambda: not running(), 15))
    say(f'\n{n - len(bad)} of {n} passed'); [say('   failed: ' + b) for b in bad]

def copylog(k):
    f = DATA + r'\data\log.txt'
    if os.path.exists(f): shutil.copy(f, OUT + f'/log-{k}.txt')
def click(x, y): # inside the app's window, from its upper left corner
    w = win('My Market Live', 'MyMarketLiveWindow'); front(w); pyautogui.click(w[3][0] + x, w[3][1] + y); time.sleep(.3)
def gold(x0, x1=9999, y0=60): # the middle of the marigold button between these x and below y0 in the app's window
    w = win('My Market Live', 'MyMarketLiveWindow'); front(w); l, t, r, b = w[3]; pyautogui.moveTo((l + r) // 2, t + 12); time.sleep(.6); im = pyautogui.screenshot().convert('RGB').crop((l, t, r, b)); px = im.load(); P = [(x, y) for y in range(y0, im.height, 2) for x in range(max(6, x0), min(im.width, x1), 2) if abs(px[x, y][0] - 255) < 4 and abs(px[x, y][1] - 179) < 4 and abs(px[x, y][2] - 26) < 6]
    if len(P) < 60: return None
    ys = sorted(y for _, y in P); y = ys[len(ys) // 2]; xs = sorted(x for x, yy in P if abs(yy - y) < 20); return xs[len(xs) // 2], y
def seen(t, name, secs=40): # pictures from the first moment on, until the page is there: the marigold pill of the page in the rail
    k = 0; blank = None
    while time.time() - t < secs:
        w = win('My Market Live', 'MyMarketLiveWindow')
        if w:
            blank = blank or time.time() - t; at = time.time() - t; im = pyautogui.screenshot().convert('RGB'); l, T = w[3][:2]
            if k < 9: im.save(OUT + f'/{name}-{k}.png'); k += 1
            if sum(1 for x in im.crop((l + 14, T + 100, l + 96, T + 150)).getdata() if abs(x[0] - 255) < 4 and abs(x[1] - 179) < 4 and abs(x[2] - 26) < 6) > 150: say(f'     {name}: window after {blank:.1f} s, page after {at:.1f} s'); return at
        time.sleep(.03)
    say(f'     {name}: window after {blank}, no page in {secs} s')
def twice(exe, name): # the very first start, and an ordinary one
    shutil.rmtree(DATA, ignore_errors=True)
    for k in ('first', 'again'):
        t = time.time(); start(exe); ok(f'{name}, {k} start: the page comes', seen(t, f'{name}-{k}')); time.sleep(2); w = win('My Market Live', 'MyMarketLiveWindow'); w and U.PostMessageW(w[0], 0x8003, 0, 0); wait(lambda: not running(), 15); killall()
def by_hand():
    say('     (no debugging port, so with the mouse)'); time.sleep(6); shot('hand-today')
    for k, y in (('funds', 205), ('portfolio', 270), ('news', 335), ('alerts', 400), ('settings', 700)): click(34, y); time.sleep(5); shot('hand-' + k)
def use(app):
    pg = app.pg; pic = lambda k: pg.screenshot(path=OUT + f'/{k}.png'); go = lambda t: pg.locator('.rail>button').filter(has_text=t).first.click(); err = []; pg.on('pageerror', lambda e: err.append(str(e)[:300])); pg.wait_for_timeout(9000); shot('app-window'); say('     ' + pg.evaluate('navigator.userAgent')); say(f'     {app.ask("phone")}')
    q = app.ask('prices'); say(f'     market: {json.dumps(q.get("m"))[:300]}'); l = {k: v.get('p') for k, v in q['q'].items()}; ok('live prices from Yahoo', len(l) >= 8 and '^NSEI' in l, list(l)[:20]); say(f'     {len(l)} prices, such as {dict(list(l.items())[:6])}')
    pic('live-today'); go('Mutual funds'); pg.wait_for_timeout(9000); pic('live-funds'); go('Stocks'); pg.wait_for_timeout(9000); pic('live-markets'); say('     tabs: ' + ', '.join(pg.locator('.mainp [role=tab]').all_inner_texts()[:14]))
    for t in [x for x in pg.locator('.mainp [role=tablist]').first.locator('[role=tab]').all_inner_texts()][1:]:
        try: pg.locator('.mainp [role=tab]').filter(has_text=t).first.click(); pg.wait_for_timeout(7000); pic('live-m-' + re.sub(r'\W+', '', t).lower()); say(f'     {t}: ' + ' | '.join(x.replace('\n', ' ')[:160] for x in pg.locator('.mainp .empty,.mainp .note').all_inner_texts()[:3]))
        except Exception as e: say(f'     {t}: {str(e)[:200]}')
    pg.keyboard.press('Control+k'); pg.wait_for_timeout(400); pg.keyboard.type('reliance'); pg.wait_for_timeout(700); pg.keyboard.press('Enter'); pg.wait_for_timeout(9000); pic('live-stock'); ok('a share opens with its price', '₹' in pg.locator('.stock .huge').inner_text())
    for t in pg.locator('.stock [role=tablist]').last.locator('[role=tab]').all_inner_texts()[1:]:
        try: pg.locator('.stock [role=tab]').filter(has_text=t).first.click(); pg.wait_for_timeout(6500); pic('live-s-' + re.sub(r'\W+', '', t).lower()); say(f'     {t}: ' + ' | '.join(x.replace('\n', ' ')[:160] for x in pg.locator('.stock .empty,.stock .note').all_inner_texts()[:3]))
        except Exception as e: say(f'     {t}: {str(e)[:200]}')
    go('News'); pg.wait_for_timeout(5000); pic('live-news'); st = app.ask('settings'); nw = app.ask('news'); say('     news sources: ' + '; '.join(f"{f['name']} {'ok ' + str(f.get('ok')) if not f.get('err') else f['err']}" for f in st['feeds'])); ok('news came in', len(nw['items']) > 20, len(nw['items']))
    go('Settings'); pg.wait_for_timeout(1200); pg.locator('#s-updates').scroll_into_view_if_needed(); pg.locator('#s-updates').get_by_role('button', name='Look now').click(); pg.wait_for_timeout(5000); pic('live-updates'); say('     updates: ' + pg.locator('#s-updates').inner_text().replace('\n', ' | ')); ok('no script errors', not err, err[:3]); shot('app-window-2'); copylog('use')
    app.cmd('watch', json.dumps(['INFY.NS', 'ITC.NS', 'SBIN.NS'])); app.cmd('alert.add', json.dumps({'code': 'ITC.NS', 'level': 500})); go('Stocks'); pg.wait_for_timeout(1500)

def tray(app):
    part('closing the window with Live watch on'); app.cmd('live', '1'); time.sleep(1.5); w = win('My Market Live', 'MyMarketLiveWindow'); app.drop(); U.PostMessageW(w[0], 0x10, 0, 0); time.sleep(2.5); ok('the window is gone, the app goes on', not win('My Market Live', 'MyMarketLiveWindow') and running()); shot('tray'); subprocess.run([EXE], timeout=20); ok('opening it again shows the same window', wait(lambda: win('My Market Live', 'MyMarketLiveWindow'), 10)); ok('the page is still there', app.join(20)); app.cmd('live', '')

try:
    with sync_playwright() as pw: main(pw)
except Exception: say(traceback.format_exc()); shot('broken'); say(windows()); copylog('broken')
