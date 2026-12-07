import json, pathlib
from playwright.sync_api import sync_playwright
B=pathlib.Path(__file__).resolve().parent.parent
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(); errs=[]
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('file://'+str(B/'index.html')); pg.wait_for_timeout(700)
    pg.evaluate('window.__TR = '+ (B/'tests_refute.js').read_text(encoding='utf-8'))
    r=pg.evaluate('__TR.t13()'); r['pageErrors']=errs
    (B/'results/refutation.json').write_text(json.dumps(r,ensure_ascii=False,indent=1),encoding='utf-8')
    print(json.dumps(r,ensure_ascii=False)[:1200])
    b.close()
