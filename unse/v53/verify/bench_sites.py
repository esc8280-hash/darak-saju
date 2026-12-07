import json, pathlib, re
from playwright.sync_api import sync_playwright

SITES = [
    ('사주몽서', 'https://sajums.com/saju/'),
    ('플러스만세력', 'http://manse.sajuplus.net/'),
    ('포스텔러', 'https://pro.forceteller.com/'),
    ('신한라이프 무료운세(브리프)', 'https://www.shinhanlife.co.kr/hp/cdhg0130.do'),
    ('신한라이프 무인비서(기존)', 'https://shinhanlife.sinbiun.com/unse/saju/saju.php?unse_code=A042'),
    ('묵운 사주', 'https://mukwoon.com/accuracy'),
    ('운세연구소', 'https://fortune.hanabooksquare.com/methodology/'),
]
OUT = pathlib.Path(__file__).resolve().parent/'sitebench'
OUT.mkdir(exist_ok=True)
shots = pathlib.Path(__file__).resolve().parent/'shots_bench'
shots.mkdir(exist_ok=True)

res = []
with sync_playwright() as p:
    b = p.chromium.launch()
    for name, url in SITES:
        row = {'name': name, 'url': url}
        pg = b.new_page(viewport={'width': 1200, 'height': 900}, locale='ko-KR')
        pg.set_default_timeout(20000)
        try:
            r = pg.goto(url, wait_until='domcontentloaded', timeout=25000)
            pg.wait_for_timeout(2500)
            row['http'] = r.status if r else None
            row['finalUrl'] = pg.url
            row['title'] = pg.title()
            txt = pg.evaluate("() => document.body ? document.body.innerText.slice(0, 4000) : ''")
            row['text'] = re.sub(r'\n{2,}', '\n', txt)[:1500]
            row['hasInput'] = pg.evaluate("() => !!document.querySelector('input[type=text],input[type=number],select')")
            key = re.sub(r'[^0-9A-Za-z가-힣]+', '-', name)[:20]
            pg.screenshot(path=str(shots / f'{key}.png'), full_page=False)
            row['shot'] = str(shots / f'{key}.png')
        except Exception as e:
            row['error'] = str(e)[:300]
        res.append(row)
        print(json.dumps(row, ensure_ascii=False)[:400])
        pg.close()
    b.close()
(OUT / 'sites.json').write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
