"""real.py <folder for the results>: the app itself with the real services: do its charts, prices and funds come, how fast, and do they make sense?"""
import os
S = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'check.py'), encoding='utf8').read()
exec(compile(S[:S.index('\ndef main(pw):')], 'check.py', 'exec')); exec(compile(S[S.index('\ndef copylog(k):'):S.index('\ndef by_hand():')], 'check.py', 'exec'))
def main(pw):
    app = App(pw)
    os.environ['WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS'] = '--remote-debugging-port=9222'; say(f'screen {resolution(1600, 900)}')
    exe = sorted(glob.glob(HERE + '/real/*.exe'))[-1]
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r'Software\Policies\Microsoft\Edge\WebView2\AdditionalBrowserArguments') as k: [winreg.SetValueEx(k, n, 0, winreg.REG_SZ, '--remote-debugging-port=9222') for n in (os.path.basename(exe), '*')]
    part('start ' + os.path.basename(exe)); t = time.time(); start(exe); ok('its page is there', app.join(60)); pg = app.pg; say(f'     after {time.time() - t:.1f} s')
    look = "()=>({line:!!document.querySelector('.dayline canvas')&&!document.querySelector('.dayline.wait'),px:[...document.querySelectorAll('.tks .px')].map(e=>e.textContent).slice(0,7)})"
    last = None
    while time.time() - t < 45:
        r = pg.evaluate(look)
        if r != last: say(f'     {time.time() - t:5.1f} s  {r}'); last = r
        time.sleep(.25)
    shot('real-1'); m = app.ask('prices'); say('     market: ' + json.dumps({k: m.get(k) for k in ('m', 'err', 'ok', 'again')})[:500])
    def until(name, arg='', key=None, secs=40):
        t = time.time(); r = None
        while time.time() - t < secs:
            r = app.ask(name, arg)
            if r and (key in r if key else not r.get('wait')): return r, time.time() - t
            time.sleep(.3)
        return r, time.time() - t
    part('charts')
    for code, rng in [('^NSEI', '1D'), ('RELIANCE.NS', '1D'), ('RELIANCE.NS', '5D'), ('RELIANCE.NS', '1M'), ('RELIANCE.NS', '5Y'), ('HDFCBANK.NS', 'i5'), ('HDFCBANK.NS', 'i60'), ('YESBANK.NS', 'iW'), ('^BSESN', '1D'), ('^NSEBANK', 'i15'), ('^GSPC', '1D')]:
        r, s = until('chart', json.dumps({'code': code, 'range': rng}), 'c', 25); n = len((r or {}).get('c') or []); ok(f'{code} {rng}: {n} points in {s:.1f} s', n > 20 or rng == '1D' and n > 0, json.dumps(r)[:300]); n and say(f"     {time.strftime('%d %b %H:%M', time.gmtime(r['t'][0] + 19800))} to {time.strftime('%d %b %H:%M', time.gmtime(r['t'][-1] + 19800))}, last {r['c'][-1]}, before {r.get('b')}")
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
            h, s = until('mf.hist', str(x[0]), 'n'); n = len((h or {}).get('n') or []); ok(f'history of {x[1]}: {n} values in {s:.1f} s', n > 500, json.dumps(h)[:200]); i, s = until('mf.info', x[4], None); say(f'     its facts in {s:.1f} s: {json.dumps(i, ensure_ascii=False)[:600]}'); ok('its facts came', i and i.get('ter'), i)
    part('what the person sees'); pg.evaluate("()=>document.querySelectorAll('.rail>button')[1].click()"); time.sleep(4); shot('real-funds'); pg.evaluate("()=>{const b=document.querySelector('.fcard');b&&b.click()}"); time.sleep(5); shot('real-fund'); pg.evaluate("()=>App.open('RELIANCE.NS')"); time.sleep(5); shot('real-share'); pg.evaluate("()=>document.querySelectorAll('.rail>button')[0].click()"); time.sleep(3); shot('real-2'); copylog('real')
    w = win('My Market Live', 'MyMarketLiveWindow'); w and U.PostMessageW(w[0], 0x8003, 0, 0); ok('closes', wait(lambda: not running(), 15)); say(f'\n{n - len(bad)} of {n} passed'); [say('   failed: ' + b) for b in bad]
if __name__ == '__main__':
    with sync_playwright() as pw:
        try: main(pw)
        except Exception: say(traceback.format_exc()); shot('error')
        finally: killall()
