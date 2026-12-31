"""real.py <folder for the results>: the app itself with the real services: do its charts, prices and funds come, how fast, and do they make sense?"""
import os
S = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'check.py'), encoding='utf8').read()
exec(compile(S[:S.index('\ndef main(pw):')], 'check.py', 'exec')); exec(compile(S[S.index('\ndef copylog(k):'):S.index('\ndef by_hand():')], 'check.py', 'exec'))
import urllib.request, urllib.parse
sys.stdout.reconfigure(encoding='utf8', errors='replace') # the console does not know the sign of the rupee
class Engine:
    """the app's own engine, started once more with a folder of its own, so that this script can ask it what the page asks"""
    def __init__(s, base):
        d = os.path.dirname(sorted(glob.glob(base + '/**/engine.jar', recursive=True))[-1]); data = OUT + '/../real-data'; os.makedirs(data, exist_ok=True)
        s.p = subprocess.Popen([d + r'\runtime\bin\java.exe', '-Xmx320m', '-Xss512k', '-XX:+UseSerialGC', '-Dfile.encoding=UTF-8', '-cp', d + r'\engine.jar', 'Host', d, os.path.abspath(data), '2.4', 'portable'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=open(OUT + '/engine.txt', 'w'), text=True, encoding='utf8'); s.url = None
        for line in s.p.stdout:
            try: s.url = json.loads(line).get('url')
            except ValueError: pass
            if s.url: break
        threading.Thread(target=lambda: [0 for _ in s.p.stdout], daemon=True).start(); s.p.stdin.write('front 1\n'); s.p.stdin.flush(); # as the window says it when it is in front
        s.o = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    def ask(s, k, a=''): r = s.o.open(urllib.request.Request(s.url + 'cmd?' + urllib.parse.quote(k), data=a.encode()), timeout=60).read().decode(); return json.loads(r) if r else None
def main(pw):
    say(f'screen {resolution(1600, 900)}'); exe = sorted(glob.glob(HERE + '/real/*.exe'))[-1]; part('start ' + os.path.basename(exe)); t = time.time(); start(exe); ok('its window opens', wait(lambda: win('My Market Live', 'MyMarketLiveWindow'), 40)); say(f'     window after {time.time() - t:.1f} s'); time.sleep(3); shot('real-0'); time.sleep(22); shot('real-1'); copylog('real')
    w = win('My Market Live', 'MyMarketLiveWindow'); w and U.PostMessageW(w[0], 0x8003, 0, 0); ok('closes', wait(lambda: not running(), 15))
    part('its page, in a browser of its own'); app = Engine(DATA); say('     ' + str(app.url)[:40]); b = pw.chromium.launch(channel='msedge'); pg = b.new_context(viewport={'width': 1440, 'height': 900}).new_page(); t = time.time(); pg.goto(app.url); pic = lambda k: pg.screenshot(path=OUT + f'/{k}.png')
    look = "()=>({line:!!document.querySelector('.dayline canvas')&&!document.querySelector('.dayline.wait'),px:[...document.querySelectorAll('.tks .px')].map(e=>e.textContent).slice(0,7),rows:document.querySelectorAll('.lpane .row').length})"
    last = None
    while time.time() - t < 40:
        r = pg.evaluate(look)
        if r != last: say(f'     {time.time() - t:5.1f} s  {r}'); last = r
        time.sleep(.25)
    low = []; t = time.time() # NSE's newest list of shares comes in this time; it must not empty the screen
    while time.time() - t < 100: low.append(pg.evaluate("document.querySelectorAll('.lpane .row').length")); time.sleep(.5)
    ok(f'the list on the left never goes empty: {min(low)} to {max(low)} rows in 100 s', min(low) >= 40, low[:9]); pic('page-1'); m = app.ask('prices'); say('     market: ' + json.dumps({k: m.get(k) for k in ('m', 'err', 'ok', 'again')})[:500]); q = m['q'].get('^BSESN') or {}; say('     Sensex: ' + json.dumps(q)[:300]); day = lambda t: time.strftime('%Y-%m-%d', time.gmtime(t + 19800)); ok('the Sensex is of the last trading day', q and day(q['t']) == day(m['m']['day'] / 1000), (q, m['m']))
    def until(name, arg='', key=None, secs=40):
        t = time.time(); r = None
        while time.time() - t < secs:
            r = app.ask(name, arg)
            if r and (key in r if key else not r.get('wait')): return r, time.time() - t
            time.sleep(.3)
        return r, time.time() - t
    part('charts')
    for code, rng in [('^NSEI', '1D'), ('RELIANCE.NS', '1D'), ('RELIANCE.NS', '5D'), ('RELIANCE.NS', '1M'), ('RELIANCE.NS', '5Y'), ('HDFCBANK.NS', 'i5'), ('HDFCBANK.NS', 'i60'), ('YESBANK.NS', 'iW'), ('^BSESN', '1D'), ('^NSEBANK', 'i15'), ('^GSPC', '1D')]:
        r, s = until('chart', json.dumps({'code': code, 'range': rng}), 'c', 25); many = len((r or {}).get('c') or []); ok(f'{code} {rng}: {many} points in {s:.1f} s', many > 20 or rng == '1D' and many > 0, json.dumps(r)[:300]); many and say(f"     {time.strftime('%d %b %H:%M', time.gmtime(r['t'][0] + 19800))} to {time.strftime('%d %b %H:%M', time.gmtime(r['t'][-1] + 19800))}, last {r['c'][-1]}, before {r.get('b')}")
    r, s = until('deep.hist', 'TATASTEEL.NS', 'c'); say(f"     two years of Tata Steel: {len((r or {}).get('c') or [])} days in {s:.1f} s, dividends {len((r or {}).get('div') or [])}")
    part('mutual funds'); r, s = until('mf.list', '', 'f', 60); f = (r or {}).get('f') or []; ok(f'the list: {len(f)} funds in {s:.1f} s', len(f) > 800, json.dumps(r)[:300])
    if f:
        cat = r['cat']; count = {}; [count.__setitem__(x[3], count.get(x[3], 0) + 1) for x in f]; say(f"     values of {r['day']}, {len(r['amc'])} houses, with a regular plan {sum(1 for x in f if x[6])}, of another day {sum(1 for x in f if len(x) > 7)}, without ISIN {sum(1 for x in f if not x[4])}"); say('     houses: ' + ', '.join(r['amc'])); say('     kinds: ' + ', '.join(f'{cat[k][0]} {cat[k][1]} {n}' for k, n in sorted(count.items(), key=lambda x: (cat[x[0]][0], -x[1]))))
        say('     first of each kind: ' + ' | '.join(f'{cat[k][1]}: ' + next(x[1] for x in f if x[3] == k) for k in count)); p, s = until('mf.past', r['day'], 'v', 150); v = (p or {}).get('v') or {}; ok(f'the values of 1, 3 and 5 years ago: {len(v)} funds in {s:.1f} s', len(v) > 700, json.dumps(p)[:300])
        if v:
            T = (time.mktime(time.strptime(r['day'], '%Y-%m-%d')) - time.mktime(time.strptime('1970-01-01', '%Y-%m-%d'))) / 86400; say(f"     days back: {[round(T - d) for d in p['d']]}, funds with a value on each: {[sum(1 for a in v.values() if a[i] > 0) for i in range(4)]}")
            for i, y in ((1, 1), (2, 3), (3, 5)):
                g = sorted(((x[5] / v[str(x[0])][i]) ** (365 / (T - p['d'][i])) * 100 - 100, x[1], cat[x[3]][1]) for x in f if str(x[0]) in v and v[str(x[0])][i] > 0); say(f'     {y} y: best {[(round(a, 1), b, k) for a, b, k in g[-6:]]}'); say(f'          worst {[(round(a, 1), b, k) for a, b, k in g[:4]]}, middle {g[len(g) // 2][0]:.1f}')
        for x in [next(x for x in f if 'parag parikh flexi' in x[1].lower()), next(x for x in f if 'uti nifty 50 index' in x[1].lower())]:
            h, s = until('mf.hist', str(x[0]), 'n'); many = len((h or {}).get('n') or []); ok(f'history of {x[1]}: {many} values in {s:.1f} s', many > 500, json.dumps(h)[:200]); i, s = until('mf.info', x[4], None); say(f'     its facts in {s:.1f} s: {json.dumps(i, ensure_ascii=False)[:600]}'); ok('its facts came', i and i.get('ter'), i)
    part('what the person sees'); pg.locator('.rail>button:not(.rlogo)').nth(1).click(); pg.wait_for_timeout(4000); pic('page-funds'); pg.locator('.fcard').first.click(); pg.wait_for_timeout(5000); pic('page-fund'); pg.evaluate("()=>App.open('RELIANCE.NS')"); pg.wait_for_timeout(5000); pic('page-share'); pg.locator('.rail>button:not(.rlogo)').nth(1).click(); pg.get_by_role('tab', name='All funds').click(); pg.wait_for_timeout(1500); pic('page-all'); rows = lambda k: [x.replace('\n', ' ') for x in pg.locator('.frw').all_inner_texts()[:k]]; say('     highest of 3 years: ' + ' | '.join(rows(8)))
    for q in ('uti liquid', 'icici overnight', 'bank of india credit'): pg.fill('input[aria-label="Find a fund"]', q); pg.wait_for_timeout(700); say(f'     {q}: ' + ' | '.join(rows(4))) # their units were changed 1 to 10
    pg.fill('input[aria-label="Find a fund"]', ''); pg.locator('.rail>button:not(.rlogo)').first.click(); pg.wait_for_timeout(3000); pic('page-2'); app.p.kill(); b.close()
    say(f'\n{n - len(bad)} of {n} passed'); [say('   failed: ' + b) for b in bad]
if __name__ == '__main__':
    with sync_playwright() as pw:
        try: main(pw)
        except Exception: say(traceback.format_exc()); shot('error')
        finally: killall(); subprocess.run(['taskkill', '/f', '/im', 'java.exe'], capture_output=True)
