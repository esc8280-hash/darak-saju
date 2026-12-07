import json, pathlib, time, sys
from playwright.sync_api import sync_playwright

BASE = pathlib.Path(__file__).resolve().parent.parent
OUT = BASE / 'results'
OUT.mkdir(exist_ok=True)

def run(page_file, tests_file, only=None, t8_count=70000):
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto('file://' + str(page_file))
        pg.wait_for_timeout(700)
        code = pathlib.Path(tests_file).read_text(encoding='utf-8')
        pg.evaluate('window.__T = ' + code)
        res = {}
        def do(name, expr, budget_ms=600000):
            t0 = time.time()
            v = pg.evaluate(expr)
            res[name] = v
            print(f'{name}: {round(time.time()-t0,1)}s', json.dumps(v, ensure_ascii=False)[:300])
        if only is None or 't1' in only: do('t1', '__T.t1(60)')
        if only is None or 't2' in only: do('t2', '__T.t2(60)')
        if only is None or 't3' in only: do('t3', '__T.t3(30)')
        if only is None or 't4' in only: do('t4', '__T.t4(120)')
        if only is None or 't5' in only: do('t5', '__T.t5(40)')
        if only is None or 't6' in only: do('t6', '__T.t6()')
        if only is None or 't7' in only: do('t7', '__T.t7()')
        if only is None or 't9' in only:
            for pct in (-30, -20, -10, 10, 20, 30):
                do(f't9_{pct}', f'__T.t9(40, {pct})')
        if only is None or 't10' in only: do('t10', '__T.t10(150)')
        if only is None or 't11' in only: do('t11', '__T.t11()')
        if only is None or 't8' in only:
            pg.evaluate('__T.t8init()')
            done = 0
            t0 = time.time()
            while done < t8_count:
                n = min(5000, t8_count - done)
                st = pg.evaluate(f'__T.t8chunk({n}, {1000 + done})')
                done += n
            res['t8'] = st
            print('t8:', round(time.time()-t0, 1), 's', st)
        res['pageErrors'] = errs
        b.close()
        return res

if __name__ == '__main__':
    only = sys.argv[1].split(',') if len(sys.argv) > 1 and sys.argv[1] != 'all' else None
    which = sys.argv[2] if len(sys.argv) > 2 else 'v53'
    page = BASE / 'index.html'
    r = run(page, str(BASE / 'tests.js'), only)
    name = which if only is None else which + '-' + '-'.join(only)
    (OUT / f'{name}.json').write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding='utf-8')
    print('saved', OUT / f'{name}.json')
