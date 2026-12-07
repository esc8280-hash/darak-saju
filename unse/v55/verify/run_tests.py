import json, pathlib, time, sys
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
BASE = HERE.parent
OUT = HERE / 'results'
OUT.mkdir(exist_ok=True)

def run(only=None, t7_count=70000):
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: errs.append('console:' + m.text) if m.type == 'error' else None)
        pg.goto('file://' + str(BASE / 'index.html'))
        pg.wait_for_timeout(900)
        pg.evaluate('window.__T = ' + (HERE / 'tests_v55.js').read_text(encoding='utf-8'))
        charts = json.loads((HERE / 'classics-japyeong.json').read_text(encoding='utf-8'))
        res = {}
        def do(name, expr):
            if only and name not in only: return
            t0 = time.time()
            v = pg.evaluate(expr)
            res[name] = v
            print(f'[{name}] {round(time.time()-t0,1)}s')
            print(json.dumps(v, ensure_ascii=False)[:1800])
            (OUT / f'{name}.json').write_text(json.dumps(v, ensure_ascii=False, indent=1), encoding='utf-8')
        do('t1', '__T.t1()')
        do('t2', '__T.t2()')
        do('t3', f'__T.t3({json.dumps(charts, ensure_ascii=False)})')
        do('t4', '__T.t4()')
        do('t5', '__T.t5()')
        do('t6', '__T.t6()')
        do('t7', f'__T.t7({t7_count})')
        do('t8', '__T.t8()')
        print('pageErrors', errs[:5])
        res['_pageErrors'] = errs[:20]
        (OUT / 'all.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
        b.close()

if __name__ == '__main__':
    only = None
    if len(sys.argv) > 1 and sys.argv[1] != 'all':
        only = set(sys.argv[1:])
    run(only)
