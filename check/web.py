"""web.py <folder for the results>: loads the installer from the website in Edge and in Chrome and opens it, as a visitor does, to learn what the browsers and Windows ask"""
import os
S = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'check.py'), encoding='utf8').read()
exec(compile(S[:S.index('\ndef main(pw):')], 'check.py', 'exec'))
import uiautomation as auto
auto.SetGlobalSearchTimeout(2); SHA = '7c53fdaba24076fb3fc6e96dd1ada81751e2b58ea028e30863743298217ad154'; DL = os.path.expanduser('~\\Downloads'); F = DL + r'\MyMarketLive-Setup-2.4.2.exe'; KINDS = ('ButtonControl', 'MenuItemControl', 'TextControl', 'HyperlinkControl', 'SplitButtonControl', 'ListItemControl', 'CustomControl', 'GroupControl')
def controls(h, limit=900):
    l = []; end = time.time() + 12
    def go(c, d):
        if d > 30 or len(l) > limit or time.time() > end: return
        for k in c.GetChildren():
            try: r = k.BoundingRectangle; nm = k.Name
            except Exception: continue
            if k.ControlTypeName == 'DocumentControl' and 'debasishhere' in (nm or '') + str(k.GetPropertyValue(30045) or ''): continue
            if nm and r.width() > 0: l.append((k.ControlTypeName.replace('Control', ''), nm, (r.left + r.right) // 2, (r.top + r.bottom) // 2, r.width(), r.height()))
            go(k, d + 1)
    try: go(auto.ControlFromHandle(h), 0)
    except Exception as e: say(f'     {e}')
    return l
def small(): return [w for w in windows() if 'WidgetWin' in w[2] and w[3][2] - w[3][0] < 1300] or [w for w in windows() if 'WidgetWin' in w[2]][:1]
def tell(k): 
    shot(k)
    for w in small(): say(f'     {k}: window {w[1]!r} {w[3]}: ' + ' | '.join(f'{c[0]} {c[1][:90]!r} @{c[2]},{c[3]}' for c in controls(w[0])[:40]))
def hit(names, k, seconds=8):
    def go():
        for w in small():
            for c in controls(w[0]):
                if c[0] in ('Button', 'MenuItem', 'SplitButton', 'Hyperlink', 'Text') and any(c[1].lower().startswith(x.lower()) for x in names): pyautogui.moveTo(c[2], c[3]); time.sleep(.3); pyautogui.click(); return c
    c = wait(go, seconds, .5); say(f'     pressed {c[:4] if c else None} for {names}'); time.sleep(1.5); tell(k); return c
def gold():
    im = pyautogui.screenshot().convert('RGB'); px = im.load(); P = [(x, y) for y in range(250, im.height, 3) for x in range(0, im.width, 3) if abs(px[x, y][0] - 255) < 5 and abs(px[x, y][1] - 179) < 5 and abs(px[x, y][2] - 26) < 8]
    if len(P) > 200: xs, ys = sorted(x for x, _ in P), sorted(y for _, y in P); return xs[len(xs) // 2], ys[len(ys) // 2]
def browser(k, exe, steps):
    part(f'the website in {k}'); say(f'     {exe} ' + ps(f"(Get-Item '{exe}').VersionInfo.ProductVersion")); start(exe, '--no-first-run', '--no-default-browser-check', '--start-maximized', 'https://debasishhere.github.io/My-MarketLive/'); ok('the page opens', wait(lambda: win('My Market Live', 'Chrome_WidgetWin'), 40), windows()); time.sleep(6); shot(k + '-1'); g = gold(); g and pyautogui.click(*g); time.sleep(9); tell(k + '-2')
    steps(); ok('the installer is loaded', wait(lambda: os.path.exists(F), 15), folder(DL)); shot(k + '-9')
    if os.path.exists(F): ok('it is the released file', hashlib.sha256(open(F, 'rb').read()).hexdigest() == SHA); say('     mark of the web: ' + ps(f"Get-Content -Path '{F}' -Stream Zone.Identifier").replace('\n', ' | '))
def page(): return next(w for w in windows() if 'My Market Live' in w[1] and 'WidgetWin' in w[2])
def edge():
    e = page(); link = None
    def find():
        c = auto.ControlFromHandle(e[0]).HyperlinkControl(Name='How to keep it', searchDepth=30); return c if c.Exists(3, .5) else None
    link = find(); ok('the hint is there', link)
    if link: r = link.BoundingRectangle; pyautogui.click((r.left + r.right) // 2, (r.top + r.bottom) // 2); time.sleep(2.5)
    shot('Edge-3'); say(f"     small windows after the click on the hint: {[w[3] for w in windows() if 'WidgetWin' in w[2]]}")
    pyautogui.hotkey('ctrl', 'j'); time.sleep(2.5); tell('Edge-3b'); w = small()[0]; say(f'     after Ctrl+J: {w[1]!r} {w[3]}')
    pyautogui.moveTo((w[3][0] + w[3][2]) // 2, (w[3][1] + w[3][3]) // 2 + 20); time.sleep(1.2); hit(['More actions'], 'Edge-4'); hit(['Keep'], 'Edge-5'); hit(['Open menu', 'Show more'], 'Edge-6'); hit(['Keep anyway'], 'Edge-7')
def chrome():
    if os.path.exists(F): return
    hit(['Keep', 'Download suspicious', 'Download anyway', 'Download unverified', 'MyMarketLive'], 'Chrome-3'); os.path.exists(F) or hit(['Keep', 'Download suspicious', 'Download anyway', 'Download unverified'], 'Chrome-4')
def main():
    say(ps('(Get-CimInstance Win32_OperatingSystem).Caption')); say(f'screen {pyautogui.size()}, now {resolution(1600, 900)}'); P = r'C:\Program Files'
    say('     SmartScreen: ' + ps("Get-ItemProperty 'HKLM:\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Explorer' | Select-Object SmartScreenEnabled | Out-String; Get-ItemProperty 'HKLM:\\SOFTWARE\\Policies\\Microsoft\\Windows\\System' -ErrorAction SilentlyContinue | Out-String").replace('\r', '').replace('\n', ' ')[:600])
    browser('Edge', P + r' (x86)\Microsoft\Edge\Application\msedge.exe', edge); subprocess.run(['taskkill', '/f', '/im', 'msedge.exe'], capture_output=True); time.sleep(1)
    if os.path.exists(F):
        part('opening the file in the Explorer'); subprocess.Popen(['explorer.exe', F]); time.sleep(8); shot('open-1'); say(f'     windows: {[(x[1], x[2], x[3]) for x in windows()][:8]}'); w = win('Windows protected') or win('', 'Windows.UI.Core') or win('', 'SmartScreen')
        if w: say('     ' + ' | '.join(f'{c[0]} {c[1][:120]!r}' for c in controls(w[0]))); hit(['More info'], 'open-2'); hit(['Run anyway'], 'open-3')
        w = wait(lambda: win('My Market Live', 'TWizardForm'), 20); ok('the installer opens', w, windows()); shot('open-4'); subprocess.run(['taskkill', '/f', '/im', 'MyMarketLive-Setup-2.4.2.exe'], capture_output=True); subprocess.run(['taskkill', '/f', '/im', 'MyMarketLive-Setup-2.3.tmp'], capture_output=True); time.sleep(1); os.remove(F)
    c = P + r'\Google\Chrome\Application\chrome.exe'
    say(f'\n{n - len(bad)} of {n} passed'); [say('   failed: ' + b) for b in bad]
try: main()
except Exception: say(traceback.format_exc()); shot('broken'); say(windows())
