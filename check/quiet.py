"""quiet.py <folder for the results>: does the app put in a new version by itself on a real Windows machine, at the right moments and without being seen? Window closed, near the clock, minimized, open but unused.
It has to wait while NSE is open or when the switch is off, and leave a wrong file alone. Test builds: a test key and a server on this machine."""
import os
S = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'check.py'), encoding='utf8').read()
exec(compile(S[:S.index('\ndef main(pw):')], 'check.py', 'exec')); exec(compile(S[S.index('\ndef copylog(k):'):S.index('\ndef by_hand():')], 'check.py', 'exec'))
sys.stdout.reconfigure(encoding='utf8', errors='replace'); OLD, NEW = '2.4', '2.5'; W = HERE + '/www'; FILE = f'{W}/v{NEW}/MyMarketLive-Setup-{NEW}.exe'; GOOD = open(FILE, 'rb').read(); asked = []; CLASS = 'MyMarketLiveWindow'
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(s, *a): pass
    def do_GET(s): asked.append(s.path); return super().do_GET()
loads = lambda: sum('.exe' in x for x in asked); installed = lambda: reg(UN, 'DisplayVersion'); own = lambda: win('My Market Live', CLASS); mine = {'watch': ['INFY.NS', 'ITC.NS', 'SBIN.NS'], 'alerts': [{'code': 'ITC.NS', 'level': 500, 'made': 1798265078932, 'id': '1a2b0f38494', 'dir': 'up', 'on': True}]}
def rules(**k): f = f'{APP}/app-{OLD}/update.json'; d = json.load(open(f)); d.update(k); json.dump(d, open(f, 'w'))
def tidy(): killall(); subprocess.run(['taskkill', '/f', '/im', f'MyMarketLive-Setup-{NEW}.exe'], capture_output=True); os.path.exists(APP + r'\unins000.exe') and subprocess.run([APP + r'\unins000.exe', '/VERYSILENT', '/SUPPRESSMSGBOXES', '/DELETEDATA=1'], timeout=60); wait(lambda: not os.path.exists(APP) and not os.path.exists(DATA), 40); shutil.rmtree(DATA, ignore_errors=True)
def fresh(opt=None, **r):
    tidy(); open(FILE, 'wb').write(GOOD); asked.clear(); os.makedirs(DATA + r'\data'); open(DATA + r'\data\settings.txt', 'w', encoding='utf8').write(json.dumps({**mine, 'opt': opt or {}}))
    p = subprocess.run([f'{HERE}/test/MyMarketLive-Setup-{OLD}.exe', '/VERYSILENT', '/SUPPRESSMSGBOXES', '/NORESTART'], timeout=120); rules(**{'calm': 5, 'idle': 99999, **r}); start(EXE); w = wait(own, 40); installed() == OLD and w or ok('installed and running', False, (p.returncode, installed(), windows()))
def loaded(seconds=60): r = wait(lambda: os.path.exists(f'{DATA}/update/MyMarketLive-Setup-{NEW}.exe'), seconds); time.sleep(3); return r
class Eyes: # every window that a person could see, and when
    def __enter__(s): s.l = []; s.on = True; s.t = threading.Thread(target=s.go, daemon=True); s.at = time.time(); s.t.start(); return s
    def go(s):
        while s.on:
            v = tuple(sorted({(t, c) for _, t, c, r in windows() if t and r[2] - r[0] > 40 and r[3] - r[1] > 40 and c not in ('Progman', 'WorkerW', 'Shell_TrayWnd')}))
            if not s.l or s.l[-1][1] != v: s.l.append((round(time.time() - s.at, 1), v))
            time.sleep(.03)
    def __exit__(s, *a): s.on = False; s.t.join(2)
    def other(s): return sorted({x for _, v in s.l for x in v if x[1] != CLASS and ('Market' in x[0] or 'etup' in x[0])})
def shut(): w = own(); w and U.PostMessageW(w[0], 0x10, 0, 0)
def quit_(): w = win('', CLASS); h = U.FindWindowW(CLASS, None); h and U.PostMessageW(h, 0x8003, 0, 0); return wait(lambda: not running(), 15)
def first(): f = DATA + r'\data\log.txt'; return open(f, encoding='utf8', errors='replace').readline().strip() if os.path.exists(f) else ''
def kept(): d = json.load(open(DATA + r'\data\settings.txt', encoding='utf8')); return 'INFY.NS' in json.dumps(d.get('lists') or d.get('watch')) and len(d['alerts']) == 1
def tidyfiles(k): ok(f'{k}: only the new version is left', [x for x in folder(APP) if x.startswith('app-')] == [f'app-{NEW}'], folder(APP)); ok(f'{k}: lists and alerts are still there', kept())

def main(pw):
    say(f'screen {resolution(1600, 900)}'); srv = http.server.ThreadingHTTPServer(('127.0.0.1', 8500), functools.partial(Q, directory=W)); threading.Thread(target=srv.serve_forever, daemon=True).start()
    part('the window is closed'); fresh(); ok('the new version is loaded by itself', loaded(), (folder(DATA + r'\update'), asked)); shot('closed-0')
    with Eyes() as e: shut(); r = wait(lambda: installed() == NEW, 60); say(f'     installed {time.time() - e.at:.1f} s after closing'); time.sleep(6)
    ok('closing the window installs it', r, installed()); ok('nobody sees a window of it', not e.other(), e.l); ok('the app stays closed', not running() and not own(), windows()); ok('no note is left behind', not [x for x in folder(DATA) if x.startswith('update-')], folder(DATA)); shot('closed-1'); start(EXE); ok('the next start is the new version', wait(own, 30) and wait(lambda: first().startswith(f'My Market Live {NEW}'), 10), first()); time.sleep(26); shot('closed-2'); tidyfiles('closed'); ok('nothing is left of the download', not folder(DATA + r'\update'), folder(DATA + r'\update')); ok('loaded once', loads() == 1, asked); copylog('closed'); quit_()

    part('somebody opens the app while it installs'); fresh(); loaded(); shut(); q = wait(lambda: os.path.exists(DATA + r'\update-quiet'), 15, .02); t = time.time(); start(EXE); ok('it was in the middle of it', q); ok('the new version opens by itself', wait(lambda: own() and first().startswith(f'My Market Live {NEW}'), 60), (windows(), first())); say(f'     after {time.time() - t:.1f} s'); time.sleep(4); ok('one app, one window', len([w for w in windows() if w[2] == CLASS]) == 1 and installed() == NEW, windows()); shot('opened'); copylog('opened'); quit_()

    part('near the clock, with Live watch on'); fresh({'live': True}); time.sleep(12); shut(); time.sleep(2); ok('the window is gone, the app goes on', not own() and running(), windows())
    with Eyes() as e: r = wait(lambda: installed() == NEW, 90); say(f'     installed {time.time() - e.at:.1f} s after hiding'); back = wait(lambda: running() and first().startswith(f'My Market Live {NEW}'), 40); time.sleep(11)
    ok('it installs by itself', r, installed()); ok('and comes back near the clock', back and not own(), (first(), windows())); ok('nobody sees a window of it', not e.other(), e.l); shot('tray'); d = json.load(open(DATA + r'\data\settings.txt', encoding='utf8')); ok('Live watch is still on', d['opt'].get('live') is True, d['opt']); tidyfiles('tray'); copylog('tray'); start(EXE); ok('opening it shows its window', wait(own, 15), windows()); time.sleep(2); quit_()

    part('minimized'); fresh(); time.sleep(8); w = own(); U.ShowWindow(w[0], 6); time.sleep(1); ok('it is minimized', U.IsIconic(w[0]))
    with Eyes() as e: r = wait(lambda: installed() == NEW, 90); back = wait(lambda: running() and first().startswith(f'My Market Live {NEW}') and U.FindWindowW(CLASS, None), 40); time.sleep(6)
    h = U.FindWindowW(CLASS, None); ok('it installs by itself', r, installed()); ok('and comes back minimized', back and U.IsIconic(h), (first(), h, windows())); shot('minimized-1'); U.ShowWindow(h, 9); time.sleep(9); shot('minimized-2'); w = own(); ok('its page is there when it is opened', w and w[3][2] - w[3][0] > 600 and seen(time.time(), 'minimized', 15) is not None, windows()); copylog('minimized'); quit_()

    part('open, but nobody touches the PC'); fresh(idle=45); w = wait(own, 10); front(w); pyautogui.press('shift'); t = time.time(); r = wait(lambda: installed() == NEW, 150); say(f'     installed {time.time() - t:.0f} s after the last touch'); ok('it installs by itself', r and time.time() - t > 40, (installed(), time.time() - t)); ok('and is open again', wait(lambda: own() and first().startswith(f'My Market Live {NEW}'), 40), (windows(), first())); time.sleep(8); shot('idle'); copylog('idle'); quit_()

    part('while NSE is open'); fresh(busy=True); ok('it is loaded', loaded()); w = own(); U.ShowWindow(w[0], 6); time.sleep(25); ok('minimized: nothing is installed', installed() == OLD and running()); U.ShowWindow(w[0], 9); time.sleep(1); shut(); ok('closing: the app closes', wait(lambda: not running(), 15)); time.sleep(10); ok('and nothing is installed', installed() == OLD and not running(), installed()); rules(busy=False); k = loads(); start(EXE); wait(own, 30); time.sleep(27); ok('later the file is still good, it is not loaded again', loads() == k == 1, asked); shut(); ok('after market hours closing installs it', wait(lambda: installed() == NEW, 60), installed()); time.sleep(3)

    part('switched off in Settings'); fresh({'auto': False}); time.sleep(40); ok('it looks, but loads nothing', loads() == 0 and any('latest' in x for x in asked), asked); ok('the page shows the new version', gold(0, 110, 430)); shot('off'); shut(); wait(lambda: not running(), 15); time.sleep(8); ok('closing installs nothing', installed() == OLD and not running(), installed())

    part('a wrong file'); fresh(); b = bytearray(GOOD); b[4000000] ^= 1; open(FILE, 'wb').write(b); time.sleep(75); ok('it is not kept, and not loaded again and again', not folder(DATA + r'\update') and loads() == 1, (folder(DATA + r'\update'), asked)); shut(); wait(lambda: not running(), 15); time.sleep(6); ok('nothing is installed', installed() == OLD and not running(), installed())

    part('a note left behind by an installer that was cut off'); fresh({'auto': False}); quit_(); open(DATA + r'\update-quiet', 'w').close(); t = time.time(); start(EXE); ok('the app opens all the same', wait(own, 20), windows()); say(f'     after {time.time() - t:.1f} s'); ok('and the note is gone', not os.path.exists(DATA + r'\update-quiet'), folder(DATA)); time.sleep(2); quit_()

    part('removing it'); open(FILE, 'wb').write(GOOD); tidy(); ok('nothing is left', not os.path.exists(APP) and not os.path.exists(DATA) and reg(UN) is None, (folder(APP), folder(DATA)))
    say(f'\n{n - len(bad)} of {n} passed'); [say('   failed: ' + x) for x in bad]

try: main(None)
except Exception: say(traceback.format_exc()); shot('broken'); say(windows()); copylog('broken')
