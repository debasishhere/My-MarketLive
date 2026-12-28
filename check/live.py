"""live.py <folder for the results>: the released version 2.2 (check/old/, from its release) meets the real release on GitHub."""
import os
S = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'check.py'), encoding='utf8').read()
exec(compile(S[:S.index('\ndef main(pw):')], 'check.py', 'exec')); exec(compile(S[S.index('\ndef copylog(k):'):S.index('\ndef by_hand():')], 'check.py', 'exec'))
NEW = '2.3'; PACK = '2.3-77fb56eb14'; SHA = {'MyMarketLive-2.3.exe': '8064afb21d6652530d0d599d98e87d0798bf67a71a685c46d3979598e47315c6', 'MyMarketLive-Setup-2.3.exe': '19d1bac83ae8f5561f63989ace1d7ae5304d112b1c0e7bcabb32940ad338ac75'}
sha = lambda f: hashlib.sha256(open(f, 'rb').read()).hexdigest(); mine = lambda: win('My Market Live', 'MyMarketLiveWindow')
def update(k, done):
    g = wait(lambda: gold(0, 110), 70, 2); ok('it finds the new version on GitHub by itself', g); shot(k + '-1')
    if not g: copylog(k); return
    click(*g); time.sleep(2); shot(k + '-2'); g = gold(380); t = time.time(); g and click(*g)
    for i in range(16): shot(f'{k}-3-{i:02d}'); time.sleep(.35)
    ok('it loads and installs 2.3', wait(done, 120), windows()); ok('the app is back by itself', wait(mine, 60)); say(f'     back after {time.time() - t:.1f} s'); time.sleep(8); shot(k + '-4'); copylog(k); v = open(OUT + f'/log-{k}.txt', encoding='utf8').readline().strip(); ok('it is the released program', v.endswith(PACK), v)
def main():
    say(ps('(Get-CimInstance Win32_OperatingSystem).Caption')); say(f'screen {pyautogui.size()}, now {resolution(1600, 900)}')
    part('installed 2.2 meets the real release 2.3'); os.makedirs(DATA + r'\data', exist_ok=True)
    open(DATA + r'\data\settings.txt', 'w', encoding='utf8').write(json.dumps({'watch': ['INFY.NS', 'ITC.NS', 'SBIN.NS'], 'alerts': [{'code': 'ITC.NS', 'level': 500, 'made': 1798265078932, 'id': '1a2b0f38494', 'dir': 'up', 'on': True}]}))
    subprocess.run([HERE + '/old/MyMarketLive-Setup-2.2.exe', '/VERYSILENT', '/SUPPRESSMSGBOXES', '/NORESTART', '/TASKS=desktop'], timeout=120); ok('2.2 is installed', reg(UN, 'DisplayVersion') == '2.2', reg(UN, 'DisplayVersion')); start(EXE); ok('runs', wait(mine, 40)); update('live', lambda: reg(UN, 'DisplayVersion') == NEW)
    d = json.load(open(DATA + r'\data\settings.txt', encoding='utf8')); ok('lists and alerts are still there', 'INFY.NS' in json.dumps(d.get('lists') or d.get('watch')) and len(d['alerts']) == 1); ok('the old files are gone', [x for x in folder(APP) if x.startswith('app-')] == ['app-2.3'], folder(APP))
    time.sleep(20); w = mine(); front(w); pyautogui.hotkey('ctrl', 'k'); time.sleep(.8); pyautogui.write('updates', interval=.05); time.sleep(1); shot('live-5'); pyautogui.press('enter'); time.sleep(2.5); shot('live-6'); copylog('live-end')
    subprocess.run([APP + r'\unins000.exe', '/VERYSILENT', '/SUPPRESSMSGBOXES', '/DELETEDATA=1'], timeout=60); ok('removed without a trace', wait(lambda: not os.path.exists(APP) and not os.path.exists(DATA), 40) and reg(UN) is None and not running(), (folder(APP), folder(DATA)))
    part('2.2 without installing meets the real release'); D2 = os.path.expanduser(r'~\Downloads\mml'); os.makedirs(D2, exist_ok=True); shutil.copy(HERE + '/old/MyMarketLive-2.2.exe', D2); start(D2 + r'\MyMarketLive-2.2.exe'); ok('runs', wait(mine, 60)); update('one', lambda: 'MyMarketLive-2.3.exe' in (folder(D2) or [])); ok('only the new .exe is left', wait(lambda: folder(D2) == ['MyMarketLive-2.3.exe'], 30), folder(D2)); ok('it is byte for byte the released file', sha(D2 + r'\MyMarketLive-2.3.exe') == SHA['MyMarketLive-2.3.exe'])
    w = mine(); w and U.PostMessageW(w[0], 0x8003, 0, 0); ok('closes', wait(lambda: not running(), 15))
    say(f'\n{n - len(bad)} of {n} passed'); [say('   failed: ' + b) for b in bad]
try: main()
except Exception: say(traceback.format_exc()); shot('broken'); say(windows()); copylog('broken')
