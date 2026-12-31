"""check.py <api level> <folder for the results> [part ...]: the app on a real Android system in the emulator. Does it find, load and install a new version by itself, with a click, and where Android asks?
Needs a running emulator, adb, and the files of build.sh beside this script. From Android 12 on with the real page, before that with a small test page, because the web viewer of old emulators is too old for the real one."""
import functools, hashlib, http.server, json, os, re, shutil, subprocess, sys, threading, time, traceback, xml.etree.ElementTree as E
API = int(sys.argv[1]); OUT = os.path.abspath(sys.argv[2]); ONLY = sys.argv[3:]; HERE = os.path.dirname(os.path.abspath(__file__)); os.makedirs(OUT, exist_ok=True); ID = 'com.debasish.mymarketlive'; REAL = API >= 31; OLD, NEW = ('old', 'new35' if API >= 37 else 'new') if REAL else ('mini-old', 'mini-new')
n = 0; bad = []; LOG = open(OUT + '/log.txt', 'a', encoding='utf8')
def say(t): print(t, flush=True); LOG.write(str(t) + '\n'); LOG.flush()
def ok(t, c, x='', sight=False): # sight: it asks for a text on the page
    global n
    if sight and not c and blind(): say(f'  ----  {t}: this web viewer does not tell its text, see the picture'); return c
    n += 1; say(('  ok   ' if c else '  FAIL ') + t + ('' if c else f'   [{str(x)[:600]}]'))
    if not c: bad.append(t); shot(f'fail-{n}')
    return c
def adb(*a, t=120):
    try: return subprocess.run(['adb', *a], capture_output=True, text=True, errors='replace', timeout=t)
    except subprocess.TimeoutExpired: say(f'     adb {" ".join(a)[:80]} took more than {t} s'); return subprocess.CompletedProcess(a, 1, '', '')
def sh(c, t=60): return adb('shell', c, t=t).stdout.strip()
def shot(name):
    b = subprocess.run(['adb', 'exec-out', 'screencap', '-p'], capture_output=True, timeout=60).stdout
    if b[:4] == b'\x89PNG':
        open(f'{OUT}/{name}.png', 'wb').write(b)
        try:
            from PIL import Image
            i = Image.open(f'{OUT}/{name}.png').convert('RGB'); i.thumbnail((540, 1200)); i.save(f'{OUT}/{name}.jpg', quality=80); os.remove(f'{OUT}/{name}.png')
        except Exception as e: say(f'     picture: {e}')
def wait(f, seconds=30, step=.5):
    e = time.time() + seconds
    while time.time() < e:
        try: r = f()
        except Exception: r = None
        if r: return r
        time.sleep(step)
    return None
def part(k, t):
    if ONLY and k not in ONLY: return False
    say(f'\n== {t}  ({time.strftime("%H:%M:%S")})'); sh('logcat -c'); return True

# ---------------------------------------------------------------- GitHub, played by this computer
class Hub:
    file = None; version = '2.5'; sha = None; asked = 0; loads = 0
def offer(apk, change=False): b = bytearray(open(f'{HERE}/{apk}.apk', 'rb').read()); Hub.sha = hashlib.sha256(b).hexdigest(); b[30000] ^= change; Hub.file = bytes(b); Hub.loads = Hub.asked = 0
class Q(http.server.BaseHTTPRequestHandler):
    def log_message(s, *a): pass
    def do_GET(s):
        if s.path.startswith('/latest.json'): Hub.asked += 1; b = json.dumps({'version': Hub.version, 'date': '2026-12-29', 'title': 'Test build', 'say': 'Only a test.', 'changes': [{'kind': 'New', 'on': ['android', 'windows'], 'text': 'A line for the test.'}], 'files': {'android': {'name': f'MyMarketLive-{Hub.version}.apk', 'size': len(Hub.file), 'sha256': Hub.sha}}}).encode()
        else: Hub.loads += 1; b = Hub.file
        s.send_response(200); s.send_header('Content-Length', str(len(b))); s.end_headers(); s.wfile.write(b)
threading.Thread(target=http.server.ThreadingHTTPServer(('127.0.0.1', 8500), Q).serve_forever, daemon=True).start()

# ---------------------------------------------------------------- the phone
def ver():
    v = (re.search(r'versionName=(\S+)', sh(f'dumpsys package {ID}')) or [None, None])[1]
    if v and SEEN[0] and v > SEEN[0]: AT[0] = time.time()
    SEEN[0] = v; return v
SEEN = [None]
def pid(): return sh(f'pidof {ID}')
def top(): m = re.search(r'(?:topResumedActivity|mResumedActivity|ResumedActivity)[:=] ?ActivityRecord\{\S+ \S+ (\S+)', sh('dumpsys activity activities')); return m[1] if m else ''
def screen():
    sh('rm -f /sdcard/u.xml; uiautomator dump /sdcard/u.xml', 40); x = sh('cat /sdcard/u.xml')
    try: root = E.fromstring(x[x.index('<?xml'):])
    except (ValueError, E.ParseError): return []
    l = []
    for e in root.iter('node'):
        a = e.attrib; b = [int(v) for v in re.findall(r'\d+', a.get('bounds', ''))]
        if len(b) == 4 and (a.get('text') or a.get('content-desc') or a.get('checkable') == 'true'): l.append((a.get('text') or a.get('content-desc') or '', (b[0] + b[2]) // 2, (b[1] + b[3]) // 2, a.get('checkable') == 'true', a.get('checked') == 'true', a.get('resource-id', '')))
    return l
def texts(): return ' | '.join(t[0] for t in screen() if t[0])
def find(*want): return next((t for w in want for t in screen() if w.lower() in t[0].lower()), None)
def gold(): # the wide marigold button of the page, by its colour: the web viewer of Android 12 does not always tell what stands on the page
    import io; from PIL import Image
    i = Image.open(io.BytesIO(subprocess.run(['adb', 'exec-out', 'screencap', '-p'], capture_output=True, timeout=60).stdout)).convert('RGB'); px = i.load(); rows = []
    for y in range(i.height // 8, i.height * 3 // 4, 4):
        xs = [x for x in range(0, i.width, 6) if abs(px[x, y][0] - 255) < 9 and abs(px[x, y][1] - 179) < 9 and abs(px[x, y][2] - 26) < 12]
        if len(xs) * 6 > 180: rows.append((y, xs))
    return (sum(rows[len(rows) // 2][1]) // len(rows[len(rows) // 2][1]), rows[len(rows) // 2][0]) if len(rows) > 12 else None
def blind(): return ID in top() and not [t for t in screen() if t[0] and t[0] != 'My Market Live']
def tap(*want, seconds=25, exact=False):
    def go(): return next((t for w in want for t in screen() if (t[0].strip().lower() == w.lower() if exact else w.lower() in t[0].lower())), None)
    t = wait(go, seconds)
    if t: sh(f'input tap {t[1]} {t[2]}'); return t[0]
    g = gold() if 'Update now' in want else None
    if g: say(f'     {want[0]}: found by its colour at {g}'); sh(f'input tap {g[0]} {g[1]}'); return want[0]
    say(f'     nothing to tap with {want}: {texts()[:700]}'); return None
def notes(): x = sh('dumpsys notification --noredact', 40); return [(a.strip(), b.strip()) for p in x.split('NotificationRecord(')[1:] if ID in p[:300] for a, b in [((re.search(r'android\.title=\S+ \((.*?)\)\n', p) or ['', ''])[1], (re.search(r'android\.text=\S+ \((.*?)\)\n', p) or ['', ''])[1])]]
def told(t): return next((x for x in notes() if t in x[0]), None)
def job(k): r = adb('shell', f'cmd jobscheduler run -f {ID} {k}'); return (r.stdout + r.stderr).strip()
def allow(yes): sh(f'appops set {ID} REQUEST_INSTALL_PACKAGES {"allow" if yes else "default"}')
def home(): sh('input keyevent KEYCODE_HOME'); time.sleep(1)
def opens(what=None): sh(f"am start -W -n {ID}/.MainActivity" + (f" --es open '{what}'" if what else '')); time.sleep(1)
def keep(d): # the app's own file, written before its first start
    p = OUT + '/settings.txt'; open(p, 'w', encoding='utf8').write(json.dumps(d)); adb('push', p, '/data/local/tmp/settings.txt'); f = f'/data/data/{ID}/files'; u = sh(f'stat -c %u /data/data/{ID}'); sh(f'mkdir -p {f}; cp /data/local/tmp/settings.txt {f}/settings.txt; chown -R {u}:{u} {f}; chmod 700 {f}; restorecon -R {f}'); os.remove(p)
def kept(): # only what a version before 2.6 wrote can be read from outside
    try: return json.loads(sh(f'cat /data/data/{ID}/files/settings.txt'))
    except ValueError: return {}
def kept_there(): # the lists of the person, seen in the page, and nothing to read in the file
    closed = sh(f'head -c 8 /data/data/{ID}/files/settings.txt') == 'MMLSAFE1'; opens('mine'); time.sleep(3)
    def go(): # the sign of the opening can still lie over the page and take the first tap
        if all(x in texts() for x in ('INFY', 'ITC', 'SBIN')): return True
        g = find('My stocks'); g and sh(f'input tap {g[1]} {g[2]}'); time.sleep(2)
    r = wait(go, 45, 1); sh('input keyevent BACK'); return closed and (r or blind())
MINE = {'watch': ['INFY.NS', 'ITC.NS', 'SBIN.NS'], 'alerts': [{'code': 'ITC.NS', 'level': 500, 'made': 1798265078932, 'id': '1a2b0f38494', 'dir': 'up', 'on': True}]}
AT = [0]
def fresh(apk, permission=True, opt=None, offers=NEW, change=False):
    time.sleep(max(0, AT[0] + 35 - time.time())) # Android asks when a second update without a tap comes within 30 seconds
    offer(offers, change); sh('cmd statusbar collapse'); sh('cmd notification cancel_all 2>/dev/null; service call notification 1 >/dev/null'); adb('uninstall', ID); r = adb('install', '-i', 'com.google.android.packageinstaller', f'{HERE}/{apk}.apk')
    if 'Success' not in r.stdout: say('     install: ' + (r.stdout + r.stderr)[-300:])
    if API >= 33: sh(f'pm grant {ID} android.permission.POST_NOTIFICATIONS')
    adb('reverse', 'tcp:8500', 'tcp:8500'); allow(permission); keep({**MINE, 'opt': {'heard': True, 'allowed': True, **(opt or {})}})
def ready(seconds=40):
    def go():
        if find("isn't responding"): tap('Wait', exact=True) # the emulator's own launcher or keyboard
        return find('Nifty 50', 'Small test page')
    return wait(go, seconds, 1)
def bg(seconds=70): # the app is left, and its job does the rest; when the phone takes its time with the job, it is started by hand
    home(); t = time.time(); r = wait(lambda: ver() == '2.5', 45, 1)
    if not r: say(f'     the job did not run in 45 s, started by hand: {job(25)}'); r = wait(lambda: ver() == '2.5', seconds, 1)
    say(f'     version {ver()} {time.time() - t:.0f} s after leaving the app'); return bool(r)
def crashes(k): x = sh('logcat -d -b crash'); i = x.find('Process: ' + ID); ok('no crash', i < 0 and not sh(f'ls /data/data/{ID}/files | grep -i crash'), x[max(0, i - 200):i + 1500]); open(f'{OUT}/logcat-{k}.txt', 'w', encoding='utf8').write('\n'.join(l for l in sh('logcat -d', 40).splitlines() if re.search(r'mymarketlive|PackageInstaller|PackageManager|JobScheduler|ackageinstaller|chromium', l))[-60000:])
def timeline(k, secs=12): # what a person sees from the tap on the icon on: nothing, one colour, or the page
    sh(f'am force-stop {ID}'); home(); time.sleep(1.5); l = []; t = time.time(); threading.Thread(target=lambda: sh(f'am start -n {ID}/.MainActivity')).start(); from PIL import Image, ImageStat; import io
    while time.time() - t < secs:
        at = time.time() - t; b = subprocess.run(['adb', 'exec-out', 'screencap', '-p'], capture_output=True, timeout=60).stdout
        try: i = Image.open(io.BytesIO(b)).convert('RGB')
        except Exception: continue
        w, h = i.size; m = i.crop((0, h // 12, w, h - h // 14)).resize((90, 180)); d = sum(ImageStat.Stat(m).stddev) / 3; q = 'empty' if d < 1.5 else 'something'
        i.resize((w // 3, h // 3)).save(f'{OUT}/t-{k}-{at:05.1f}.jpg', quality=70); l.append((round(at, 1), q, round(d, 1)))
    say(f'     {k}: {l}')
def toggle(): # Android's page "Install unknown apps"
    t = wait(lambda: next((x for x in screen() if x[3]), None), 20)
    if t: sh(f'input tap {t[1]} {t[2]}'); time.sleep(1.5)
    return bool(t)

def ours(): # the app itself, and the web viewer that draws its page
    l = [x.split() for x in sh('ps -A -o PID,NAME').splitlines()]; return {('app' if x[1] == ID else 'page'): x[0] for x in l if len(x) > 1 and (x[1] == ID or 'sandboxed_process' in x[1] and 'webview' in x[1])}
def work(): return {k: sum(int(v) for v in sh(f'cat /proc/{p}/stat').rsplit(')', 1)[1].split()[11:13]) / 100 for k, p in ours().items()}
def frames(): return int((re.search(r'Total frames rendered: (\d+)', sh(f'dumpsys gfxinfo {ID}')) or [0, 0])[1])
def memory():
    r = {}
    for k, p in ours().items():
        x = sh(f'dumpsys meminfo {p}', 60); f = lambda t: int((re.search(t + r'\s+(\d+)', x) or [0, 0])[1]) // 1024; r[k] = {'all': f('TOTAL PSS:') or f('TOTAL'), 'java': f('Java Heap:'), 'native': f('Native Heap:'), 'graphics': f('Graphics:'), 'code': f('Code:')}
    r['together'] = sum(v['all'] for v in r.values()); return r
def rest(k, t, secs=60): # nothing is touched: what does it do by itself?
    a, f = work(), frames(); time.sleep(secs); z, g = work(), frames(); say(f'     {k} {t}, {secs} s at rest: processor {({n: round(z[n] - a.get(n, 0), 1) for n in z})} s, {g - f} pictures drawn')
def weigh(apk, turn):
    fresh(apk, opt={'every': 5}, offers=apk); [sh(f'settings put global {x}_scale 1') for x in ('window_animation', 'transition_animation', 'animator_duration')]; sh('logcat -c'); opens(); ready(90); time.sleep(45); v = f'{apk} {ver()} turn {turn + 1}'
    if not turn: shot(apk)
    say(f'     {v}, first page: memory {memory()} MB'); rest(v, 'first page'); sh(f'dumpsys gfxinfo {ID} reset'); a = work(); t = time.time()
    for c in ('RELIANCE', 'INFY', 'TCS', 'SBIN', 'TATASTEEL', 'HDFCBANK'):
        sh(f"am start -n {ID}/.MainActivity --es open '{c}.NS'"); time.sleep(4); sh('input swipe 540 1700 540 700 300'); time.sleep(1.5); sh('input keyevent BACK'); time.sleep(1.5)
    for n in ('Mutual funds', 'Portfolio', 'News', 'Stocks'):
        x = find(n); x and sh(f'input tap {x[1]} {x[2]}'); time.sleep(3)
    z = work(); g = sh(f'dumpsys gfxinfo {ID}'); q = lambda t: (re.search(t + r'[^\d]*([\d.]+)(?: \(([\d.]+)%\))?', g) or [0, 0, 0]); say(f'     {v}, six shares and four tabs in {time.time() - t:.0f} s: processor {({n: round(z[n] - a.get(n, 0), 1) for n in z})} s, {q("Total frames rendered")[1]} pictures, {q("Janky frames")[2]}% late, half in {q("50th percentile")[1]} ms, 95% in {q("95th percentile")[1]} ms')
    time.sleep(20); say(f'     {v}, after it: memory {memory()} MB'); sh(f"am start -n {ID}/.MainActivity --es open 'RELIANCE.NS'"); time.sleep(12); rest(v, 'on a share'); (shot(apk + '-share') if not turn else None); sh('input keyevent BACK'); home(); time.sleep(25); say(f'     {v}, in the background: memory {memory()} MB'); crashes(apk + str(turn))

def main():
    say(f'Android {sh("getprop ro.build.version.release")}, API {sh("getprop ro.build.version.sdk")}, {sh("getprop ro.product.model")}, web viewer {(re.search(r"versionName=(\S+)", sh("dumpsys package com.google.android.webview")) or re.search(r"versionName=(\S+)", sh("dumpsys package com.android.webview")) or ["", "?"])[1]}, {sh("date")}')
    if part('start', 'the first start'):
        fresh(OLD, permission=False); t = time.time(); opens(); ok('the page is there', ready(60), texts()[:500]); say(f'     after {time.time() - t:.0f} s: {texts()[:300]}'); time.sleep(6); shot('start'); ok('it asked for a new version by itself', not REAL or Hub.asked >= 1, Hub.asked); ok('and loaded nothing without permission to install', Hub.loads == 0, Hub.loads); crashes('start')
        if REAL: timeline('second'); timeline('third')
    if REAL and part('timing', 'where the time goes at a start'):
        fresh('timed')
        for k in ('first', 'again'):
            sh(f'am force-stop {ID}'); home(); time.sleep(2); sh('logcat -c'); opens(); time.sleep(16); l = sh('logcat -d -v time', 40).splitlines(); say(f'     {k}:'); [say('       ' + re.sub(r'^\S+ (\S+) .*?(START u0|Start proc|Displayed|"TT)', r'\1 \2', x)[:200]) for x in l if ID in x and re.search('START u0|Start proc|Displayed', x) or '"TT' in x]
    if REAL and part('note', 'the note about the permission, and Android\'s page for it'):
        fresh(OLD, permission=False, opt={'allowed': False}); Hub.version = '2.4'; opens(); ready(); time.sleep(5); ok('the first page asks', find('New versions can install themselves'), texts()[:500]); shot('note-1'); tap('Allow', exact=True); time.sleep(2.5); shot('note-2'); ok('Android\'s page opens', 'settings' in top().lower(), top()); ok('the switch is there', toggle(), texts()[:400]); shot('note-3'); sh('input keyevent KEYCODE_BACK'); time.sleep(4); ok('back in the app', ID in top(), top()); ok('Android has allowed it', 'allow' in sh(f'appops get {ID} REQUEST_INSTALL_PACKAGES'), sh(f'appops get {ID} REQUEST_INSTALL_PACKAGES')); ready(); time.sleep(2); ok('the note is gone', not find('New versions can install themselves'), texts()[:300]); shot('note-4'); crashes('note'); Hub.version = '2.5'
    if API >= 31 and part('silent', 'by itself, after the app was left'):
        fresh(OLD); opens(); ready(); time.sleep(4); ok('the installed one is 2.4', ver() == '2.4', ver()); r = bg(); ok('2.5 was installed without a tap', r, ver()); ok('nobody saw a question', 'nstaller' not in top(), top()); m = wait(lambda: told('is now version 2.5'), 40); time.sleep(1); shot('silent-1'); ok('a quiet message says it', m, notes()); ok('lists are still there, in a closed file', kept_there(), texts()[:400]); ok('the file was loaded once', Hub.loads == 1, Hub.loads)
        sh('cmd statusbar expand-notifications'); time.sleep(4); shot('silent-2'); tap('is now version 2.5'); t = time.time(); r = wait(lambda: find('This is the version you have'), 20)
        if not r and not find('Do Not Disturb') is None: say('     the row of messages was still moving, once more'); sh('cmd statusbar expand-notifications'); time.sleep(4); tap('is now version 2.5'); r = wait(lambda: find('This is the version you have'), 30)
        say(f'     {time.time() - t:.0f} s after the tap'); shot('silent-3'); ok('a tap on it shows what is new', ID in top() and r, texts()[-600:]); ok('nothing is left of the file', not sh(f'ls /data/data/{ID}/files/update'), sh(f'ls -la /data/data/{ID}/files/update')); crashes('silent')
    if API >= 31 and part('live', 'by itself, with Live watch on'):
        fresh(OLD, opt={'live': True}); opens(); ready(); time.sleep(6); live = lambda: 'LiveService' in sh(f'dumpsys activity services {ID}'); ok('Live watch runs', live(), sh(f'dumpsys activity services {ID}')[:300]); r = bg(); ok('2.5 was installed without a tap', r, ver()); ok('Live watch runs again by itself', wait(live, 20), sh(f'dumpsys activity services {ID}')[:300]); time.sleep(3); shot('live-1'); say(f'     messages: {notes()}'); crashes('live')
    if API >= 31 and part('busy', 'while NSE is open'):
        fresh('busy'); opens(); ready(); time.sleep(4); home(); time.sleep(8); say('     ' + job(25)); time.sleep(12); ok('the file is loaded, but not installed', ver() == '2.4' and Hub.loads == 1, (ver(), Hub.loads)); say('     ' + job(25)); time.sleep(8); ok('still waiting, and not loaded again', ver() == '2.4' and Hub.loads == 1, (ver(), Hub.loads)); j = sh('dumpsys jobscheduler'); ok('the next try is planned', re.search(rf'{ID}.*UpdateJob', j) and '/25' in j, [l for l in j.splitlines() if ID in l][:6]); ok('and it bothers nobody', not told('is ready'), notes()); opens(); ready(20); shot('busy-1'); crashes('busy')
    if part('click', 'with a click in the app'):
        fresh(OLD); opens('update' if REAL else None); ready() if not REAL else wait(lambda: find('Update now'), 40); time.sleep(2); shot('click-1'); t = time.time(); tap('Update now'); time.sleep(.8); shot('click-2')
        if API < 31: asks_android('click')
        ok('2.5 is installed', wait(lambda: ver() == '2.5', 60), ver()); say(f'     {time.time() - t:.0f} s after the tap'); time.sleep(5); shot('click-3'); m = wait(lambda: told('is now version 2.5'), 40); ok('a message leads back to the app', m and 'open the app' in m[1], notes()); sh('cmd statusbar expand-notifications'); time.sleep(2); tap('is now version 2.5'); time.sleep(5); ok('a tap on it opens the app', ID in top(), top()); REAL and ok('with what is new', wait(lambda: find('This is the version you have'), 30), texts()[-600:], sight=True); shot('click-4'); ok('lists are still there, in a closed file', kept_there(), texts()[:400]); crashes('click')
    if part('allow', 'with a click, before Android has allowed it'):
        fresh(OLD, permission=False); opens('update' if REAL else None); wait(lambda: find('Allow and update', 'Update now'), 40); shot('allow-1'); tap('Allow and update', 'Update now'); time.sleep(3); ok('Android\'s page opens first', 'settings' in top().lower(), top()); toggle(); shot('allow-2'); p = pid(); sh('input keyevent KEYCODE_BACK'); time.sleep(3); say(f'     the app {"went on" if p and p == pid() else "was started again by Android"}'); shot('allow-3')
        if API < 31: asks_android('allow')
        ok('then it goes on by itself, and 2.5 is installed', wait(lambda: ver() == '2.5', 60), (ver(), top(), texts()[:300])); crashes('allow')
    asks, wants = ('asks', 'asks-new') if REAL else (OLD, NEW) # an Android that wants a tap for each update: the new file was made for an old Android
    if part('asks', 'an Android that asks each time'):
        fresh(asks, offers=wants); opens('update' if REAL else None); wait(lambda: find('Update now'), 40); tap('Update now'); d = wait(lambda: 'nstaller' in top(), 30); ok('Android asks', d, (top(), texts()[:300])); time.sleep(1.5); shot('asks-1'); say(f'     it says: {texts()[:300]}'); tap('Cancel', exact=True); time.sleep(3); ok('after Cancel the app offers it again', ver() == '2.4' and wait(lambda: find('Update now') or gold(), 15), texts()[:400]); shot('asks-2'); tap('Update now'); asks_android('asks'); ok('2.5 is installed after the tap', wait(lambda: ver() == '2.5', 60), ver()); crashes('asks')
        fresh(asks, offers=wants); opens(); ready(); time.sleep(4); home(); time.sleep(8); say('     ' + job(25)); m = wait(lambda: told('Version 2.5 is ready'), 40); ok('from the background it sends a message', m, notes()); ok('and installs nothing', ver() == '2.4', ver()); shot('asks-3'); say('     ' + job(25)); time.sleep(8); ok('one message, not two', len([x for x in notes() if 'is ready' in x[0]]) == 1, notes()); sh('cmd statusbar expand-notifications'); time.sleep(2); shot('asks-4'); tap('Version 2.5 is ready'); asks_android('asks-bg'); ok('a tap on the message and one on Update install it', wait(lambda: ver() == '2.5', 60), (ver(), top(), texts()[:300])); crashes('asks-bg')
        fresh(asks, offers=wants); opens('update' if REAL else None); wait(lambda: find('Update now'), 40); tap('Update now'); wait(lambda: 'nstaller' in top(), 30); home(); time.sleep(2); opens(); time.sleep(3); say(f'     left Android\'s question with the home button, back in the app: {top()}'); shot('asks-5'); sh('input keyevent KEYCODE_BACK') if 'nstaller' in top() else None; time.sleep(11); ok('the button comes back', find('Update now') or gold(), texts()[:400], sight=True)
    if part('wrong', 'files that are not right'):
        fresh(OLD, change=True); opens('update' if REAL else None); wait(lambda: find('Update now'), 40); tap('Update now'); ok('a changed file is refused and told', wait(lambda: find('SHA-256 is different'), 25), texts()[:400], sight=True); shot('wrong-1'); ok('nothing was installed, nothing is left', ver() == '2.4' and not sh(f'ls /data/data/{ID}/files/update'), ver()); k = Hub.loads; home(); time.sleep(3); job(25); time.sleep(9); ok('it does not load it again and again', Hub.loads == k, (k, Hub.loads))
        if REAL: fresh(OLD, offers='foreign'); opens('update'); wait(lambda: find('Update now'), 40); tap('Update now'); ok('a file with another signature is refused by Android and told', wait(lambda: find('could not be installed'), 40), texts()[:500], sight=True); say('     ' + str(find('could not be installed'))[:200]); shot('wrong-2'); ok('2.4 is still there', ver() == '2.4', ver())
        crashes('wrong')
    if API >= 31 and part('off', 'with "Install them automatically" switched off'):
        fresh(OLD, opt={'auto': False}); opens(); ready(); time.sleep(4); home(); time.sleep(7); say('     ' + job(25)); m = wait(lambda: told('Version 2.5 is ready'), 25); time.sleep(5); ok('it only says that a version is there', m and ver() == '2.4' and Hub.loads == 0, (notes(), ver(), Hub.loads)); fresh(OLD, opt={'updates': False}); opens(); ready(); time.sleep(8); home(); time.sleep(7); say('     ' + job(24)); time.sleep(8); ok('without looking it asks nothing', Hub.asked == 0 and ver() == '2.4' and not told('is ready'), (Hub.asked, ver(), notes())); crashes('off')
    if part('watch', 'the rules for files made for Android 15: the edges of the screen, and Live watch for hours and after a restart'):
        limit = API >= 35 and sh('device_config put activity_manager data_sync_fgs_timeout_duration 15000; device_config get activity_manager data_sync_fgs_timeout_duration'); Hub.version = '2.5'; fresh(NEW, opt={'live': True}); opens(); ready(); time.sleep(6)
        say(f'     the installed file is made for {(re.search(r"targetSdk=([0-9]+)", sh(f"dumpsys package {ID}")) or ["", "?"])[1]}'); bars = {k: [int(v) for v in re.findall(r'\d+', f)] for k, f in re.findall(r'type=(statusBars|navigationBars)\S* .{0,40}?(?:m?[fF]rame)=(\[\S+)', sh('dumpsys window'))}; wh = [int(v) for v in re.findall(r'\d+', sh('wm size'))[-2:]]; l = [t for t in screen() if t[0]]; shot('watch-light'); say(f'     screen {wh}, bars {bars}, first {l[:2]}, last {l[-2:]}')
        top_, low = (bars.get('statusBars') or [0, 0, 0, 0])[3], (bars.get('navigationBars') or [0, wh[1], 0, 0])[1]; a, b = next((t for t in l if t[0] in ('Stocks', 'Small test page') or 'Nifty 50' in t[0]), None), next((t for t in l if t[0] == 'News'), None); ok('the page begins below the status bar', a and a[2] > top_ > 0, (a, top_)) if bars else say('     this Android does not tell where its bars are, see the picture'); REAL and ok('and ends above the bar for going back', b and b[2] < low, (b, low), sight=True)
        one = lambda: ' '.join(x.strip() for x in sh(f'dumpsys activity services {ID}').splitlines() if 'LiveService' in x or 'oreground' in x)[:700]; on = lambda: 'LiveService' in one() and 'isForeground=true' in one(); ok('Live watch runs', on(), one()); say('     ' + (re.search(r'isForeground=true.{0,60}', one()) or ['?'])[0]); home(); time.sleep(45); ok(f'and still runs after the limit for other services{f" ({limit} ms in this test)" if limit else ""}', on() and not told('Live watch has stopped'), (one(), notes())); sh('cmd uimode night yes'); opens(); time.sleep(5); shot('watch-dark'); sh('cmd uimode night no'); time.sleep(3); shot('watch-light-again'); API >= 35 and sh('device_config delete activity_manager data_sync_fgs_timeout_duration'); crashes('watch')
        home(); time.sleep(2); say('     the phone starts again'); adb('reboot'); t = time.time(); time.sleep(12); adb('wait-for-device', t=300); up = wait(lambda: sh('getprop sys.boot_completed', 20) == '1', 300, 3); say(f'     it is up after {time.time() - t:.0f} s'); r = up and wait(lambda: 'LiveService' in one(), 120, 3); ok('Live watch is back after a restart, without opening the app', r and on(), (up, one(), notes())); say(f'     {time.time() - t:.0f} s after the restart; messages: {notes()}'); adb('root'); time.sleep(4); adb('wait-for-device'); sh('input keyevent 82'); shot('watch-again'); crashes('watch-again')
    # only when named: how much one version works and needs against another, with the real internet
    if 'weigh' in ONLY and part('weigh', 'processor, graphics and memory: ' + ' and '.join(f[:-4] for f in sorted(os.listdir(HERE)) if f.startswith('weigh-'))):
        for turn in range(2):
            for f in sorted(os.listdir(HERE)):
                if f.startswith('weigh-') and f.endswith('.apk'): weigh(f[:-4], turn)
    # only when named: a tapped alert starts the app: does the share open each time?
    if 'cold' in ONLY and part('cold', 'a share opens when the app was closed'):
        fresh('released'); ev = lambda: [l[6:18] + ' ' + re.sub(r'\s+', ' ', l[40:])[:150] for l in sh('logcat -b events -d', 40).splitlines() if 'mymarketlive' in l and re.search('wm_(create|relaunch|destroy|new_intent|restart_activity|finish)', l)]; good = []
        for i, c in enumerate(('RELIANCE', 'INFY', 'TCS', 'SBIN', 'ITC', 'TATASTEEL')):
            sh(f'am force-stop {ID}'); time.sleep(2); sh('logcat -b events -c'); sh(f"am start -W -n {ID}/.MainActivity --es open '{c}.NS'"); time.sleep(14); r = bool(find('Technicals')); good.append(r); shot(f'cold-{i}-{c}'); say(f'     {c}: {"open" if r else "NOT open"} {ev()}')
        ok('each time', all(good), good); say('     config: ' + sh('dumpsys activity | grep -m3 -i mcc')[:300]); crashes('cold')
    # only when named: the same right after installing, eight times, with the whole log of a start that lost its share. The golden button at the lower right belongs to a share's page
    if 'first' in ONLY and part('first', 'a share opens at the first start after installing'):
        from PIL import Image
        def there(n): i = Image.open(f'{OUT}/{n}.jpg').convert('RGB'); w, h = i.size; return any(r > 225 and 150 < g < 200 and b < 80 for r, g, b in (i.getpixel((int(w * .72), int(h * y / 1000))) for y in range(880, 985, 5)))
        good = []
        for i in range(8):
            AT[0] = 0; fresh('released'); sh('logcat -G 8M; logcat -c; logcat -b events -c'); sh(f"am start -W -n {ID}/.MainActivity --es open 'RELIANCE.NS'"); time.sleep(13); shot(f'first-{i}'); r = there(f'first-{i}'); good.append(r); say(f'     {i}: {"open" if r else "NOT open"}, web viewer {ours()}')
            if not r or i == 0: open(f'{OUT}/first-{i}.txt', 'w', encoding='utf8').write(sh('logcat -d -v threadtime', 60)[:900000] + '\n=== events\n' + '\n'.join(l for l in sh('logcat -b events -d', 40).splitlines() if 'mymarketlive' in l or 'webview' in l))
        ok('each time', all(good), good); crashes('first')
    # only when named: earlier days, zoom, refresh and the way back from the menu, with real prices and real swipes, on the released file
    if 'past' in ONLY and part('past', 'the chart goes back in time, with real prices'):
        from PIL import Image
        def pill(n): # the golden word Today or Back above the chart, by its colour, because old web viewers tell only the text of the page underneath
            i = Image.open(f'{OUT}/{n}.jpg').convert('RGB'); w, h = i.size; k = 1080 / w; return next(((int(x * k), int(y * k)) for y in range(int(h * .17), int(h * .25), 3) for x in range(int(w * .66), int(w * .76), 4) if (lambda c: c[0] > 225 and 150 < c[1] < 200 and c[2] < 80)(i.getpixel((x, y)))), None)
        fresh('released'); sh(f"am start -W -n {ID}/.MainActivity --es open 'RELIANCE.NS'"); time.sleep(20); y = 900; shot('past-0'); ok('the chart shows today', not pill('past-0'), pill('past-0'))
        drag = lambda n, k: ([(sh(f'input swipe 260 {y} 960 {y} 350'), time.sleep(2.5)) for _ in range(n)], time.sleep(3), shot(k)); at = lambda k: (lambda t: t and sh(f'input tap {t[0]} {t[1]}'))(pill(k)); drag(1, 'past-1'); ok('one drag to the right shows an earlier day and the way back', pill('past-1')); drag(4, 'past-2'); at('past-2'); time.sleep(2.5); shot('past-3'); ok('Today brings it back', pill('past-2') and not pill('past-3'), (pill('past-2'), pill('past-3')))
        crashes('past')
    # only when named, after a release: files with the real key, and the real GitHub
    if 'safe' in ONLY and part('safe', 'closed files, the lock, black pictures, moving to a new phone'):
        F = f'/data/data/{ID}/files'; head = lambda f: sh(f'head -c 8 {F}/{f} | xxd -p'); SIGNED = b'MMLSAFE1'.hex(); fresh(OLD, opt={'capital': 123456}); ok('what an older version left is open', head('settings.txt') != SIGNED); opens(); ready(60); time.sleep(8); l = [f for f in sh(f'ls {F}').split() if re.match(r'(settings|mine|rang|keep-\w+)\.txt$', f)]; o = [f for f in l if head(f) != SIGNED]; ok(f'all {len(l)} files of the person are closed after the first start', l and not o, (l, o)); ok('the key file is there, and no open number', sh(f'stat -c %s {F}/vault.bin') == '60' and '123456' not in sh(f'cat {F}/settings.txt | strings'), sh(f'ls -la {F}/vault.bin')); shot('safe-1')
        sh(f'am force-stop {ID}'); opens('mine'); wait(lambda: 'Practice' in texts(), 25, 1); shot('safe-1b'); t = texts(); ok('a new start opens the page that was asked for', any(x in t for x in ('Practice', 'Closed trades')) or API < 33 and 'Loading' in t, t[:300], True); sh('input keyevent BACK'); crashes('safe-1')
        sh('locksettings set-pin 1234'); sh(f'echo -n 1 > {F}/lock.txt; echo -n 0 > {F}/lock-after.txt; chown $(stat -c %u:%g {F}) {F}/lock*.txt; restorecon {F}/lock.txt {F}/lock-after.txt'); sh(f'am force-stop {ID}'); opens(); time.sleep(6); shot('safe-2'); t = texts(); d = sh('dumpsys biometric | head -40') + sh('dumpsys window windows | grep -i "BiometricPrompt\\|ConfirmDeviceCredential\\|mCurrentFocus"'); ok('the lock asks', 'Unlock to see' in t or 'PIN' in t or 'BiometricPrompt' in d or 'ConfirmDevice' in d, (t[:300], d[-400:])); ok('and nothing of the app can be read behind it', 'Nifty' not in t and 'Bank' not in t, t[:400]); sh('input text 1234'); sh('input keyevent ENTER'); wait(lambda: 'Nifty 50' in texts(), 25, 1); shot('safe-3'); t = texts(); ok('the PIN of the phone opens it', 'Nifty 50' in t, t[:300], True)
        home(); time.sleep(2); opens(); time.sleep(4); shot('safe-4'); t = texts(); ok('it asks again after a moment away', 'Nifty 50' not in t, t[:300]); sh('input text 1234'); sh('input keyevent ENTER'); time.sleep(4); sh('input keyevent APP_SWITCH'); time.sleep(3); shot('safe-5'); home(); sh(f'am force-stop {ID}; rm {F}/lock.txt; echo -n 1 > {F}/guard-shots.txt; chown $(stat -c %u:%g {F}) {F}/guard-shots.txt; restorecon {F}/guard-shots.txt'); opens(); time.sleep(8); shot('safe-6'); from PIL import Image, ImageStat
        try: d = sum(ImageStat.Stat(Image.open(OUT + '/safe-6.jpg').convert('RGB').crop((60, 200, 480, 900))).mean) / 3
        except Exception as e: d = -1; say(f'     {e}')
        ok('a screenshot is black when the person wants that', 0 <= d < 6, d); sh(f'rm {F}/guard-shots.txt'); crashes('safe-2')
        # a new phone: Android's own backup, closed with the screen lock
        sh('bmgr enable true'); sh('settings put secure backup_local_transport_parameters fake_encryption_flag=false'); r = sh('bmgr transport com.android.localtransport/.LocalTransport'); opens(); time.sleep(6); home(); r2 = sh(f'bmgr backupnow {ID}', 120); ok('without the key of the screen lock nothing leaves the phone', 'rejected' in r2, (r + r2)[-400:]); sh('settings put secure backup_local_transport_parameters ' + ('is_encrypted=true,fake_encryption_flag=true')); time.sleep(2); r2 = sh(f'bmgr backupnow {ID}', 120); say('     ' + r2.replace('\n', ' ')[-300:]); ok('Android takes the backup', f'{ID} with result: Success' in r2, r2[-300:]); ok('no open copy stays behind', 'carry' not in sh(f'ls {F}'), sh(f'ls {F}')); adb('uninstall', ID); r = adb('install', '-i', 'com.google.android.packageinstaller', f'{HERE}/{OLD}.apk'); time.sleep(6); x = sh(f'ls {F} {F}/carry'); say('     ' + x.replace('\n', ' ')); r3 = '' if 'carry' in x else sh(f'bmgr restore {ID}', 90); r3 and say('     ' + r3[-200:]); adb('reverse', 'tcp:8500', 'tcp:8500'); opens('mine'); wait(lambda: find('My stocks'), 25, 1); shot('safe-7'); g = find('My stocks'); g and sh(f'input tap {g[1]} {g[2]}'); wait(lambda: 'INFY' in texts(), 12, 1); t = texts(); shot('safe-8'); ok('on the new phone the lists are back', all(x in t for x in ('INFY', 'ITC', 'SBIN')), t[:500], True); ok('and closed again, with the new phone\'s key', head('settings.txt') == SIGNED and 'carry' not in sh(f'ls {F}'), sh(f'ls {F}')); sh(f'am force-stop {ID}'); b = subprocess.Popen(['adb', 'shell', f'bmgr backupnow {ID}'], stdout=subprocess.DEVNULL); time.sleep(.7); opens('mine'); b.wait(60); r = wait(lambda: find('My stocks', 'Holdings'), 25, 1); shot('safe-9'); ok('opened in the middle of a backup it still comes', r or blind(), texts()[:300], True); crashes('safe-3'); sh('locksettings clear --old 1234')
    def mid(f): # where the middle of the round sign is, picture by picture
        import tempfile; from PIL import Image; d = tempfile.mkdtemp()
        if not shutil.which('ffmpeg'): return []
        subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-vf', 'fps=30', d + '/%03d.png']); l = []
        for n in sorted(os.listdir(d)):
            i = Image.open(d + '/' + n).convert('RGB'); w, h = i.size; dark = lambda c: abs(c[0] - 11) < 14 and abs(c[1] - 18) < 14 and abs(c[2] - 32) < 16; x = w // 2; ys = [y for y in range(h // 4, h * 3 // 4) if dark(i.getpixel((x, y)))]
            if len(ys) > 60 and ys[-1] - ys[0] < h // 4 and not dark(i.getpixel((8, h // 2))) and sum(abs(a - b) for a, b in zip(i.getpixel((8, h // 2)), i.getpixel((w - 8, h // 2)))) < 12: l.append((ys[0] + ys[-1]) // 2)
        return l
    if 'film' in ONLY and part('film', 'the opening, from the tap on the icon on'):
        fresh(OLD, opt={'theme': 'light'}); opens(); ready(60); time.sleep(6); [sh(f'settings put global {x}_scale 1') for x in ('window_animation', 'transition_animation', 'animator_duration')]
        for k in ('cold', 'again', 'dark'):
            if k == 'dark': sh('cmd uimode night yes')
            sh(f'am force-stop {ID}'); home(); time.sleep(2); rec = subprocess.Popen(['adb', 'shell', 'screenrecord --time-limit 6 --size 720x1600 --bit-rate 8000000 /sdcard/film.mp4']); time.sleep(1.2); r = sh(f'am start -W -n {ID}/.MainActivity'); rec.wait(20); time.sleep(1); adb('pull', '/sdcard/film.mp4', f'{OUT}/film-{k}.mp4'); say(f'     {k}: ' + ' '.join(r.split()[-8:])); y = mid(f'{OUT}/film-{k}.mp4'); say(f'     the middle of the sign: {y}'); ok(f'{k}: the sign stands still', not y or max(y) - min(y) <= 4, y); ok(f'{k}: the page comes', ready(30))
        crashes('film'); sh('cmd uimode night no')
    if 'hands' in ONLY and REAL and part('hands', 'fingers on the real page: from view to view, pulling, menu, chart'):
        fresh(OLD); [sh(f'settings put global {x}_scale 1') for x in ('window_animation', 'transition_animation', 'animator_duration')]; opens(); ready(60); time.sleep(12); w, h = map(int, re.findall(r'(\d+)x(\d+)', sh('wm size'))[-1]); shot('hands-0');  g = lambda: next((t[0] for t in screen() if t[0] in ('Explore', 'Signals', 'Heatmap')), '')
        sh(f'input swipe {w * 7 // 8} {h * 2 // 3} {w // 8} {h * 2 // 3} 220'); time.sleep(2.5); shot('hands-1'); l = ['What the charts say' in (wait(lambda: (lambda t: 'What the charts say' in t and t)(texts()), 8, 1) or '')]
        while not l[-1] and len(l) < 4: say('     the machine was busy, once more'); time.sleep(6); sh(f'input swipe {w * 7 // 8} {h * 2 // 3} {w // 8} {h * 2 // 3} 220'); l.append('What the charts say' in (wait(lambda: (lambda t: 'What the charts say' in t and t)(texts()), 8, 1) or ''))
        t = texts(); ok(f'a quick finger to the left: Signals ({len(l)})', l[-1], t[:400], True); time.sleep(3); sh(f'input swipe {w // 3} {h * 2 // 3} {w * 7 // 8} {h * 2 // 3} 220'); time.sleep(1.5); shot('hands-2'); p = subprocess.Popen(['adb', 'shell', f'input swipe {w // 2} {h // 3} {w // 2} {h * 2 // 3} 900']); time.sleep(1.0); shot('hands-3'); p.wait(10); time.sleep(.6); shot('hands-4'); time.sleep(3); shot('hands-5')
        home(); time.sleep(4); q = json.loads(sh(f'cat /data/data/{ID}/files/prices.txt') or '{}'); q = q.get('q', q); say('     indices: ' + '; '.join(f"{c} {q.get(c, {}).get('p')} from {q.get(c, {}).get('b')}, {q.get(c, {}).get('g')} %, {q.get(c, {}).get('bd')}" for c in ('^NSEI', '^NSEBANK', '^BSESN', '^INDIAVIX'))); ok('the indices count from the right day', all(q.get(c, {}).get('bd') for c in ('^NSEI', '^NSEBANK', '^BSESN', '^INDIAVIX')), str(q)[:300]); opens(); time.sleep(2)
        m = find('Menu') or (0, w * 9 // 100, int(w * .127)); sh(f'input tap {m[1]} {m[2]}'); time.sleep(1.5); shot('hands-6'); t = texts(); ok('the menu from the logo', 'Report an issue' in t or 'New alert' in t, t[:400], True); sh('input keyevent BACK'); time.sleep(1); sh(f"am start -n {ID}/.MainActivity --es open 'RELIANCE.NS'"); time.sleep(9); shot('hands-7'); t = texts(); ok('the page of a share comes over it', 'RELIANCE' in t and 'Large chart' in t, t[:400], True); c = find('Large chart'); c and sh(f'input tap {c[1]} {c[2]}'); time.sleep(5); shot('hands-8'); sh(f'input swipe {w // 3} {h // 2} {w * 3 // 4} {h // 2} 300'); time.sleep(2); shot('hands-9'); sh(f'input swipe {w // 2} {h // 2} {w // 2 + 3} {h // 2} 900'); time.sleep(1); shot('hands-10'); sh('input keyevent BACK'); time.sleep(1); ok('still running', ID in top(), top()); crashes('hands')
    if 'from-before' in ONLY and REAL and part('from-before', 'the released version before, then this one over it, as from a browser'):
        fresh('before'); was = ver(); opens(); ready(60); time.sleep(5); sh('cmd appops set ' + ID + ' REQUEST_INSTALL_PACKAGES default'); r = adb('install', '-r', '-i', 'com.google.android.packageinstaller', f'{HERE}/released.apk'); ok('it installs over it', 'Success' in r.stdout, r.stdout + r.stderr); say(f'     {was} -> {ver()}'); d = kept(); d['opt']['allowed'] = False; keep(d); opens(); ok('the page is there', ready(60), texts()[:400]); time.sleep(4); shot('from-before-1'); ok('it asks once whether it may install its own updates', find('New versions can install themselves'), texts()[:500]); ok('lists are still there, in a closed file', kept_there(), texts()[:400]); time.sleep(20); home(); time.sleep(5); q = json.loads(sh(f'cat /data/data/{ID}/files/prices.txt') or '{}').get('^BSESN') or {}; say(f"     the Sensex in the app: {q.get('p')}, before {q.get('b')}, {q.get('g')} %, " + time.strftime('%d %b %H:%M', time.gmtime(int(q.get('t', 0)) + 19800))); crashes('from-before')
    if 'real' in ONLY and part('real', 'the real release on GitHub, by itself'):
        want = hashlib.sha256(open(f'{HERE}/released.apk', 'rb').read()).hexdigest(); mine = lambda: sh(f'sha256sum $(pm path {ID} | cut -d: -f2)').split(' ')[0]; fresh('lower'); was = ver(); opens(); ready(60); ok('it finds the new version', wait(lambda: find('a new version is ready'), 40), texts()[:400]); shot('real-1'); home(); t = time.time(); time.sleep(5); asks = False; done = lambda: told('is ready') if asks else ver() != was; r = wait(done, 150, 1) # the file is made for Android 14, so Android 17 wants a tap
        if not r: say('     started by hand: ' + job(25)); r = wait(done, 60, 1)
        if asks: ok('a message says that it is ready', r, notes()); sh('cmd statusbar expand-notifications'); time.sleep(2); tap('is ready'); asks_android('real'); r = wait(lambda: ver() != was, 60)
        ok(f'it installed itself: {was} -> {ver()}', r, ver()); say(f'     {time.time() - t:.0f} s after leaving the app'); ok('it is the released file, byte for byte', mine() == want, (mine(), want)); ok('a quiet message says it', wait(lambda: told('is now version'), 40), notes()); opens(); ready(60); time.sleep(4); shot('real-2'); crashes('real')
        fresh('lower'); opens('update'); wait(lambda: find('Update now'), 60); shot('real-3'); tap('Update now'); asks and asks_android('real-click'); ok('and with a click', wait(lambda: ver() != was, 90), ver()); ok('the same file', mine() == want, (mine(), want)); crashes('real-click')
    say(f'\nAndroid API {API}: {n - len(bad)} of {n} passed'); [say('   failed: ' + b) for b in bad]

def asks_android(k): # Android's own question: Update, or Install on old versions
    d = wait(lambda: 'nstaller' in top(), 45); time.sleep(1.5); shot(k + '-question'); ok('Android asks', d, (top(), texts()[:300])); t = tap('Update', 'Install', exact=True); say(f'     tapped {t}')

try: main()
except Exception: say(traceback.format_exc()); shot('broken'); say(texts()[:800]); open(OUT + '/logcat-broken.txt', 'w', encoding='utf8').write(sh('logcat -d', 60)[-80000:])
