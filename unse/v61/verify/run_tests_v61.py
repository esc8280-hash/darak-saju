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
        pg.wait_for_timeout(1000)
        pg.evaluate('window.__T = ' + (HERE / 'tests_v61.js').read_text(encoding='utf-8'))
        charts = json.loads((HERE / 'classics-japyeong.json').read_text(encoding='utf-8'))
        blind = json.loads((HERE / 'blind-ditiansui-150.json').read_text(encoding='utf-8'))
        blindNew = json.loads((HERE / 'blind-ditianshui-new-119.json').read_text(encoding='utf-8'))
        blindSp = json.loads((HERE / 'blind-special-new-23.json').read_text(encoding='utf-8'))
        blindNew60 = json.loads((HERE / 'blind-new-v60.json').read_text(encoding='utf-8'))
        res = {}
        def do(name, expr):
            if only and name not in only: return
            t0 = time.time()
            v = pg.evaluate(expr)
            res[name] = v
            print(f'[{name}] {round(time.time()-t0,1)}s')
            print(json.dumps(v, ensure_ascii=False)[:1600])
            (OUT / f'{name}.json').write_text(json.dumps(v, ensure_ascii=False, indent=1), encoding='utf-8')
        do('t1', '__T.t1()')
        do('t2', '__T.t2()')
        do('t2b', '__T.t2b()')
        do('t4b', '__T.t4b()')
        do('t3', f'__T.t3({json.dumps(charts, ensure_ascii=False)})')
        do('t4', '__T.t4()')
        do('t5', '__T.t5()')
        do('t6', '__T.t6()')
        do('t9', '__T.t9()')
        do('t10', '__T.t10({charts:30, days:24})')
        do('t12', '__T.t12()')
        do('t7', f'__T.t7({t7_count})')
        do('t8', '__T.t8()')
        do('t11', f'__T.t11({json.dumps(blind, ensure_ascii=False)})')
        do('t11b', f'__T.t11({json.dumps(blindNew, ensure_ascii=False)})')
        do('t13', '__T.t13()')
        do('t15', '__T.t15(200)')
        do('t16', f'__T.t16({json.dumps(blindSp, ensure_ascii=False)})')
        do('t17', '__T.t17()')
        do('t14', '__T.t14()')
        do('t18', '__T.t18()')
        do('t19', '__T.t19(300)')
        do('t20', '__T.t20()')
        do('t20b', '__T.t20b()')
        do('t21', f'__T.t21({json.dumps(json.loads((HERE / "blind-classics-new-v60.json").read_text(encoding="utf-8")), ensure_ascii=False)})')
        do('t22', f'__T.t22({json.dumps([blind, blindNew], ensure_ascii=False)})')
        do('t23', f'__T.t23({json.dumps(blindNew[:160], ensure_ascii=False)}, {json.dumps(blindSp + json.loads((HERE / "blind-classics-new-v60.json").read_text(encoding="utf-8")), ensure_ascii=False)})')
        do('t24', f'__T.t24({json.dumps(blindNew60, ensure_ascii=False)})')
        do('t26', f'__T.t26({json.dumps(blind, ensure_ascii=False)}, {json.dumps(blindNew, ensure_ascii=False)})')
        do('t61a', f'__T.t61a({json.dumps(blindNew, ensure_ascii=False)})')
        do('t61b', f'__T.t61b({json.dumps(blindSp, ensure_ascii=False)})')
        do('t61c', f'__T.t61c({json.dumps(blindNew, ensure_ascii=False)})')
        do('t61d', f'__T.t61d({json.dumps(blindNew, ensure_ascii=False)})')
        do('t61e', '__T.t61e()')
        do('t61f', f'__T.t61f({json.dumps(blind, ensure_ascii=False)})')
        print('pageErrors', errs[:5])
        res['_pageErrors'] = errs[:20]
        (OUT / 'all.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
        b.close()

if __name__ == '__main__':
    only = None
    if len(sys.argv) > 1 and sys.argv[1] != 'all':
        only = set(sys.argv[1:])
    run(only)
