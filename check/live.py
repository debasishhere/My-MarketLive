"""live.py <folder for the results>: an older version (2.0.9, only for this test) meets the real release on GitHub. Then the website in Edge, as a visitor sees it."""
import os
S = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'check.py'), encoding='utf8').read()
exec(compile(S[:S.index('\ndef main(pw):')], 'check.py', 'exec')); exec(compile(S[S.index('\ndef copylog(k):'):S.index('\ndef by_hand():')], 'check.py', 'exec'))
NEW = '2.1'; PACK = '2.1-b7d624d384'; SHA = {'MyMarketLive-2.1.exe': '903e6dd514e84133518315186c2e70f4d728b290d0dfe8a05995ed800b208647', 'MyMarketLive-Setup-2.1.exe': '564029a6018f5eb9ef413fbac7288cd140aa3b97da1223b3d13b4a61f0a3cb87'}
sha = lambda f: hashlib.sha256(open(f, 'rb').read()).hexdigest(); mine = lambda: win('My Market Live', 'MyMarketLiveWindow')
def update(k, done):
    g = wait(lambda: gold(0, 110), 70, 2); ok('it finds the new version on GitHub by itself', g); shot(k + '-1')
    if not g: copylog(k); return
    click(*g); time.sleep(2); shot(k + '-2'); g = gold(380); t = time.time(); g and click(*g)
    for i in range(16): shot(f'{k}-3-{i:02d}'); time.sleep(.35)
    ok('it loads and installs 2.1', wait(done, 120), windows()); ok('the app is back by itself', wait(mine, 60)); say(f'     back after {time.time() - t:.1f} s'); time.sleep(8); shot(k + '-4'); copylog(k); v = open(OUT + f'/log-{k}.txt', encoding='utf8').readline().strip(); ok('it is the released program', v.endswith(PACK), v)
def main():
    say(ps('(Get-CimInstance Win32_OperatingSystem).Caption')); say(f'screen {pyautogui.size()}, now {resolution(1600, 900)}')
    part('installed 2.0.9 meets the real release 2.1'); os.makedirs(DATA + r'\data', exist_ok=True)
    open(DATA + r'\data\settings.txt', 'w', encoding='utf8').write(json.dumps({'watch': ['INFY.NS', 'ITC.NS', 'SBIN.NS'], 'alerts': [{'code': 'ITC.NS', 'level': 500, 'made': 1798265078932, 'id': '1a2b0f38494', 'dir': 'up', 'on': True}]}))
    subprocess.run([HERE + '/old/MyMarketLive-Setup-2.0.9.exe', '/VERYSILENT', '/SUPPRESSMSGBOXES', '/NORESTART', '/TASKS=desktop'], timeout=120); ok('2.0.9 is installed', reg(UN, 'DisplayVersion') == '2.0.9', reg(UN, 'DisplayVersion')); start(EXE); ok('runs', wait(mine, 40)); update('live', lambda: reg(UN, 'DisplayVersion') == NEW)
    d = json.load(open(DATA + r'\data\settings.txt', encoding='utf8')); ok('lists and alerts are still there', 'INFY.NS' in json.dumps(d.get('lists') or d.get('watch')) and len(d['alerts']) == 1); ok('the old files are gone', [x for x in folder(APP) if x.startswith('app-')] == ['app-2.1'], folder(APP))
    time.sleep(20); w = mine(); front(w); pyautogui.hotkey('ctrl', 'k'); time.sleep(.8); pyautogui.write('updates', interval=.05); time.sleep(1); shot('live-5'); pyautogui.press('enter'); time.sleep(2.5); shot('live-6'); copylog('live-end')
    subprocess.run([APP + r'\unins000.exe', '/VERYSILENT', '/SUPPRESSMSGBOXES', '/DELETEDATA=1'], timeout=60); ok('removed without a trace', wait(lambda: not os.path.exists(APP) and not os.path.exists(DATA), 40) and reg(UN) is None and not running(), (folder(APP), folder(DATA)))
    part('2.0.9 without installing meets the real release'); D2 = os.path.expanduser(r'~\Downloads\mml'); os.makedirs(D2, exist_ok=True); shutil.copy(HERE + '/old/MyMarketLive-2.0.9.exe', D2); start(D2 + r'\MyMarketLive-2.0.9.exe'); ok('runs', wait(mine, 60)); update('one', lambda: 'MyMarketLive-2.1.exe' in (folder(D2) or [])); ok('only the new .exe is left', wait(lambda: folder(D2) == ['MyMarketLive-2.1.exe'], 30), folder(D2)); ok('it is byte for byte the released file', sha(D2 + r'\MyMarketLive-2.1.exe') == SHA['MyMarketLive-2.1.exe'])
    w = mine(); w and U.PostMessageW(w[0], 0x8003, 0, 0); ok('closes', wait(lambda: not running(), 15))
    part('the website in Edge'); E = next((x for x in (r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe', r'C:\Program Files\Microsoft\Edge\Application\msedge.exe') if os.path.exists(x)), None); say(f'     {E}')
    if E:
        start(E, '--no-first-run', '--no-default-browser-check', '--start-maximized', 'https://debasishhere.github.io/My-MarketLive/'); w = wait(lambda: win('My Market Live', 'Chrome_WidgetWin'), 40); ok('the page opens', w, windows()); time.sleep(5); shot('site-1'); im = pyautogui.screenshot().convert('RGB'); px = im.load(); P = [(x, y) for y in range(250, im.height, 3) for x in range(0, im.width, 3) if abs(px[x, y][0] - 255) < 5 and abs(px[x, y][1] - 179) < 5 and abs(px[x, y][2] - 26) < 8]; say(f'     {len(P)} points of the button')
        if len(P) > 200:
            xs, ys = sorted(x for x, _ in P), sorted(y for _, y in P); pyautogui.click(xs[len(xs) // 2], ys[len(ys) // 2])
            f = os.path.expanduser(r'~\Downloads\MyMarketLive-Setup-2.1.exe')
            for i in range(8): time.sleep(2); shot(f'site-2-{i}')
            say(f"     Downloads: {folder(os.path.expanduser('~/Downloads'))}"); ok('the button loads the installer', wait(lambda: os.path.exists(f), 20), folder(os.path.expanduser('~/Downloads')))
            if os.path.exists(f):
                ok('it is the released file', sha(f) == SHA['MyMarketLive-Setup-2.1.exe']); say('     mark of the web: ' + ps(f"Get-Content -Path '{f}' -Stream Zone.Identifier").replace('\n', ' | ')); say('     SmartScreen: ' + ps("(Get-ItemProperty 'HKLM:\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Explorer' -Name SmartScreenEnabled -ErrorAction SilentlyContinue).SmartScreenEnabled") + ' / ' + ps("(Get-ItemProperty 'HKLM:\\SOFTWARE\\Policies\\Microsoft\\Windows\\System' -Name EnableSmartScreen -ErrorAction SilentlyContinue).EnableSmartScreen"))
                subprocess.Popen(['explorer.exe', f]); time.sleep(7); shot('site-3'); say(f'     windows: {[(x[1], x[2]) for x in windows()][:8]}')
    say(f'\n{n - len(bad)} of {n} passed'); [say('   failed: ' + b) for b in bad]
try: main()
except Exception: say(traceback.format_exc()); shot('broken'); say(windows()); copylog('broken')
