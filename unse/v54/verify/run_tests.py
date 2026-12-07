import json, pathlib, time, sys
from playwright.sync_api import sync_playwright

BASE = pathlib.Path(__file__).resolve().parent.parent
OUT = pathlib.Path(__file__).resolve().parent / 'results'
OUT.mkdir(exist_ok=True)

def run(only=None, t8_count=70000):
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto('file://' + str(BASE / 'index.html'))
        pg.wait_for_timeout(800)
        pg.evaluate('window.__T = ' + (pathlib.Path(__file__).resolve().parent / 'tests_v54.js').read_text(encoding='utf-8'))
        res = {}
        def do(name, expr):
            t0 = time.time()
            v = pg.evaluate(expr)
            res[name] = v
            print(f'{name}: {round(time.time()-t0,1)}s', json.dumps(v, ensure_ascii=False)[:260])
        if only is None or 't1' in only: do('t1', '__T.t1()')
        if only is None or 't2' in only: do('t2', '__T.t2()')
        if only is None or 't5' in only: do('t5', '__T.t5(80)')
        if only is None or 't6' in only: do('t6', '__T.t6()')
        if only is None or 't7' in only: do('t7', '__T.t7()')
        if only is None or 't9' in only: do('t9', '__T.t9()')
        if only is None or 't4' in only:
            t0 = time.time()
            res['t4'] = pg.evaluate('__T.t4(60)')
            print('t4:', round(time.time()-t0, 1), 's')
        if only is None or 't8' in only:
            pg.evaluate('__T.t8init()')
            done = 0
            t0 = time.time()
            while done < t8_count:
                n = min(5000, t8_count - done)
                st = pg.evaluate(f'__T.t8chunk({n}, {1000 + done})')
                done += n
            res['t8'] = st
            print('t8:', round(time.time() - t0, 1), 's', st)
        res['pageErrors'] = errs
        b.close()
        return res

if __name__ == '__main__':
    only = sys.argv[1].split(',') if len(sys.argv) > 1 and sys.argv[1] != 'all' else None
    r = run(only)
    name = 'v54' if only is None else 'v54-' + '-'.join(only)
    (OUT / f'{name}.json').write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding='utf-8')
    print('saved', OUT / f'{name}.json')
